package app

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"cps-control-center/internal/domain"
	"cps-control-center/internal/store"
)

func newTestServer(t *testing.T) (*store.Store, http.Handler) {
	t.Helper()
	st, err := store.Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	return st, New(st, nil).Handler()
}
func perform(h http.Handler, method, path, body string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	if body != "" {
		r.Header.Set("Content-Type", "application/json")
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w
}
func TestHealthAndEmbeddedAssets(t *testing.T) {
	_, h := newTestServer(t)
	for _, tc := range []struct {
		path, contentType string
		want              int
	}{{"/healthz", "application/json", 200}, {"/readyz", "application/json", 200}, {"/", "text/html", 200}, {"/assets/app.css", "text/css", 200}, {"/assets/app.js", "text/javascript", 200}, {"/api/site", "application/json", 200}, {"/api/rooms", "application/json", 200}, {"/api/devices", "application/json", 200}, {"/api/telemetry", "application/json", 200}, {"/api/alarms", "application/json", 200}, {"/api/automations", "application/json", 200}, {"/api/resources", "application/json", 200}, {"/api/weather", "application/json", 200}, {"/api/commands", "application/json", 200}, {"/api/system/health", "application/json", 200}, {"/api/events", "application/json", 200}} {
		w := perform(h, http.MethodGet, tc.path, "")
		if w.Code != tc.want {
			t.Errorf("GET %s status=%d body=%s", tc.path, w.Code, w.Body.String())
		}
		if got := w.Header().Get("Content-Type"); !strings.Contains(got, tc.contentType) {
			t.Errorf("GET %s content-type=%q, want contains %q", tc.path, got, tc.contentType)
		}
	}
}
func TestHomeAllowsHead(t *testing.T) {
	_, h := newTestServer(t)
	w := perform(h, http.MethodHead, "/", "")
	if w.Code != http.StatusOK {
		t.Fatalf("HEAD / status=%d", w.Code)
	}
}

func TestCreateRoomAndPersist(t *testing.T) {
	dir := t.TempDir()
	st, err := store.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	h := New(st, nil).Handler()
	w := perform(h, http.MethodPost, "/api/rooms", `{"name":"Test chamber","building":"Lab","floor":"Ground","type":"CEA","area_m2":12.5}`)
	if w.Code != http.StatusCreated {
		t.Fatalf("create room status=%d body=%s", w.Code, w.Body.String())
	}
	var response struct {
		Room domain.Room `json:"room"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &response); err != nil {
		t.Fatal(err)
	}
	if response.Room.Name != "Test chamber" || !response.Room.Demo || response.Room.Temperature != nil || response.Room.Humidity != nil {
		t.Fatalf("unexpected room: %+v", response.Room)
	}
	reopened, err := store.Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	found := false
	for _, r := range reopened.Snapshot().Rooms {
		if r.ID == response.Room.ID {
			found = true
		}
	}
	if !found {
		t.Fatal("created room did not survive restart")
	}
}
func TestCommandIsSimulationAndRejectsOfflineDevice(t *testing.T) {
	st, h := newTestServer(t)
	w := perform(h, http.MethodPost, "/api/commands", `{"device_id":"dev-light-living","action":"OFF"}`)
	if w.Code != http.StatusAccepted {
		t.Fatalf("command status=%d body=%s", w.Code, w.Body.String())
	}
	var response struct {
		Command           domain.Command `json:"command"`
		PhysicalExecution bool           `json:"physical_execution"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &response); err != nil {
		t.Fatal(err)
	}
	if response.Command.Status != "SIMULATED" || response.PhysicalExecution {
		t.Fatalf("unsafe command response: %+v", response)
	}
	w = perform(h, http.MethodPost, "/api/commands", `{"device_id":"dev-fan-workshop","action":"ON"}`)
	if w.Code != http.StatusConflict {
		t.Fatalf("offline command status=%d body=%s", w.Code, w.Body.String())
	}
	stSnapshot := st.Snapshot()
	if len(stSnapshot.Commands) != 1 {
		t.Fatalf("commands=%d, want 1", len(stSnapshot.Commands))
	}
}
func TestAlarmAcknowledgementDoesNotResolveAlarm(t *testing.T) {
	st, h := newTestServer(t)
	w := perform(h, http.MethodPost, "/api/alarms/alarm-001/ack", `{}`)
	if w.Code != http.StatusOK {
		t.Fatalf("ack status=%d body=%s", w.Code, w.Body.String())
	}
	var state string
	for _, a := range st.Snapshot().Alarms {
		if a.ID == "alarm-001" {
			state = a.State
		}
	}
	if state != "Acknowledged" {
		t.Fatalf("alarm state=%q", state)
	}
}
func TestDeviceCreationStartsUnknownAndAutomationStartsPaused(t *testing.T) {
	_, h := newTestServer(t)
	w := perform(h, http.MethodPost, "/api/devices", `{"name":"Test relay","type":"Реле","room_id":"room-living","capability":"switch","protocol":"MQTT"}`)
	if w.Code != http.StatusCreated {
		t.Fatalf("create device status=%d body=%s", w.Code, w.Body.String())
	}
	var deviceResponse struct {
		Device domain.Device `json:"device"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &deviceResponse); err != nil {
		t.Fatal(err)
	}
	if deviceResponse.Device.Status != "UNKNOWN" || deviceResponse.Device.Protocol != "DEMO" || !deviceResponse.Device.Demo || deviceResponse.Device.LastSeen != nil {
		t.Fatalf("created device falsely appears connected: %+v", deviceResponse.Device)
	}
	w = perform(h, http.MethodPost, "/api/automations", `{"name":"Test rule","trigger":"Event","rule":"Value out of range","action":"Create demo event"}`)
	if w.Code != http.StatusCreated {
		t.Fatalf("create automation status=%d body=%s", w.Code, w.Body.String())
	}
	var automationResponse struct {
		Automation domain.Automation `json:"automation"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &automationResponse); err != nil {
		t.Fatal(err)
	}
	if automationResponse.Automation.Enabled || automationResponse.Automation.Status != "PAUSED" {
		t.Fatalf("new automation must be paused: %+v", automationResponse.Automation)
	}
}

func TestDemoResetRestoresInitialInventory(t *testing.T) {
	st, h := newTestServer(t)
	if err := st.Update(func(s *domain.State) error {
		s.Rooms = append(s.Rooms, domain.Room{ID: "temporary", Name: "Temporary", Demo: true})
		return nil
	}); err != nil {
		t.Fatal(err)
	}
	w := perform(h, http.MethodPost, "/api/demo/reset", `{}`)
	if w.Code != http.StatusOK {
		t.Fatalf("reset status=%d body=%s", w.Code, w.Body.String())
	}
	for _, room := range st.Snapshot().Rooms {
		if room.ID == "temporary" {
			t.Fatal("reset did not discard demo mutation")
		}
	}
	if len(st.Snapshot().Rooms) != 6 {
		t.Fatalf("room count after reset=%d, want seed count 6", len(st.Snapshot().Rooms))
	}
}

func TestInvalidRoomPayloadAndMethod(t *testing.T) {
	_, h := newTestServer(t)
	w := perform(h, http.MethodPost, "/api/rooms", `{"name":""}`)
	if w.Code != http.StatusBadRequest {
		t.Fatalf("invalid room status=%d", w.Code)
	}
	w = perform(h, http.MethodPut, "/api/state", "")
	if w.Code != http.StatusMethodNotAllowed {
		t.Fatalf("unsupported method status=%d", w.Code)
	}
}
