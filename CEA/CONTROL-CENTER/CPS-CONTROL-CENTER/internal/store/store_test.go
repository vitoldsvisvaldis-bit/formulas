package store

import (
	"os"
	"path/filepath"
	"testing"

	"cps-control-center/internal/domain"
)

func TestOpenSeedsAndPersistsDemoState(t *testing.T) {
	dir := t.TempDir()
	s, err := Open(dir)
	if err != nil {
		t.Fatalf("Open() error = %v", err)
	}
	initial := s.Snapshot()
	if initial.Mode != domain.DemoMode {
		t.Fatalf("mode = %q, want %q", initial.Mode, domain.DemoMode)
	}
	if len(initial.Rooms) == 0 || len(initial.Devices) == 0 {
		t.Fatal("expected demo seed rooms and devices")
	}
	if err := s.Update(func(st *domain.State) error {
		st.Rooms = append(st.Rooms, domain.Room{ID: "test-room", Name: "Test room", Demo: true})
		return nil
	}); err != nil {
		t.Fatalf("Update() error = %v", err)
	}
	if _, err := filepath.Abs(filepath.Join(dir, "state.json")); err != nil {
		t.Fatalf("resolve state path: %v", err)
	}
	reopened, err := Open(dir)
	if err != nil {
		t.Fatalf("reopen persisted state: %v", err)
	}
	for _, room := range reopened.Snapshot().Rooms {
		if room.ID == "test-room" {
			return
		}
	}
	t.Fatal("updated room was not persisted")
}

func TestSnapshotCannotMutateStoreBackingState(t *testing.T) {
	s, err := Open(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	copy := s.Snapshot()
	copy.Rooms[0].Name = "corrupted outside store"
	if s.Snapshot().Rooms[0].Name == "corrupted outside store" {
		t.Fatal("Snapshot returned mutable backing state")
	}
}

func TestRejectsUnexpectedMode(t *testing.T) {
	dir := t.TempDir()
	if err := os.WriteFile(filepath.Join(dir, "state.json"), []byte(`{"mode":"LIVE"}`), 0o600); err != nil {
		t.Fatal(err)
	}
	if _, err := Open(dir); err == nil {
		t.Fatal("expected non-DEMO state to be rejected")
	}
}
