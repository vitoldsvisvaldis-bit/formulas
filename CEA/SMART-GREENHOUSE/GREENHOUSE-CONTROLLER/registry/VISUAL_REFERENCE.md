# Plant Registry - Visual Reference Guide
## Quick Navigation & Concept Maps

**Purpose**: Quick visual reference for developers and stakeholders  
**Updated**: April 2026

---

## 🗺 Module Architecture Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                   PLANT REGISTRY SYSTEM                          │
│                  (FastAPI-based microservice)                    │
└──────────────────────────────────────────────────────────────────┘

                              API Layer
                          (30+ endpoints)
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
    ┌────▼──────┐         ┌─────▼──────┐         ┌──────▼────┐
    │   PLANT    │         │  TELEMETRY │         │  HEALTH   │
    │   CRUD     │         │  & EVENTS  │         │  SCORING  │
    │ (7 endpts) │         │ (7 endpts) │         │ (3 endpts)│
    └────┬──────┘         └─────┬──────┘         └──────┬────┘
         │                       │                       │
    [PostgreSQL]          [InfluxDB]            [Health Engine]
         │                       │                       │
    ┌────▼─────────────────┬─────▼───────┬──────────────▼────┐
    │  Plant entity        │ Time-series  │  Scoring algorithm│
    │  (8 tables)          │  metrics     │  - 6 components  │
    │  - plants            │  - raw data  │  - weighted avg  │
    │  - health_logs       │  - 30d+1yr   │  - anomalies     │
    │  - sensor_readings   │  - hourly agg│  - trends        │
    │  - events            │              │                  │
    │  - stage_transitions │              │                  │
    └─────────────────────┴──────────────┴──────────────────┘
```

---

## 📊 Data Flow Diagram

```
REAL WORLD
          ┌────────────────────────┐
          │  Physical Greenhouse   │
          │  - Plants              │
          │  - Sensors (DHT22)     │
          │  - Actuators           │
          └────────────┬───────────┘
                       │ CSV @ 115200 baud
                       │ (t1,h1,vpd1,w1,...)
                       ▼
          ┌────────────────────────┐
          │  Arduino Controller    │
          │  - Reads sensors       │
          │  - Commands actuators  │
          │  - Serial output       │
          └────────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │                       │
           │ SMART-HOME APP        │
           │ (Flask, Port 5000)    │
           │                       │
           │ serial_reader()───┐   │
           │                  │   │
           │ latest_sensor_   │   │
           │ data dict◄───────┘   │
           │                       │
           │ mode_engine()    ┌──→ sends commands back to Arduino
           │                  │    
           │ forward_telemetry()──┐
           │                      │
           └──────────────────────┼──────────┐
                                  │          │
                 REST POST         │          │ WebSocket
                                  │          │
                    ┌─────────────▼──────────▼────────────┐
                    │   PLANT REGISTRY                   │
                    │   (FastAPI, Port 8000)             │
                    │                                    │
                    │ /api/v1/plants/{id}/telemetry      │
                    │ ├─ Parse readings                  │
                    │ ├─ Write to InfluxDB               │
                    │ ├─ Update PostgreSQL               │
                    │ └─ Calculate statistics            │
                    │                                    │
                    │ Health Engine (hourly)             │
                    │ ├─ Query sensor history            │
                    │ ├─ Score 6 components              │
                    │ ├─ Detect anomalies                │
                    │ ├─ Calculate trends                │
                    │ └─ Write plant_health_computed     │
                    │                                    │
                    ├─ PostgreSQL (Entities)             │
                    │  └─ Persistent truth               │
                    │                                    │
                    └─ InfluxDB (Metrics)                │
                       └─ Time-series storage            │
                           
                    ◄──────────────────────────────────┤
                    REST queries from SCADA             │
                    (GET /health, /recommendations)      │
                    
          ┌──────────────────────────────────────────────┐
          │  SCADA SYSTEM (NestJS, Port 3000)          │
          │                                             │
          │  MEDIUM_LOOP (5 min):                       │
          │  ├─ GET /plants/{id}/health                │
          │  ├─ Analyze stress_level                   │
          │  ├─ GET /plants/{id}/recommendations       │
          │  ├─ Adjust setpoints (temp, humidity)      │
          │  └─ POST commands to smart-home API        │
          │                                             │
          │  SLOW_LOOP (1 hour):                        │
          │  ├─ GET /plants/{id}/stages                │
          │  ├─ Check for stage transition             │
          │  ├─ Plan week strategy                     │
          │  └─ Optimize resource allocation           │
          │                                             │
          └─────────────────┬──────────────────────────┘
                            │
         ┌──────────────────▼──────────────────┐
         │   Commands posted to smart-home     │
         │   /api/v1/toggle, /api/v1/pump      │
         │   (sends commands back to Arduino)  │
         │                                     │
         └──────────────────┬──────────────────┘
                            │
                    ┌───────▼────────┐
                    │  Arduino again │ (loop closes)
                    └────────────────┘
```

---

## 🌳 Entity Relationship Diagram

```
                            ┌──────────────┐
                            │    PLANT     │
                            │              │
                            │ - id (UUID)  │
                            │ - species    │
                            │ - age_days   │
                            │ - stage      │
                            │ - health     │
                            │ - stress     │
                            └──────┬───────┘
                                   │
                 ┌─────────────────┼──────────────────┐
                 │                 │                  │
                 │                 │                  │
         ┌───────▼───────┐ ┌──────▼──────┐ ┌────────▼────────┐
         │ HEALTH_LOG    │ │SENSOR_      │ │ STAGE_          │
         │               │ │READING      │ │ TRANSITION      │
         │ - overall_    │ │             │ │                 │
         │   health      │ │ - sensor_id │ │ - from_stage    │
         │ - stress_lvl  │ │ - type      │ │ - to_stage      │
         │ - components  │ │ - influx_   │ │ - trigger_      │
         │ - anomalies   │ │   ref       │ │   reason        │
         │ (hourly)      │ │             │ │ (event log)     │
         └───────────────┘ └─────────────┘ └─────────────────┘
                 │ 1
                 │ to many
         (time-series log)

         ┌───────────────────────────────────┐
         │    PLANT_EVENT                    │
         │                                   │
         │ - event_type (irrigation, etc)   │
         │ - description                    │
         │ - parameters (volume, nutrients) │
         │ - automated flag                 │
         │ - timestamp                      │
         └───────────────────────────────────┘
                 │ 1 to many
                 │
         [SENSOR_PLANT_MAPPING]
         - sensor_id → plant_id
         - routing table for data ingestion
```

---

## 📈 Health Score Calculation Flow

```
Input: Latest sensor readings
│
├─ Temperature (e.g., 24.5°C)
│  └─ compare to stage target (18-26°C for veg)
│     └─ deviation = 24.5 - 22 = 2.5 (within range)
│        └─ temperature_score = 90.0
│
├─ Humidity (e.g., 62%)
│  └─ compare to stage target (55-70% for veg)
│     └─ within range
│        └─ humidity_score = 92.0
│
├─ Soil Moisture (e.g., 45%)
│  └─ compare to stage target (50-70% for veg)
│     └─ deviation = 50 - 45 = 5 (slightly low)
│        └─ moisture_score = 80.0
│
├─ EC/pH (e.g., EC=1.2 S/cm)
│  └─ compare to stage target (1.0-1.8)
│     └─ within range
│        └─ nutrition_score = 88.0
│
├─ Light Intensity (e.g., 600 µmol)
│  └─ compare to stage target (400-800)
│     └─ within range
│        └─ light_score = 95.0
│
└─ Air Circulation (default)
   └─ air_circulation_score = 75.0

AGGREGATION (weighted average):
├─ temperature_score (90.0) × 0.20 = 18.0
├─ humidity_score (92.0) × 0.15 = 13.8
├─ moisture_score (80.0) × 0.20 = 16.0
├─ nutrition_score (88.0) × 0.15 = 13.2
├─ light_score (95.0) × 0.15 = 14.25
└─ air_circulation (75.0) × 0.15 = 11.25

OVERALL_HEALTH = 18.0 + 13.8 + 16.0 + 13.2 + 14.25 + 11.25
               = 86.5 (out of 100)

STRESS_INDEX = 100 - 86.5 = 13.5 (low stress)

ANOMALIES:
└─ If any sensor > 2.5σ from mean
   └─ Flag as anomaly
   └─ Recommend action

GROWTH_TREND:
└─ Linear regression on 7-day health history
   ├─ If slope > 1.0 → "improving"
   ├─ If slope < -1.0 → "degrading"
   └─ Else → "stable"

OUTPUT:
{
  "overall_health": 86.5,
  "stress_level": 13.5,
  "components": {...},
  "anomalies": [...],
  "growth_trend": "stable"
}
```

---

## 🔌 API Endpoint Categories

```
┌──────────────────────────────────────────────────────────────┐
│              PLANT REGISTRY API (30+ endpoints)              │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  PLANT MANAGEMENT (7 endpoints)                             │
│  ├─ POST   /plants/create            → Create new plant     │
│  ├─ GET    /plants                   → List all plants      │
│  ├─ GET    /plants/{id}              → Get specific plant   │
│  ├─ PATCH  /plants/{id}              → Update plant info    │
│  ├─ DELETE /plants/{id}              → Remove plant         │
│  ├─ GET    /plants/scan/{qr_code}    → QR scanning         │
│  └─ [Future] /plants/batch           → Batch operations     │
│                                                              │
│  TELEMETRY INGESTION (3 endpoints)                          │
│  ├─ POST   /plants/{id}/telemetry    → Ingest sensor data  │
│  ├─ GET    /plants/{id}/history      → Time-series query   │
│  └─ GET    /plants/{id}/history/multi→ Multi-metric query  │
│                                                              │
│  HEALTH MONITORING (2 endpoints)                            │
│  ├─ GET    /plants/{id}/health       → Current health      │
│  └─ GET    /plants/{id}/health/      → Health trend        │
│            history                                           │
│                                                              │
│  STAGE MANAGEMENT (2 endpoints)                             │
│  ├─ GET    /plants/{id}/stages       → Stage timeline      │
│  └─ POST   /plants/{id}/stage-       → Manual transition   │
│            transition                                        │
│                                                              │
│  EVENT LOGGING (2 endpoints)                                │
│  ├─ POST   /plants/{id}/events       → Log event           │
│  └─ GET    /plants/{id}/events       → Event history       │
│                                                              │
│  RECOMMENDATIONS (1 endpoint)                               │
│  └─ GET    /plants/{id}/              → Get mgmt guidance  │
│            recommendations                                  │
│                                                              │
│  SYSTEM (1 endpoint)                                        │
│  └─ GET    /health                   → System health       │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 💾 Database Schema Summary

```
PostgreSQL (Relational / Entities)
├── plants (core entity)
│   └─ 1-to-many relationships
│
├── health_logs (time-series metadata in SQL)
│   └─ indexed by (plant_id, timestamp DESC)
│
├── sensor_readings (sensor metadata)
│   └─ references to InfluxDB
│
├── plant_events (audit trail)
│   └─ indexed by (plant_id, timestamp DESC)
│
├── stage_transitions (stage history)
│   └─ indexed by (plant_id, timestamp)
│
└── sensor_plant_mappings (routing table)
   └─ unique (sensor_id)

InfluxDB (Time-Series / Metrics)
├── plant_environment (every 5 min)
│   ├─ Tags: plant_id, zone, stage, sensor_id
│   ├─ Fields: temperature, humidity, vpd, moisture, ec, ph, light, co2
│   └─ 30 day retention
│
└── plant_health_computed (every 1 hour)
    ├─ Tags: plant_id, method
    ├─ Fields: overall_health, stress_index, component_scores, metrics
    └─ 1 year (+ 7 year daily summary)
```

---

## 🎯 Stage-Specific Targets (Reference)

```
SEEDLING (0-14 days)
├─ Temperature: 20-24°C
├─ Humidity: 65-80%
├─ Soil Moisture: 60-75%
├─ EC: 0.6-1.0 µS/cm
├─ pH: 5.8-6.2
└─ Light: 150-300 µmol

VEGETATIVE (14-60 days)
├─ Temperature: 18-26°C
├─ Humidity: 55-70%
├─ Soil Moisture: 50-70%
├─ EC: 1.0-1.8 µS/cm
├─ pH: 5.8-6.5
└─ Light: 400-800 µmol

FLOWERING (60-90 days)
├─ Temperature: 18-24°C
├─ Humidity: 40-60% (lower for disease prevention)
├─ Soil Moisture: 40-60%
├─ EC: 1.2-2.0 µS/cm
├─ pH: 5.8-6.5
└─ Light: 600-1200 µmol (intense)

MATURE (90+ days)
├─ Temperature: 16-22°C (cool for flavor)
├─ Humidity: 30-50% (very dry)
├─ Soil Moisture: 30-50%
├─ EC: 1.0-1.6 µS/cm
├─ pH: 5.8-6.5
└─ Light: 200-400 µmol (reduce stress)
```

---

## 🔄 Deployment Architecture

```
┌─────────────────────────────────────────────────────┐
│              DOCKER COMPOSE STACK                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Container: smart-home                             │
│  ├─ Image: smart-home:latest                       │
│  ├─ Port: 5000 (Flask app)                         │
│  └─ Env: REGISTRY_API_URL=http://plant-registry   │
│                                                     │
│  Container: plant-registry                         │
│  ├─ Image: plant-registry:latest                   │
│  ├─ Port: 8000 (FastAPI)                           │
│  ├─ Env: DB_URL=postgresql://...                   │
│  ├─ Env: INFLUX_URL=http://influxdb:8086          │
│  └─ Depends: postgres, influxdb                    │
│                                                     │
│  Container: scada                                  │
│  ├─ Image: scada-system:latest                     │
│  ├─ Port: 3000 (NestJS)                            │
│  ├─ Env: REGISTRY_API=http://plant-registry       │
│  └─ Depends: plant-registry                        │
│                                                     │
│  Container: postgres                               │
│  ├─ Image: postgres:15-alpine                      │
│  ├─ Port: 5432                                     │
│  ├─ Volumes: /var/lib/postgresql/data              │
│  └─ Env: POSTGRES_DB=plant_registry               │
│                                                     │
│  Container: influxdb                               │
│  ├─ Image: influxdb:2.7-alpine                     │
│  ├─ Port: 8086                                     │
│  ├─ Volumes: /var/lib/influxdb2                    │
│  └─ Env: INFLUXDB_DB=greenhouse_metrics           │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📊 Telemetry Format (Arduino → Plant Registry)

```
INPUT (CSV from Arduino serial):
t1,h1,vpd1,w1,t2,h2,vpd2,w2,w_avg,ph_raw,ph_volt,ph_comp,
tds_raw,tds_volt,ec_uS,tds_ppm,gas_adc,gas_volt,floatTrig,
pump_running,pump_speed,thyristor,toggle_state,mode_idx

Example:
24.5,62.3,1.2,45.2,23.8,65.1,1.1,48.5,46.8,325,1.85,6.1,
450,2.3,1200,600,89,0.35,0,1,128,120,1,3

PARSED to dict:
{
  "temperature": 24.5,
  "humidity": 62.3,
  "vpd": 1.2,
  "soil_moisture": 45.2,
  "ec_uS_cm": 1200,
  "ph": 6.1,
  "tds_ppm": 600,
  ...
}

POSTED to Plant Registry:
POST /api/v1/plants/{plant_id}/telemetry
{
  "sensor_id": "DHT22_zone1",
  "sensor_type": "temperature",
  "timestamp": "2026-04-21T14:35:00Z",
  "readings": {
    "temperature": 24.5,
    "humidity": 62.3,
    "vpd": 1.2,
    "soil_moisture": 45.2,
    "ec_uS_cm": 1200,
    "ph": 6.1
  }
}

INGESTION in Plant Registry:
1. Validate readings schema
2. Write to InfluxDB (time-series)
3. Update sensor_readings table (metadata)
4. Return 200 OK

CONSUMPTION:
- Health engine reads from InfluxDB
- SCADA queries health endpoint
- Decisions made based on health score
```

---

## 🎨 Component Weight Distribution (Health Scoring)

```
Overall Health Score (0-100)
│
├─ 20% Temperature Score
│  └─ How close to target range
│
├─ 15% Humidity Score
│  └─ How close to target range
│
├─ 20% Moisture Score
│  └─ How close to target range (asymmetric: wet=bad)
│
├─ 15% Nutrition Score (EC/pH)
│  └─ Combined EC and pH deviation
│
├─ 15% Light Score
│  └─ How close to target intensity
│
└─ 15% Air Circulation Score
   └─ CO2, airflow (default if not measured)

Example calculation:
├─ Temp: 90 × 0.20 = 18.0
├─ Humidity: 92 × 0.15 = 13.8
├─ Moisture: 80 × 0.20 = 16.0
├─ Nutrition: 88 × 0.15 = 13.2
├─ Light: 95 × 0.15 = 14.25
└─ Air: 75 × 0.15 = 11.25
   ──────────────────────────
   TOTAL = 86.5 (out of 100)
```

---

## 🚀 Performance Targets

```
Operation                  Target      Acceptable  Critical
────────────────────────────────────────────────────────────
Create plant              < 50ms      < 100ms     > 500ms
List 100 plants          < 100ms      < 200ms     > 1s
Ingest telemetry         < 100ms      < 200ms     > 500ms
Query health score       < 500ms      < 1s        > 2s
Query history (30d)      < 1s         < 2s        > 5s
Calculate all health     < 30s        < 60s       > 120s
(1000 plants)
QR scanning              < 200ms      < 500ms     > 1s
────────────────────────────────────────────────────────────
Scale target: 10,000 plants (future)
```

---

## 📝 Quick Reference Commands

```bash
# Start system
docker-compose up -d

# Initialize database
python -c "from registry.database import init_db; init_db()"

# Run FastAPI
uvicorn registry.api:app --reload --port 8000

# Access API docs
open http://localhost:8000/docs

# Create test plant
curl -X POST http://localhost:8000/api/v1/plants/create \
  -H "Content-Type: application/json" \
  -d '{"species":"Tomato","cultivar":"Heirloom"}'

# Ingest sensor data
curl -X POST http://localhost:8000/api/v1/plants/{id}/telemetry \
  -H "Content-Type: application/json" \
  -d '{"sensor_id":"DHT22_z1","readings":{"temperature":24.5}}'

# Get health
curl http://localhost:8000/api/v1/plants/{id}/health

# View logs
docker-compose logs plant-registry

# Stop system
docker-compose down
```

---

**Print this page for quick reference during development!** 📌

