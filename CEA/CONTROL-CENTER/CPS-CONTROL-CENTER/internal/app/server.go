package app

import (
	"embed"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log/slog"
	"math"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"

	"cps-control-center/internal/domain"
	"cps-control-center/internal/store"
)

//go:embed web/*
var webFiles embed.FS

type Server struct {
	store  *store.Store
	logger *slog.Logger
	mux    *http.ServeMux
}

func New(st *store.Store, logger *slog.Logger) *Server {
	if logger == nil {
		logger = slog.New(slog.NewTextHandler(os.Stderr, nil))
	}
	s := &Server{store: st, logger: logger, mux: http.NewServeMux()}
	s.routes()
	return s
}

func (s *Server) Handler() http.Handler {
	return s.securityHeaders(s.requestLog(s.mux))
}

func (s *Server) routes() {
	assets, err := fs.Sub(webFiles, "web")
	if err != nil {
		panic(err)
	}
	s.mux.Handle("GET /assets/", http.StripPrefix("/assets/", http.FileServer(http.FS(assets))))
	s.mux.HandleFunc("GET /", s.index)
	s.mux.HandleFunc("GET /healthz", s.health)
	s.mux.HandleFunc("GET /readyz", s.ready)
	s.mux.HandleFunc("GET /api/state", s.getState)
	s.mux.HandleFunc("GET /api/site", s.getSite)
	s.mux.HandleFunc("GET /api/rooms", s.getRooms)
	s.mux.HandleFunc("GET /api/devices", s.getDevices)
	s.mux.HandleFunc("GET /api/telemetry", s.getTelemetry)
	s.mux.HandleFunc("GET /api/alarms", s.getAlarms)
	s.mux.HandleFunc("GET /api/automations", s.getAutomations)
	s.mux.HandleFunc("GET /api/resources", s.getResources)
	s.mux.HandleFunc("GET /api/weather", s.getWeather)
	s.mux.HandleFunc("GET /api/commands", s.getCommands)
	s.mux.HandleFunc("GET /api/system/health", s.systemHealth)
	s.mux.HandleFunc("GET /api/events", s.getEvents)
	s.mux.HandleFunc("POST /api/rooms", s.createRoom)
	s.mux.HandleFunc("PATCH /api/rooms/{id}", s.updateRoom)
	s.mux.HandleFunc("DELETE /api/rooms/{id}", s.deleteRoom)
	s.mux.HandleFunc("POST /api/devices", s.createDevice)
	s.mux.HandleFunc("PATCH /api/devices/{id}", s.updateDevice)
	s.mux.HandleFunc("POST /api/commands", s.executeDemoCommand)
	s.mux.HandleFunc("POST /api/alarms/{id}/ack", s.ackAlarm)
	s.mux.HandleFunc("POST /api/automations", s.createAutomation)
	s.mux.HandleFunc("PATCH /api/automations/{id}", s.updateAutomation)
	s.mux.HandleFunc("POST /api/demo/reset", s.resetDemo)
}

func (s *Server) index(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path != "/" {
		http.NotFound(w, r)
		return
	}
	if r.Method != http.MethodGet && r.Method != http.MethodHead {
		methodNotAllowed(w, "GET, HEAD")
		return
	}
	b, err := webFiles.ReadFile("web/index.html")
	if err != nil {
		http.Error(w, "interface bundle unavailable", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.Header().Set("Content-Length", strconv.Itoa(len(b)))
	if r.Method == http.MethodHead {
		return
	}
	_, _ = w.Write(b)
}

func (s *Server) health(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, map[string]any{"status": "ok", "mode": domain.DemoMode, "time": time.Now().UTC()})
}
func (s *Server) ready(w http.ResponseWriter, r *http.Request) {
	st := s.store.Snapshot()
	if st.Mode != domain.DemoMode {
		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"status": "not_ready"})
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"status": "ready", "mode": st.Mode, "updated_at": st.UpdatedAt})
}
func (s *Server) getState(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot())
}
func (s *Server) getSite(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Site)
}
func (s *Server) getRooms(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Rooms)
}
func (s *Server) getDevices(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Devices)
}
func (s *Server) getAlarms(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Alarms)
}
func (s *Server) getAutomations(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Automations)
}
func (s *Server) getResources(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Resources)
}
func (s *Server) getWeather(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Weather)
}
func (s *Server) getCommands(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Commands)
}
func (s *Server) systemHealth(w http.ResponseWriter, r *http.Request) {
	st := s.store.Snapshot()
	writeJSON(w, http.StatusOK, map[string]any{"status": "ok", "mode": st.Mode, "modules": st.Modules, "physical_adapters_connected": false, "authentication_implemented": false, "updated_at": st.UpdatedAt})
}
func (s *Server) getTelemetry(w http.ResponseWriter, r *http.Request) {
	st := s.store.Snapshot()
	points := make([]map[string]any, 0, len(st.Devices))
	for _, d := range st.Devices {
		points = append(points, map[string]any{"device_id": d.ID, "name": d.Name, "room_id": d.RoomID, "value": d.Value, "unit": d.Unit, "observed_at": d.LastSeen, "status": d.Status, "demo": d.Demo})
	}
	writeJSON(w, http.StatusOK, map[string]any{"mode": st.Mode, "kind": "current_snapshot", "historical_series": false, "points": points})
}
func (s *Server) getEvents(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, s.store.Snapshot().Events)
}

func (s *Server) createRoom(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Name     string  `json:"name"`
		Building string  `json:"building"`
		Floor    string  `json:"floor"`
		Type     string  `json:"type"`
		AreaM2   float64 `json:"area_m2"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	req.Name = cleanText(req.Name, 80)
	req.Building = cleanText(req.Building, 80)
	req.Floor = cleanText(req.Floor, 40)
	req.Type = cleanText(req.Type, 40)
	if req.Name == "" {
		apiError(w, 400, "name_required", "Укажите название помещения")
		return
	}
	if req.AreaM2 < 0 || req.AreaM2 > 100000 || math.IsNaN(req.AreaM2) || math.IsInf(req.AreaM2, 0) {
		apiError(w, 400, "invalid_area", "Площадь должна быть в диапазоне 0–100000 м²")
		return
	}
	if req.Building == "" {
		req.Building = "Не назначено"
	}
	if req.Floor == "" {
		req.Floor = "Не назначен"
	}
	if req.Type == "" {
		req.Type = "Общее"
	}
	room := domain.Room{ID: store.NewID("room"), Name: req.Name, Building: req.Building, Floor: req.Floor, Type: req.Type, AreaM2: req.AreaM2, Light: "UNKNOWN", AirQuality: "UNKNOWN", Status: "UNKNOWN", Demo: true}
	err := s.store.Update(func(st *domain.State) error {
		for _, old := range st.Rooms {
			if strings.EqualFold(old.Name, room.Name) && old.Building == room.Building && old.Floor == room.Floor {
				return errors.New("room_exists")
			}
		}
		st.Rooms = append(st.Rooms, room)
		addEvent(st, "INFO", "CONFIG", "Создано демонстрационное помещение: "+room.Name, room.ID)
		return nil
	})
	if err != nil {
		if err.Error() == "room_exists" {
			apiError(w, 409, "room_exists", "Помещение с таким названием уже существует в этом здании и на этаже")
			return
		}
		s.internalError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, map[string]any{"room": room, "mode": domain.DemoMode})
}

func (s *Server) updateRoom(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req struct {
		Name     *string  `json:"name"`
		Building *string  `json:"building"`
		Floor    *string  `json:"floor"`
		Type     *string  `json:"type"`
		AreaM2   *float64 `json:"area_m2"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	var found domain.Room
	err := s.store.Update(func(st *domain.State) error {
		for i := range st.Rooms {
			if st.Rooms[i].ID != id {
				continue
			}
			rm := &st.Rooms[i]
			if req.Name != nil {
				v := cleanText(*req.Name, 80)
				if v == "" {
					return errors.New("name_required")
				}
				rm.Name = v
			}
			if req.Building != nil {
				rm.Building = cleanText(*req.Building, 80)
			}
			if req.Floor != nil {
				rm.Floor = cleanText(*req.Floor, 40)
			}
			if req.Type != nil {
				rm.Type = cleanText(*req.Type, 40)
			}
			if req.AreaM2 != nil {
				if *req.AreaM2 < 0 || *req.AreaM2 > 100000 || math.IsNaN(*req.AreaM2) || math.IsInf(*req.AreaM2, 0) {
					return errors.New("invalid_area")
				}
				rm.AreaM2 = *req.AreaM2
			}
			found = *rm
			addEvent(st, "INFO", "CONFIG", "Изменено демонстрационное помещение: "+rm.Name, rm.ID)
			return nil
		}
		return errors.New("room_not_found")
	})
	if err != nil {
		switch err.Error() {
		case "room_not_found":
			apiError(w, 404, "not_found", "Помещение не найдено")
		case "name_required":
			apiError(w, 400, "name_required", "Название не может быть пустым")
		case "invalid_area":
			apiError(w, 400, "invalid_area", "Некорректная площадь")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, 200, map[string]any{"room": found, "mode": domain.DemoMode})
}

func (s *Server) deleteRoom(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	err := s.store.Update(func(st *domain.State) error {
		idx := -1
		for i, rm := range st.Rooms {
			if rm.ID == id {
				idx = i
				break
			}
		}
		if idx < 0 {
			return errors.New("room_not_found")
		}
		for _, d := range st.Devices {
			if d.RoomID == id {
				return errors.New("room_has_devices")
			}
		}
		name := st.Rooms[idx].Name
		st.Rooms = append(st.Rooms[:idx], st.Rooms[idx+1:]...)
		addEvent(st, "NOTICE", "CONFIG", "Удалено демонстрационное помещение: "+name, id)
		return nil
	})
	if err != nil {
		switch err.Error() {
		case "room_not_found":
			apiError(w, 404, "not_found", "Помещение не найдено")
		case "room_has_devices":
			apiError(w, 409, "room_has_devices", "Сначала переназначьте или удалите устройства помещения")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, 200, map[string]string{"status": "deleted", "mode": domain.DemoMode})
}

func (s *Server) createDevice(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Name       string `json:"name"`
		Type       string `json:"type"`
		RoomID     string `json:"room_id"`
		Capability string `json:"capability"`
		Protocol   string `json:"protocol"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	req.Name = cleanText(req.Name, 80)
	req.Type = cleanText(req.Type, 60)
	req.RoomID = cleanText(req.RoomID, 100)
	req.Capability = cleanText(req.Capability, 40)
	req.Protocol = cleanText(req.Protocol, 40)
	if req.Name == "" || req.Type == "" {
		apiError(w, 400, "required_fields", "Название и тип устройства обязательны")
		return
	}
	capabilityAllowed := map[string]bool{"telemetry": true, "binary_sensor": true, "contact": true, "switch": true, "setpoint": true, "camera": true, "controller": true, "unknown": true}
	if req.Capability == "" {
		req.Capability = "unknown"
	}
	if !capabilityAllowed[req.Capability] {
		apiError(w, 400, "invalid_capability", "Неизвестный тип возможности устройства")
		return
	}
	if req.Protocol == "" {
		req.Protocol = "DEMO"
	}
	device := domain.Device{ID: store.NewID("dev"), Name: req.Name, Type: req.Type, RoomID: req.RoomID, Protocol: "DEMO", Status: "UNKNOWN", Value: "UNKNOWN", Target: "", Capability: req.Capability, Commandable: req.Capability == "switch" || req.Capability == "setpoint", Demo: true}
	err := s.store.Update(func(st *domain.State) error {
		if req.RoomID != "" {
			exists := false
			for _, rm := range st.Rooms {
				if rm.ID == req.RoomID {
					exists = true
					break
				}
			}
			if !exists {
				return errors.New("room_not_found")
			}
		}
		st.Devices = append(st.Devices, device)
		addEvent(st, "INFO", "CONFIG", "Добавлено демонстрационное устройство: "+device.Name, device.ID)
		return nil
	})
	if err != nil {
		if err.Error() == "room_not_found" {
			apiError(w, 400, "room_not_found", "Выбранное помещение не найдено")
			return
		}
		s.internalError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, map[string]any{"device": device, "mode": domain.DemoMode, "note": "Это запись демонстрационного реестра; обнаружения в реальной сети не выполнялось."})
}

func (s *Server) updateDevice(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req struct {
		Name   *string `json:"name"`
		RoomID *string `json:"room_id"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	var found domain.Device
	err := s.store.Update(func(st *domain.State) error {
		for i := range st.Devices {
			d := &st.Devices[i]
			if d.ID != id {
				continue
			}
			if req.Name != nil {
				n := cleanText(*req.Name, 80)
				if n == "" {
					return errors.New("name_required")
				}
				d.Name = n
			}
			if req.RoomID != nil {
				rid := cleanText(*req.RoomID, 100)
				if rid != "" {
					exists := false
					for _, rm := range st.Rooms {
						if rm.ID == rid {
							exists = true
							break
						}
					}
					if !exists {
						return errors.New("room_not_found")
					}
				}
				d.RoomID = rid
			}
			found = *d
			addEvent(st, "INFO", "CONFIG", "Изменено демонстрационное устройство: "+d.Name, d.ID)
			return nil
		}
		return errors.New("device_not_found")
	})
	if err != nil {
		switch err.Error() {
		case "name_required":
			apiError(w, 400, "name_required", "Название обязательно")
		case "room_not_found":
			apiError(w, 400, "room_not_found", "Помещение не найдено")
		case "device_not_found":
			apiError(w, 404, "not_found", "Устройство не найдено")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, 200, map[string]any{"device": found, "mode": domain.DemoMode})
}

func (s *Server) executeDemoCommand(w http.ResponseWriter, r *http.Request) {
	var req struct {
		DeviceID string `json:"device_id"`
		Action   string `json:"action"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	req.DeviceID = cleanText(req.DeviceID, 100)
	req.Action = strings.TrimSpace(req.Action)
	if req.DeviceID == "" || req.Action == "" {
		apiError(w, 400, "missing_command_fields", "Требуются device_id и action")
		return
	}
	if len(req.Action) > 32 {
		apiError(w, 400, "invalid_action", "Команда слишком длинная")
		return
	}
	var result domain.Command
	err := s.store.Update(func(st *domain.State) error {
		for i := range st.Devices {
			d := &st.Devices[i]
			if d.ID != req.DeviceID {
				continue
			}
			if !d.Commandable {
				return errors.New("not_commandable")
			}
			if d.Status != "ONLINE" {
				return errors.New("device_unavailable")
			}
			action := strings.ToUpper(req.Action)
			if d.Capability == "switch" && action != "ON" && action != "OFF" {
				return errors.New("unsupported_action")
			}
			if d.Capability == "setpoint" {
				v, err := strconv.ParseFloat(action, 64)
				if err != nil || math.IsNaN(v) || math.IsInf(v, 0) || v < -10 || v > 60 {
					return errors.New("invalid_setpoint")
				}
				action = strconv.FormatFloat(v, 'f', 1, 64)
			}
			if d.Capability != "switch" && d.Capability != "setpoint" {
				return errors.New("unsupported_action")
			}
			// This modifies only the synthetic DEMO model; no external transport exists in this build.
			d.Value = action
			d.Target = action
			result = domain.Command{ID: store.NewID("cmd"), DeviceID: d.ID, Requested: action, Status: "SIMULATED", Message: "Изменено только демонстрационное состояние. Физическое устройство не получало команду.", CreatedAt: time.Now().UTC(), Demo: true}
			st.Commands = append([]domain.Command{result}, st.Commands...)
			if len(st.Commands) > 100 {
				st.Commands = st.Commands[:100]
			}
			addEvent(st, "NOTICE", "DEMO_COMMAND", "Симуляция команды "+action+" для "+d.Name+"; без передачи на оборудование", d.ID)
			return nil
		}
		return errors.New("device_not_found")
	})
	if err != nil {
		switch err.Error() {
		case "not_commandable":
			apiError(w, 422, "not_commandable", "Устройство не имеет демонстрационного управляющего интерфейса")
		case "device_unavailable":
			apiError(w, 409, "device_unavailable", "Устройство не ONLINE; команда отклонена")
		case "unsupported_action":
			apiError(w, 400, "unsupported_action", "Команда не поддерживается этим типом устройства")
		case "invalid_setpoint":
			apiError(w, 400, "invalid_setpoint", "Уставка должна быть числом в диапазоне −10…60 °C")
		case "device_not_found":
			apiError(w, 404, "not_found", "Устройство не найдено")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, http.StatusAccepted, map[string]any{"command": result, "mode": domain.DemoMode, "physical_execution": false})
}

func (s *Server) ackAlarm(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var updated domain.Alarm
	err := s.store.Update(func(st *domain.State) error {
		for i := range st.Alarms {
			a := &st.Alarms[i]
			if a.ID != id {
				continue
			}
			if a.State == "Resolved" {
				return errors.New("already_resolved")
			}
			if a.State != "Acknowledged" {
				now := time.Now().UTC()
				a.State = "Acknowledged"
				a.AcknowledgedAt = &now
				addEvent(st, "NOTICE", "ALARM_ACK", "Оператор подтвердил демонстрационное событие: "+a.Title, a.ID)
			}
			updated = *a
			return nil
		}
		return errors.New("alarm_not_found")
	})
	if err != nil {
		switch err.Error() {
		case "alarm_not_found":
			apiError(w, 404, "not_found", "Событие не найдено")
		case "already_resolved":
			apiError(w, 409, "already_resolved", "Событие уже устранено")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, 200, map[string]any{"alarm": updated, "note": "Подтверждение оператором не означает фактическое устранение причины.", "mode": domain.DemoMode})
}

func (s *Server) createAutomation(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Name    string `json:"name"`
		Trigger string `json:"trigger"`
		Rule    string `json:"rule"`
		Action  string `json:"action"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	req.Name = cleanText(req.Name, 100)
	req.Trigger = cleanText(req.Trigger, 120)
	req.Rule = cleanText(req.Rule, 240)
	req.Action = cleanText(req.Action, 240)
	if req.Name == "" || req.Trigger == "" || req.Rule == "" || req.Action == "" {
		apiError(w, 400, "required_fields", "Заполните название, событие, условие и действие")
		return
	}
	a := domain.Automation{ID: store.NewID("auto"), Name: req.Name, Trigger: req.Trigger, Rule: req.Rule, Action: req.Action, Enabled: false, Status: "PAUSED", LastRun: "Нет запусков", Demo: true}
	if err := s.store.Update(func(st *domain.State) error {
		st.Automations = append(st.Automations, a)
		addEvent(st, "INFO", "CONFIG", "Создан демонстрационный сценарий: "+a.Name, a.ID)
		return nil
	}); err != nil {
		s.internalError(w, err)
		return
	}
	writeJSON(w, 201, map[string]any{"automation": a, "mode": domain.DemoMode})
}

func (s *Server) updateAutomation(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	var req struct {
		Enabled *bool   `json:"enabled"`
		Name    *string `json:"name"`
		Trigger *string `json:"trigger"`
		Rule    *string `json:"rule"`
		Action  *string `json:"action"`
	}
	if !decodeJSON(w, r, &req) {
		return
	}
	var updated domain.Automation
	err := s.store.Update(func(st *domain.State) error {
		for i := range st.Automations {
			a := &st.Automations[i]
			if a.ID != id {
				continue
			}
			if req.Enabled != nil {
				a.Enabled = *req.Enabled
				if *req.Enabled {
					a.Status = "IDLE"
				} else {
					a.Status = "PAUSED"
				}
			}
			if req.Name != nil {
				a.Name = cleanText(*req.Name, 100)
			}
			if req.Trigger != nil {
				a.Trigger = cleanText(*req.Trigger, 120)
			}
			if req.Rule != nil {
				a.Rule = cleanText(*req.Rule, 240)
			}
			if req.Action != nil {
				a.Action = cleanText(*req.Action, 240)
			}
			if a.Name == "" || a.Trigger == "" || a.Rule == "" || a.Action == "" {
				return errors.New("invalid_automation")
			}
			updated = *a
			eventLevel := "INFO"
			if !a.Enabled {
				eventLevel = "NOTICE"
			}
			addEvent(st, eventLevel, "AUTOMATION", fmt.Sprintf("Демонстрационный сценарий %s: %s", map[bool]string{true: "включён", false: "приостановлен"}[a.Enabled], a.Name), a.ID)
			return nil
		}
		return errors.New("automation_not_found")
	})
	if err != nil {
		switch err.Error() {
		case "automation_not_found":
			apiError(w, 404, "not_found", "Сценарий не найден")
		case "invalid_automation":
			apiError(w, 400, "invalid_automation", "Поля сценария не могут быть пустыми")
		default:
			s.internalError(w, err)
		}
		return
	}
	writeJSON(w, 200, map[string]any{"automation": updated, "mode": domain.DemoMode, "physical_execution": false})
}

func (s *Server) resetDemo(w http.ResponseWriter, r *http.Request) {
	// Deliberately explicit demo reset; no physical state is touched.
	if err := s.store.Update(func(st *domain.State) error { *st = store.SeedState(); return nil }); err != nil {
		s.internalError(w, err)
		return
	}
	writeJSON(w, 200, map[string]any{"status": "reset", "mode": domain.DemoMode, "note": "Сброшена только демонстрационная модель."})
}

func addEvent(st *domain.State, level, category, message, source string) {
	e := domain.Event{ID: store.NewID("evt"), Time: time.Now().UTC(), Level: level, Category: category, Message: message, Source: source, Demo: true}
	st.Events = append([]domain.Event{e}, st.Events...)
	if len(st.Events) > 200 {
		st.Events = st.Events[:200]
	}
}

func (s *Server) internalError(w http.ResponseWriter, err error) {
	s.logger.Error("request failed", "error", err)
	apiError(w, 500, "internal_error", "Внутренняя ошибка сервера")
}
func decodeJSON(w http.ResponseWriter, r *http.Request, dst any) bool {
	r.Body = http.MaxBytesReader(w, r.Body, 16<<10)
	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()
	if err := dec.Decode(dst); err != nil {
		apiError(w, 400, "invalid_json", "Некорректный JSON: "+err.Error())
		return false
	}
	var extra any
	if err := dec.Decode(&extra); !errors.Is(err, io.EOF) {
		apiError(w, 400, "invalid_json", "Ожидался один JSON-объект")
		return false
	}
	return true
}
func cleanText(v string, max int) string {
	v = strings.TrimSpace(strings.ReplaceAll(strings.ReplaceAll(v, "\x00", ""), "\r", " "))
	v = strings.Join(strings.Fields(v), " ")
	if len(v) > max {
		v = v[:max]
	}
	return v
}
func apiError(w http.ResponseWriter, status int, code, message string) {
	writeJSON(w, status, map[string]any{"error": map[string]string{"code": code, "message": message}, "mode": domain.DemoMode})
}
func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}
func methodNotAllowed(w http.ResponseWriter, allow string) {
	w.Header().Set("Allow", allow)
	http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
}
func (s *Server) securityHeaders(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("X-Frame-Options", "DENY")
		w.Header().Set("Referrer-Policy", "no-referrer")
		w.Header().Set("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
		w.Header().Set("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
		next.ServeHTTP(w, r)
	})
}
func (s *Server) requestLog(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		next.ServeHTTP(w, r)
		s.logger.Info("http request", "method", r.Method, "path", r.URL.Path, "duration_ms", time.Since(start).Milliseconds())
	})
}
