package store

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"

	"cps-control-center/internal/domain"
)

type Store struct {
	mu   sync.RWMutex
	path string
	data domain.State
}

func Open(dir string) (*Store, error) {
	if strings.TrimSpace(dir) == "" {
		return nil, errors.New("data directory is empty")
	}
	if err := os.MkdirAll(dir, 0o700); err != nil {
		return nil, fmt.Errorf("create data directory: %w", err)
	}
	s := &Store{path: filepath.Join(dir, "state.json")}
	b, err := os.ReadFile(s.path)
	if err == nil {
		if err := json.Unmarshal(b, &s.data); err != nil {
			return nil, fmt.Errorf("decode state file %s: %w", s.path, err)
		}
		if s.data.Mode != domain.DemoMode {
			return nil, fmt.Errorf("unsupported state mode %q; refusing to load", s.data.Mode)
		}
		return s, nil
	}
	if !errors.Is(err, os.ErrNotExist) {
		return nil, fmt.Errorf("read state file: %w", err)
	}
	s.data = seed()
	if err := s.persistLocked(); err != nil {
		return nil, err
	}
	return s, nil
}

func (s *Store) Snapshot() domain.State {
	s.mu.RLock()
	defer s.mu.RUnlock()
	// Round-trip clone prevents callers from mutating the store's backing slices.
	b, _ := json.Marshal(s.data)
	var cp domain.State
	_ = json.Unmarshal(b, &cp)
	return cp
}

func (s *Store) Update(fn func(*domain.State) error) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	b, err := json.Marshal(s.data)
	if err != nil {
		return fmt.Errorf("snapshot before update: %w", err)
	}
	var working domain.State
	if err := json.Unmarshal(b, &working); err != nil {
		return fmt.Errorf("clone state: %w", err)
	}
	if err := fn(&working); err != nil {
		return err
	}
	working.UpdatedAt = time.Now().UTC()
	old := s.data
	s.data = working
	if err := s.persistLocked(); err != nil {
		s.data = old
		return err
	}
	return nil
}

func (s *Store) persistLocked() error {
	b, err := json.MarshalIndent(s.data, "", "  ")
	if err != nil {
		return fmt.Errorf("encode state: %w", err)
	}
	tmp := s.path + ".tmp"
	f, err := os.OpenFile(tmp, os.O_CREATE|os.O_TRUNC|os.O_WRONLY, 0o600)
	if err != nil {
		return fmt.Errorf("open state temp file: %w", err)
	}
	if _, err := f.Write(append(b, '\n')); err != nil {
		f.Close()
		_ = os.Remove(tmp)
		return fmt.Errorf("write state: %w", err)
	}
	if err := f.Sync(); err != nil {
		f.Close()
		_ = os.Remove(tmp)
		return fmt.Errorf("sync state: %w", err)
	}
	if err := f.Close(); err != nil {
		_ = os.Remove(tmp)
		return fmt.Errorf("close state: %w", err)
	}
	if err := os.Rename(tmp, s.path); err != nil {
		_ = os.Remove(tmp)
		return fmt.Errorf("activate state file: %w", err)
	}
	return nil
}

func NewID(prefix string) string {
	var b [6]byte
	if _, err := rand.Read(b[:]); err != nil {
		return fmt.Sprintf("%s-%d", prefix, time.Now().UnixNano())
	}
	return prefix + "-" + hex.EncodeToString(b[:])
}

func floatPtr(v float64) *float64    { return &v }
func timePtr(v time.Time) *time.Time { return &v }

func SeedState() domain.State { return seed() }

func seed() domain.State {
	now := time.Now().UTC()
	ago := func(d time.Duration) time.Time { return now.Add(-d) }
	return domain.State{
		Mode: domain.DemoMode, UpdatedAt: now,
		Site: domain.Site{ID: "site-demo", Name: "Golden Greens · Test Site", Location: "Локальный объект · DEMO", Status: "ONLINE"},
		Rooms: []domain.Room{
			{ID: "room-living", Name: "Гостиная", Building: "Главное здание", Floor: "1 этаж", Type: "Жилая", AreaM2: 28.4, Temperature: floatPtr(22.8), Humidity: floatPtr(46), Light: "ON", AirQuality: "GOOD", Status: "ONLINE", Demo: true},
			{ID: "room-kitchen", Name: "Кухня", Building: "Главное здание", Floor: "1 этаж", Type: "Жилая", AreaM2: 14.2, Temperature: floatPtr(23.1), Humidity: floatPtr(43), Light: "ON", AirQuality: "GOOD", Status: "ONLINE", Demo: true},
			{ID: "room-bedroom", Name: "Спальня", Building: "Главное здание", Floor: "2 этаж", Type: "Жилая", AreaM2: 18.6, Temperature: floatPtr(21.4), Humidity: floatPtr(49), Light: "OFF", AirQuality: "GOOD", Status: "ONLINE", Demo: true},
			{ID: "room-workshop", Name: "Мастерская", Building: "Мастерская", Floor: "1 этаж", Type: "Инженерная", AreaM2: 32.0, Temperature: floatPtr(19.7), Humidity: floatPtr(51), Light: "ON", AirQuality: "UNKNOWN", Status: "WARNING", Demo: true},
			{ID: "room-greenhouse", Name: "Теплица A", Building: "Тепличный блок", Floor: "Зона A", Type: "CEA", AreaM2: 48.0, Temperature: floatPtr(24.2), Humidity: floatPtr(68), Light: "ON", AirQuality: "UNKNOWN", Status: "ONLINE", Demo: true},
			{ID: "room-utility", Name: "Инженерная", Building: "Главное здание", Floor: "-1 этаж", Type: "Техническая", AreaM2: 9.5, Temperature: floatPtr(20.1), Humidity: floatPtr(55), Light: "OFF", AirQuality: "UNKNOWN", Status: "OFFLINE", Demo: true},
		},
		Devices: []domain.Device{
			{ID: "dev-temp-living", Name: "Климат · гостиная", Type: "Температура", RoomID: "room-living", Protocol: "DEMO", Status: "ONLINE", Value: "22.8", Unit: "°C", Target: "22.0", LastSeen: timePtr(ago(4 * time.Second)), Capability: "telemetry", Demo: true, Firmware: "sim-1.0"},
			{ID: "dev-humidity-living", Name: "Влажность · гостиная", Type: "Влажность", RoomID: "room-living", Protocol: "DEMO", Status: "ONLINE", Value: "46", Unit: "%", LastSeen: timePtr(ago(8 * time.Second)), Capability: "telemetry", Demo: true, Firmware: "sim-1.0"},
			{ID: "dev-light-living", Name: "Основной свет", Type: "Освещение", RoomID: "room-living", Protocol: "DEMO", Status: "ONLINE", Value: "ON", Target: "ON", LastSeen: timePtr(ago(2 * time.Second)), Capability: "switch", Commandable: true, Demo: true},
			{ID: "dev-motion-kitchen", Name: "Движение · кухня", Type: "Движение", RoomID: "room-kitchen", Protocol: "DEMO", Status: "ONLINE", Value: "CLEAR", LastSeen: timePtr(ago(17 * time.Second)), Capability: "binary_sensor", Demo: true},
			{ID: "dev-door-main", Name: "Входная дверь", Type: "Контакт двери", RoomID: "room-living", Protocol: "DEMO", Status: "ONLINE", Value: "CLOSED", LastSeen: timePtr(ago(5 * time.Second)), Capability: "contact", Demo: true},
			{ID: "dev-climate-bedroom", Name: "Термостат спальни", Type: "Климат", RoomID: "room-bedroom", Protocol: "DEMO", Status: "ONLINE", Value: "21.4", Unit: "°C", Target: "21.0", Capability: "setpoint", Commandable: true, LastSeen: timePtr(ago(9 * time.Second)), Demo: true},
			{ID: "dev-fan-workshop", Name: "Вытяжка мастерской", Type: "Вентиляция", RoomID: "room-workshop", Protocol: "DEMO", Status: "WARNING", Value: "OFF", Target: "ON", Capability: "switch", Commandable: true, LastSeen: timePtr(ago(3 * time.Minute)), Demo: true},
			{ID: "dev-leak-utility", Name: "Датчик протечки", Type: "Протечка", RoomID: "room-utility", Protocol: "DEMO", Status: "OFFLINE", Value: "UNKNOWN", Capability: "binary_sensor", LastSeen: timePtr(ago(45 * time.Minute)), Demo: true},
			{ID: "dev-ppfd-greenhouse", Name: "Освещённость · зона A", Type: "Освещённость", RoomID: "room-greenhouse", Protocol: "DEMO", Status: "ONLINE", Value: "385", Unit: "µmol/m²/s", Target: "420", Capability: "telemetry", LastSeen: timePtr(ago(6 * time.Second)), Demo: true},
			{ID: "dev-pump-greenhouse", Name: "Насос циркуляции", Type: "Насос", RoomID: "room-greenhouse", Protocol: "DEMO", Status: "ONLINE", Value: "ON", Target: "ON", Capability: "switch", Commandable: true, LastSeen: timePtr(ago(1 * time.Second)), Demo: true},
		},
		Alarms: []domain.Alarm{
			{ID: "alarm-001", Severity: "CRITICAL", Title: "Потеря связи с датчиком протечки", Description: "Инженерная · нет подтверждения связи 45 минут. Физическое состояние неизвестно.", Source: "dev-leak-utility", RoomID: "room-utility", State: "Active", RaisedAt: ago(12 * time.Minute), Demo: true},
			{ID: "alarm-002", Severity: "WARNING", Title: "Вытяжка мастерской не подтверждает команду", Description: "Последний телеметрический контакт более 3 минут назад.", Source: "dev-fan-workshop", RoomID: "room-workshop", State: "New", RaisedAt: ago(8 * time.Minute), Demo: true},
			{ID: "alarm-003", Severity: "NOTICE", Title: "Плановое обслуживание фильтра", Description: "Проверить фильтр вентиляции при ближайшем обслуживании.", Source: "maintenance", State: "Acknowledged", RaisedAt: ago(2 * time.Hour), Demo: true},
		},
		Events: []domain.Event{
			{ID: "evt-01", Time: ago(18 * time.Second), Level: "INFO", Category: "TELEMETRY", Message: "Получено демонстрационное измерение освещённости", Source: "dev-ppfd-greenhouse", Demo: true},
			{ID: "evt-02", Time: ago(2 * time.Minute), Level: "WARNING", Category: "CONNECTIVITY", Message: "Узел вентиляции перешёл в состояние WARNING", Source: "dev-fan-workshop", Demo: true},
			{ID: "evt-03", Time: ago(8 * time.Minute), Level: "CRITICAL", Category: "SAFETY", Message: "Установлено состояние STALE у датчика протечки", Source: "dev-leak-utility", Demo: true},
			{ID: "evt-04", Time: ago(20 * time.Minute), Level: "INFO", Category: "AUTOMATION", Message: "Сценарий «Ночной режим» выключен оператором симулятора", Source: "auto-night", Demo: true},
			{ID: "evt-05", Time: ago(42 * time.Minute), Level: "INFO", Category: "SYSTEM", Message: "Демонстрационный адаптер запущен", Source: "demo-adapter", Demo: true},
		},
		Automations: []domain.Automation{
			{ID: "auto-climate", Name: "Климат · поддержание уставки", Trigger: "Изменение температуры", Rule: "Температура вне диапазона 21–24 °C более 5 минут", Action: "Сформировать команду термостату (симуляция)", Enabled: true, Status: "IDLE", LastRun: "2 мин назад", Demo: true},
			{ID: "auto-night", Name: "Ночной режим", Trigger: "Расписание · 23:00", Rule: "Охрана не активна и нет критических аварий", Action: "Выключить разрешённые группы освещения (симуляция)", Enabled: false, Status: "PAUSED", LastRun: "Вчера, 23:00", Demo: true},
			{ID: "auto-leak", Name: "Протечка · аварийное уведомление", Trigger: "Сенсор протечки", Rule: "Состояние WET подтверждено", Action: "Поднять тревогу; закрытие клапана — только через отдельную защитную логику", Enabled: true, Status: "WAITING", LastRun: "Нет запусков", Demo: true},
		},
		Modules: []domain.Module{
			{ID: "module-core", Name: "Control Center API", Status: "RUNNING", Version: "0.1.0", Detail: "Локальный HTTP-сервер; демо-хранилище", Demo: true},
			{ID: "module-demo", Name: "Demo Adapter", Status: "RUNNING", Version: "0.1.0", Detail: "Синтетические данные; к физическим устройствам не подключён", Demo: true},
			{ID: "module-mqtt", Name: "MQTT Adapter", Status: "STOPPED", Version: "—", Detail: "Драйвер не установлен / конфигурация отсутствует", Demo: true},
			{ID: "module-modbus", Name: "Modbus Adapter", Status: "STOPPED", Version: "—", Detail: "Драйвер не установлен / конфигурация отсутствует", Demo: true},
		},
		Resources: domain.Resources{PowerW: 742, EnergyToday: 8.6, EnergyMonth: 214.3, WaterToday: 126, WaterMonth: 3120, PowerHistory: []float64{430, 460, 410, 540, 520, 610, 570, 730, 680, 620, 740, 705, 690, 742, 710, 680, 640, 710, 670, 742}, Demo: true},
		Weather:   domain.Weather{Temperature: 11.8, Humidity: 82, Pressure: 1008.2, WindMS: 5.4, WindDir: "SW", UpdatedAt: ago(12 * time.Minute), Status: "DEMO", Demo: true},
		Commands:  []domain.Command{},
	}
}
