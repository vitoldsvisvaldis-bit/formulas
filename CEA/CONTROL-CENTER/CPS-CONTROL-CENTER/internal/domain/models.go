package domain

import "time"

const DemoMode = "DEMO"

type State struct {
	Mode        string       `json:"mode"`
	UpdatedAt   time.Time    `json:"updated_at"`
	Site        Site         `json:"site"`
	Rooms       []Room       `json:"rooms"`
	Devices     []Device     `json:"devices"`
	Alarms      []Alarm      `json:"alarms"`
	Events      []Event      `json:"events"`
	Automations []Automation `json:"automations"`
	Modules     []Module     `json:"modules"`
	Resources   Resources    `json:"resources"`
	Weather     Weather      `json:"weather"`
	Commands    []Command    `json:"commands"`
}

type Site struct {
	ID       string `json:"id"`
	Name     string `json:"name"`
	Location string `json:"location"`
	Status   string `json:"status"`
}

type Room struct {
	ID          string   `json:"id"`
	Name        string   `json:"name"`
	Building    string   `json:"building"`
	Floor       string   `json:"floor"`
	Type        string   `json:"type"`
	AreaM2      float64  `json:"area_m2"`
	Temperature *float64 `json:"temperature"`
	Humidity    *float64 `json:"humidity"`
	Light       string   `json:"light"`
	AirQuality  string   `json:"air_quality"`
	Status      string   `json:"status"`
	Demo        bool     `json:"demo"`
}

type Device struct {
	ID          string     `json:"id"`
	Name        string     `json:"name"`
	Type        string     `json:"type"`
	RoomID      string     `json:"room_id"`
	Protocol    string     `json:"protocol"`
	Status      string     `json:"status"`
	Value       string     `json:"value"`
	Unit        string     `json:"unit"`
	Target      string     `json:"target"`
	LastSeen    *time.Time `json:"last_seen"`
	Capability  string     `json:"capability"`
	Commandable bool       `json:"commandable"`
	Demo        bool       `json:"demo"`
	Firmware    string     `json:"firmware,omitempty"`
}

type Alarm struct {
	ID             string     `json:"id"`
	Severity       string     `json:"severity"`
	Title          string     `json:"title"`
	Description    string     `json:"description"`
	Source         string     `json:"source"`
	RoomID         string     `json:"room_id,omitempty"`
	State          string     `json:"state"`
	RaisedAt       time.Time  `json:"raised_at"`
	AcknowledgedAt *time.Time `json:"acknowledged_at,omitempty"`
	Demo           bool       `json:"demo"`
}

type Event struct {
	ID       string    `json:"id"`
	Time     time.Time `json:"time"`
	Level    string    `json:"level"`
	Category string    `json:"category"`
	Message  string    `json:"message"`
	Source   string    `json:"source"`
	Demo     bool      `json:"demo"`
}

type Automation struct {
	ID      string `json:"id"`
	Name    string `json:"name"`
	Trigger string `json:"trigger"`
	Rule    string `json:"rule"`
	Action  string `json:"action"`
	Enabled bool   `json:"enabled"`
	Status  string `json:"status"`
	LastRun string `json:"last_run"`
	Demo    bool   `json:"demo"`
}

type Module struct {
	ID      string `json:"id"`
	Name    string `json:"name"`
	Status  string `json:"status"`
	Version string `json:"version"`
	Detail  string `json:"detail"`
	Demo    bool   `json:"demo"`
}

type Resources struct {
	PowerW       float64   `json:"power_w"`
	EnergyToday  float64   `json:"energy_today_kwh"`
	EnergyMonth  float64   `json:"energy_month_kwh"`
	WaterToday   float64   `json:"water_today_l"`
	WaterMonth   float64   `json:"water_month_l"`
	PowerHistory []float64 `json:"power_history_w"`
	Demo         bool      `json:"demo"`
}

type Weather struct {
	Temperature float64   `json:"temperature_c"`
	Humidity    float64   `json:"humidity_pct"`
	Pressure    float64   `json:"pressure_hpa"`
	WindMS      float64   `json:"wind_ms"`
	WindDir     string    `json:"wind_direction"`
	UpdatedAt   time.Time `json:"updated_at"`
	Status      string    `json:"status"`
	Demo        bool      `json:"demo"`
}

type Command struct {
	ID        string    `json:"id"`
	DeviceID  string    `json:"device_id"`
	Requested string    `json:"requested"`
	Status    string    `json:"status"`
	Message   string    `json:"message"`
	CreatedAt time.Time `json:"created_at"`
	Demo      bool      `json:"demo"`
}
