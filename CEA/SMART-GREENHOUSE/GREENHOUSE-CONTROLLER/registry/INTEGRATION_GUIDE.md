# Plant Registry + SCADA System Integration Guide
## How to Connect Plant Profiles to Automation Control Loops

**Status**: Integration Ready  
**Version**: 0.1.0  
**Date**: April 2026

---

## 📋 Overview

This guide explains how to integrate the new **Plant Registry** module with your existing:
- **Smart-Home Flask App** (Arduino serial communication)
- **SCADA System** (NestJS multi-speed control loops)

The result: Plant profiles automatically guide automation decisions.

---

## 🔄 Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    ARDUINO CONTROLLER                           │
│  Sensors: DHT22, soil moisture, EC, pH, light                  │
│  Actuators: pumps, lights, heaters, fans                       │
│  Output: CSV telemetry at 115200 baud                          │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ↓ (Serial port /dev/ttyUSB0)
        
┌─────────────────────────────────────────────────────────────────┐
│           SMART-HOME FLASK APP (app.py)                        │
│                                                                 │
│  ┌──────────────────┐      ┌──────────────────┐                │
│  │ serial_reader()  │──→   │ latest_sensor    │                │
│  │ (5 threads)      │      │ _data dict       │                │
│  └──────────────────┘      └─────────┬────────┘                │
│                                      │                         │
│  ┌──────────────────┐      ┌─────────↓────────┐                │
│  │ mode_engine()    │←─────│ Pin states,      │                │
│  │ (controls relay) │      │ automation mode  │                │
│  └──────────────────┘      └──────────────────┘                │
│                                                                 │
│  [WebSocket to UI] [REST API: /api/v1/*]                       │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ↓ (Localhost:5000)
        
┌─────────────────────────────────────────────────────────────────┐
│       PLANT REGISTRY (NEW MODULE) - FastAPI                    │
│       Running on localhost:8000                                │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │ [Telemetry Listener]                                │      │
│  │ POST /api/v1/plants/{id}/telemetry                 │      │
│  │ ├─ Parse sensor readings                           │      │
│  │ ├─ Write to InfluxDB (time-series)                │      │
│  │ └─ Update PostgreSQL (metadata)                    │      │
│  └──────────────┬───────────────────────────────────────┘      │
│                 │                                              │
│  ┌──────────────↓───────────────────────────────────────┐      │
│  │ [Health Scoring Engine] (hourly job)               │      │
│  │ ├─ Query InfluxDB for sensor history               │      │
│  │ ├─ Calculate health score (0-100)                  │      │
│  │ ├─ Detect anomalies                                │      │
│  │ ├─ Determine growth trend                          │      │
│  │ └─ Write plant_health_computed to InfluxDB        │      │
│  └──────────────┬───────────────────────────────────────┘      │
│                 │                                              │
│  ┌──────────────↓───────────────────────────────────────┐      │
│  │ [API Endpoints] - Query for decision-making        │      │
│  │ GET /api/v1/plants/{id}/health                     │      │
│  │ GET /api/v1/plants/{id}/recommendations            │      │
│  │ GET /api/v1/plants/{id}/history                    │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                 │
│  [PostgreSQL] [InfluxDB]                                      │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ↓ (Queries from SCADA)
        
┌─────────────────────────────────────────────────────────────────┐
│           SCADA SYSTEM (NestJS)                                │
│       Multi-speed control loops (FAST, MEDIUM, SLOW)           │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │ MEDIUM_LOOP (5 min) - Decision Making              │      │
│  │                                                     │      │
│  │  1. GET /plants/{id}/health                        │      │
│  │  2. Check stress_level > 30?                       │      │
│  │  3. GET /plants/{id}/recommendations               │      │
│  │  4. Compare with sensors                           │      │
│  │  5. Adjust setpoints (temp, humidity, etc)        │      │
│  │  6. Post commands to Arduino via smart-home API   │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │ SLOW_LOOP (1 hour) - Strategic Planning           │      │
│  │                                                     │      │
│  │  1. GET /plants/{id}/health/history?days=7        │      │
│  │  2. Analyze growth trend                          │      │
│  │  3. Check for stage transition trigger            │      │
│  │  4. Plan week schedule                            │      │
│  └──────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔌 Integration Points

### 1. Sensor Data Ingestion

**Location**: Smart-Home App → Plant Registry  
**Protocol**: HTTP POST  
**Frequency**: Every 5 minutes (configurable)

**Current State** (Flask app):

```python
# app.py - serial_reader() thread
while not stop_threads:
    try:
        line = ser.readline().decode('utf-8').strip()
        if not line:
            continue
        
        # Parse CSV: t1,h1,vpd1,w1,t2,h2,...
        fields = line.split(',')
        latest_sensor_data = {
            'temperature': float(fields[0]),
            'humidity': float(fields[1]),
            'vpd': float(fields[2]),
            'soil_moisture': float(fields[3]),
            'ec': float(fields[9]),
            'ph': float(fields[10]),
            # ... more fields
        }
```

**Integration**: Add telemetry forward

```python
# In serial_reader() after parsing
def forward_to_registry(sensor_data):
    """Send sensor data to Plant Registry"""
    import requests
    import logging
    
    logger = logging.getLogger(__name__)
    
    # Map sensor zones to plant IDs
    SENSOR_TO_PLANT = {
        "zone_1": "550e8400-e29b-41d4-a716-446655440000",
        "zone_2": "550e8400-e29b-41d4-a716-446655440001",
    }
    
    for zone_key, plant_id in SENSOR_TO_PLANT.items():
        try:
            response = requests.post(
                f"http://localhost:8000/api/v1/plants/{plant_id}/telemetry",
                json={
                    "sensor_id": f"DHT22_{zone_key}",
                    "sensor_type": "temperature",
                    "readings": sensor_data,
                },
                timeout=2,
            )
            if response.status_code == 200:
                logger.debug(f"✓ Telemetry sent to {plant_id}")
            else:
                logger.error(f"✗ Registry error: {response.status_code}")
        except Exception as e:
            logger.warning(f"Registry unreachable: {e}")

# Call in serial_reader loop
forward_to_registry(latest_sensor_data)
```

### 2. Health-Based Control Decisions

**Location**: SCADA → Plant Registry (queries)  
**Protocol**: HTTP GET (REST)  
**Frequency**: Every 5 minutes (MEDIUM_LOOP)

**SCADA Controller** (mediumLoop in NestJS):

```typescript
// src/control/control.service.ts

async mediumLoop() {
  // Get all active plants
  const plants = await this.plantService.getAllActive();
  
  for (const plant of plants) {
    // Query Plant Registry for health status
    try {
      const health = await this.queryPlantHealth(plant.registryId);
      const recommendations = await this.queryPlantRecommendations(plant.registryId);
      
      // Decision logic based on plant health
      if (health.stress_level > 40) {
        // Plant is stressed - emergency response
        this.logger.warn(`Plant ${plant.id} stress_level=${health.stress_level}`);
        
        // Adjust environmental parameters
        const currentState = this.sensorStream.getLatestState();
        
        if (health.anomalies.some(a => a.type === 'low_humidity')) {
          // Increase humidifier
          this.deviceManager.sendCommand('HUMIDIFIER_ON');
        }
        
        if (health.anomalies.some(a => a.type === 'high_temperature')) {
          // Increase ventilation
          this.deviceManager.sendCommand('FAN_SPEED_100');
        }
      }
      
      // Normal operation - maintain setpoints
      const targets = recommendations.environmental_targets;
      this.climateControl.setTargets({
        temperature: {min: targets.temperature_min, max: targets.temperature_max},
        humidity: {min: targets.humidity_min, max: targets.humidity_max},
        ec: {min: targets.ec_min, max: targets.ec_max},
      });
      
    } catch (error) {
      this.logger.error(`Registry query failed: ${error.message}`);
      // Fallback to default control
    }
  }
}

private async queryPlantHealth(plantId: string) {
  const response = await fetch(`http://localhost:8000/api/v1/plants/${plantId}/health`);
  return response.json();
}

private async queryPlantRecommendations(plantId: string) {
  const response = await fetch(`http://localhost:8000/api/v1/plants/${plantId}/recommendations`);
  return response.json();
}
```

### 3. Stage Transition Triggers

**Location**: Plant Registry → SCADA (events)  
**Protocol**: Webhook or REST query  
**Frequency**: Daily check (SLOW_LOOP)

**Plant Registry** tracks stage transitions:

```python
# health_engine.py
def check_stage_transitions(db: Session, plant_id: UUID):
    """Check if plant should transition to next stage"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    
    age_thresholds = {
        "seedling": 14,      # days
        "vegetative": 60,
        "flowering": 90,
    }
    
    next_stages = {
        "seedling": PlantStage.VEGETATIVE,
        "vegetative": PlantStage.FLOWERING,
        "flowering": PlantStage.MATURE,
    }
    
    days_elapsed = (datetime.utcnow() - plant.planted_date).days
    threshold = age_thresholds.get(plant.current_stage.value, 999)
    
    # Auto-transition on age
    if days_elapsed >= threshold:
        old_stage = plant.current_stage
        new_stage = next_stages.get(old_stage.value)
        
        if new_stage:
            plant.current_stage = new_stage
            
            transition = StageTransition(
                plant_id=plant.id,
                from_stage=old_stage,
                to_stage=new_stage,
                trigger_reason="age_threshold",
                auto_triggered=True,
                age_days=days_elapsed,
            )
            
            db.add(transition)
            db.commit()
            
            # Notify SCADA via webhook
            notify_scada_of_transition(str(plant.id), old_stage.value, new_stage.value)
```

**SCADA receives notification** (webhook endpoint):

```typescript
// POST /webhooks/plant/stage-changed
@Post('/plant/stage-changed')
async handleStageChange(@Body() payload: {plantId: string, fromStage: string, toStage: string}) {
  this.logger.log(`Plant ${payload.plantId} transitioned: ${payload.fromStage} → ${payload.toStage}`);
  
  // Load new stage-specific recipes
  const recipes = await this.recipeService.getStageRecipes(payload.toStage);
  
  // Apply light recipe
  if (recipes.light) {
    await this.lightControl.applyRecipe(recipes.light);
  }
  
  // Adjust climate setpoints
  if (recipes.climate) {
    this.climateControl.setTargets(recipes.climate);
  }
}
```

### 4. Event Logging

**Location**: SCADA → Plant Registry (events)  
**Protocol**: HTTP POST  
**Events**: Irrigation, fertilization, treatments, pruning

**Smart-Home Flask App** (when actuator fires):

```python
# app.py - event logging

def log_to_registry(plant_id, event_type, details):
    """Log event to Plant Registry"""
    import requests
    
    payload = {
        "event_type": event_type,
        "description": details.get("description", ""),
    }
    
    if event_type == "irrigation":
        payload["irrigation_volume_ml"] = details.get("volume_ml", 500)
        payload["automated"] = True
        payload["trigger_source"] = details.get("source", "SCADA_rule")
    
    elif event_type == "fertilization":
        payload["nutrition_added"] = details.get("nutrients", {})
        payload["nutrition_solution_ppm"] = details.get("ppm", 1200)
    
    try:
        requests.post(
            f"http://localhost:8000/api/v1/plants/{plant_id}/events",
            json=payload,
        )
    except Exception as e:
        logger.warning(f"Event logging failed: {e}")

# Example: Log irrigation when pump starts
if pump_state_changed_to_on:
    log_to_registry(
        plant_id="550e8400-e29b-41d4-a716-446655440000",
        event_type="irrigation",
        details={
            "volume_ml": 500,
            "description": "Automatic daily watering",
            "source": "SCADA_AutoWater_Zone1",
        }
    )
```

---

## 📊 Query Examples from SCADA

### Example 1: Check Plant Stress Before Watering

```typescript
// SCADA decision: Should I water this plant more?

const plantHealth = await fetch('http://localhost:8000/api/v1/plants/uuid/health')
  .then(r => r.json());

const soilMoisture = latestSensorData.soil_moisture;

if (plantHealth.stress_level > 50 && soilMoisture < 40) {
  // Plant stressed AND dry → increase watering
  this.deviceManager.sendCommand('PUMP_SPEED_150');
  logger.warn(`Stress response: increasing irrigation for ${plant.id}`);
}
```

### Example 2: Adjust Light Intensity Based on Growth

```typescript
// Check if plant is growing normally

const history = await fetch('http://localhost:8000/api/v1/plants/uuid/health/history?days=7')
  .then(r => r.json());

const trend = history.health_trend;
const recentScore = trend[trend.length - 1].score;
const previousScore = trend[0].score;

if (recentScore < previousScore * 0.9) {
  // Health declining → reduce light stress
  this.lightControl.setIntensity(80);
  logger.warn(`Declining health: reducing light intensity`);
}
```

### Example 3: Prepare for Harvest

```typescript
// SLOW_LOOP: Check when to expect harvest

for (const plant of activePlants) {
  const stages = await fetch(`http://localhost:8000/api/v1/plants/${plant.id}/stages`)
    .then(r => r.json());
  
  const daysToHarvest = this.calculateDaysToHarvest(stages.current_stage, stages.age_days);
  
  if (daysToHarvest === 7) {
    // Harvest in 1 week - prepare
    this.logger.log(`Harvest scheduled in 7 days for ${plant.id}`);
    this.lightControl.setIntensity(60); // Taper lighting
    this.deviceManager.sendCommand('REDUCE_NITROGEN'); // Stop vegetative nutrients
  }
}
```

---

## 🛠 Configuration Files

### docker-compose.yml (Root)

```yaml
version: '3.8'

services:
  smart-home:
    image: smart-home:latest
    ports:
      - "5000:5000"
    depends_on:
      - plant-registry-db
      - plant-registry-timeseries
    environment:
      FLASK_ENV: production
      REGISTRY_API_URL: http://plant-registry:8000

  plant-registry:
    image: plant-registry:latest
    ports:
      - "8000:8000"
    depends_on:
      - plant-registry-db
      - plant-registry-timeseries
    environment:
      PLANT_REGISTRY_DATABASE_URL: postgresql://postgres:postgres@plant-registry-db:5432/plant_registry
      INFLUX_URL: http://plant-registry-timeseries:8086

  scada:
    image: scada-system:latest
    ports:
      - "3000:3000"
    depends_on:
      - plant-registry
    environment:
      REGISTRY_API: http://plant-registry:8000

  plant-registry-db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: plant_registry
      POSTGRES_PASSWORD: postgres
    volumes:
      - registry_pg_data:/var/lib/postgresql/data

  plant-registry-timeseries:
    image: influxdb:2.7-alpine
    environment:
      INFLUXDB_DB: greenhouse_metrics
    volumes:
      - registry_influx_data:/var/lib/influxdb2

volumes:
  registry_pg_data:
  registry_influx_data:
```

### .env (Smart-Home)

```env
# Registry integration
REGISTRY_API_URL=http://localhost:8000
REGISTRY_ENABLED=true
REGISTRY_TELEMETRY_INTERVAL=300  # seconds

# Sensor to plant mapping
SENSOR_PLANT_MAP='{"DHT22_zone1": "uuid1", "DHT22_zone2": "uuid2"}'
```

---

## 🧪 Testing Integration

### 1. Health Check

```bash
# Check all services
curl http://localhost:5000/health      # Flask
curl http://localhost:8000/health      # FastAPI
curl http://localhost:3000/health      # SCADA
```

### 2. Create Test Plant

```bash
curl -X POST http://localhost:8000/api/v1/plants/create \
  -H "Content-Type: application/json" \
  -d '{
    "species": "Tomato",
    "cultivar": "Heirloom",
    "location": {"zone": "greenhouse_1", "container": "pot_1"}
  }'
```

### 3. Simulate Sensor Data

```bash
for i in {1..10}; do
  curl -X POST http://localhost:8000/api/v1/plants/{UUID}/telemetry \
    -H "Content-Type: application/json" \
    -d "{
      \"sensor_id\": \"DHT22_zone1\",
      \"readings\": {
        \"temperature\": $((20 + RANDOM % 10)),
        \"humidity\": $((50 + RANDOM % 30)),
        \"soil_moisture\": $((40 + RANDOM % 40))
      }
    }"
  sleep 60
done
```

### 4. Verify Health Calculation

```bash
# Should trigger health calculation hourly
curl http://localhost:8000/api/v1/plants/{UUID}/health
```

### 5. Test SCADA Query

```typescript
// In NestJS test
const response = await this.http.get('http://localhost:8000/api/v1/plants/{id}/health').toPromise();
expect(response.overall_health).toBeLessThanOrEqual(100);
```

---

## 📈 Performance Considerations

| Operation | Latency Target | Notes |
|-----------|-----------------|-------|
| Telemetry ingestion | < 100ms | async write to InfluxDB |
| Health query | < 500ms | uses pg connection pool |
| History query (7d) | < 1s | InfluxDB aggregation |
| Stage transition check | < 50ms | simple age comparison |
| SCADA medium loop | < 2s | 5 min interval OK |

**Optimization tips:**

```python
# Cache health scores for 5 min
from functools import lru_cache
from datetime import datetime, timedelta

class HealthCache:
    def __init__(self):
        self.cache = {}
        self.ttl = timedelta(minutes=5)
    
    def get(self, plant_id: str):
        if plant_id in self.cache:
            ts, value = self.cache[plant_id]
            if datetime.utcnow() - ts < self.ttl:
                return value
        return None
    
    def set(self, plant_id: str, value):
        self.cache[plant_id] = (datetime.utcnow(), value)
```

---

## ✅ Deployment Checklist

- [ ] PostgreSQL and InfluxDB running (Docker or native)
- [ ] Plant Registry API accessible from Smart-Home and SCADA
- [ ] Database initialized: `python -c "from registry.database import init_db; init_db()"`
- [ ] Sensor-to-plant mapping configured in `.env`
- [ ] SCADA endpoints updated to query Plant Registry
- [ ] Health calculation job scheduled (hourly)
- [ ] Telemetry forwarding enabled in Flask app
- [ ] Webhook endpoints registered for stage changes
- [ ] Event logging integrated for all actuators
- [ ] Tested end-to-end data flow
- [ ] Monitoring and alerting configured

---

## 🚀 Next Steps

1. **Week 1**: Deploy infrastructure (PostgreSQL, InfluxDB)
2. **Week 2**: Integrate telemetry forwarding from Flask app
3. **Week 3**: Connect SCADA queries, test health-based decisions
4. **Week 4**: Add mobile UI for plant scanning and monitoring
5. **Month 2**: Scale to multi-farm, add valuation engine

---

**Questions?** See [Registry module notes](./README.md) or [Quick Start](./QUICKSTART.md)
