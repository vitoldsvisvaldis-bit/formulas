# Plant Registry + Digital Plant Profile System
## Quick Start Guide

**Version**: 0.1.0  
**Status**: MVP Ready  
**Last Updated**: April 2026

---

## 📋 Table of Contents

1. [Installation](#installation)
2. [Setup](#setup)
3. [Configuration](#configuration)
4. [Usage](#usage)
5. [API Examples](#api-examples)
6. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- InfluxDB 2.0+
- Docker & Docker Compose (recommended)

### Step 1: Add Dependencies

Update `smart-home/requirements.txt`:

```txt
# Existing
flask
flask-socketio
eventlet
pyserial
python-telegram-bot==20.3

# New - Plant Registry
fastapi==0.104.1
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
influxdb-client==1.36.1
pydantic==2.5.0
python-qrcode==7.4.2
pillow==10.1.0
apscheduler==3.10.4
uvicorn==0.24.0
```

Install:

```bash
pip install -r requirements.txt
```

### Step 2: Database Setup

**Option A: Docker Compose (Recommended)**

Update root `docker-compose.yml`:

```yaml
version: '3.8'

services:
  # Existing services...
  
  # Add PostgreSQL
  postgres:
    image: postgres:15-alpine
    container_name: plant-registry-db
    environment:
      POSTGRES_DB: plant_registry
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Add InfluxDB
  influxdb:
    image: influxdb:2.7-alpine
    container_name: plant-registry-timeseries
    environment:
      INFLUXDB_DB: greenhouse_metrics
      INFLUXDB_ADMIN_USER: admin
      INFLUXDB_ADMIN_PASSWORD: adminpass
      INFLUXDB_HTTP_AUTH_ENABLED: "true"
    volumes:
      - influxdb_data:/var/lib/influxdb2
    ports:
      - "8086:8086"
    healthcheck:
      test: ["CMD", "influx", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
  influxdb_data:
```

Start services:

```bash
docker-compose up -d
```

**Option B: Manual Installation**

PostgreSQL:
```bash
# macOS
brew install postgresql
brew services start postgresql

# Ubuntu
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

InfluxDB:
```bash
# macOS
brew install influxdb
brew services start influxdb

# Ubuntu
wget https://dl.influxdata.com/influxdb/releases/influxdb2-2.7.0-amd64.deb
sudo dpkg -i influxdb2-2.7.0-amd64.deb
sudo systemctl start influxdb
```

---

## Configuration

### Environment Variables

Create `.env` file in `smart-home/` directory:

```env
# Plant Registry - Database
PLANT_REGISTRY_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/plant_registry
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
DB_POOL_RECYCLE=3600
SQLALCHEMY_ECHO=false

# Plant Registry - InfluxDB
INFLUX_URL=http://localhost:8086
INFLUX_ORG=smart-home
INFLUX_BUCKET=greenhouse_metrics
INFLUX_TOKEN=your_influx_token_here

# Existing configuration
HOST=0.0.0.0
PORT=5000
SERIAL_BAUD=115200
SERIAL_TIMEOUT=0.1
LOG_LEVEL=INFO
```

### Initialize Database

```python
from smart_home.registry.database import init_db

# In Python shell or startup script
init_db()
print("✓ Database initialized")
```

Or via CLI:

```bash
python -c "from smart_home.registry.database import init_db; init_db()"
```

---

## Setup

### Step 1: Create Registry Directory

```bash
cd smart-home
mkdir -p registry
touch registry/__init__.py
```

Copy the provided files:
- `models.py`
- `schemas.py`
- `database.py`
- `influx_client.py`
- `health_engine.py`
- `api.py`

### Step 2: Integrate with FastAPI

Create `smart-home/main_fastapi.py`:

```python
"""
FastAPI entry point for Plant Registry
Runs alongside existing Flask app
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from registry import router, init_db, health_check

# Initialize database
init_db()

# Create app
app = FastAPI(
    title="Plant Registry API",
    description="Digital plant profile system for greenhouse automation",
    version="0.1.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router
app.include_router(router)

# Health check
@app.get("/health")
async def health():
    db_ok = health_check()
    return {"status": "ok" if db_ok else "degraded", "database": db_ok}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Run:

```bash
python main_fastapi.py
```

Access Swagger docs at: http://localhost:8000/docs

### Step 3: Schedule Health Calculations

Add to `smart-home/app.py` (existing Flask app):

```python
from apscheduler.schedulers.background import BackgroundScheduler
from registry.health_engine import calculate_all_plant_health
from registry.database import SessionLocal
from registry.influx_client import get_influx_client

# Initialize scheduler
scheduler = BackgroundScheduler()

def health_calculation_job():
    """Hourly health calculation"""
    db = SessionLocal()
    influx = get_influx_client()
    try:
        calculate_all_plant_health(db, influx)
        print("✓ Health calculation completed")
    except Exception as e:
        print(f"✗ Health calculation failed: {e}")
    finally:
        db.close()

# Schedule
scheduler.add_job(health_calculation_job, 'interval', hours=1, id='health_calc')
scheduler.start()
```

---

## Usage

### API Examples

**Create Plant:**

```bash
curl -X POST http://localhost:8000/api/v1/plants/create \
  -H "Content-Type: application/json" \
  -d '{
    "species": "Cannabis sativa",
    "cultivar": "Northern Lights",
    "location": {
      "zone": "greenhouse_1",
      "container": "pot_23",
      "x": 2.5,
      "y": 3.2
    },
    "tags": {"batch": "2026_001"}
  }'
```

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "qr_code": "QR_550e8400",
  "species": "Cannabis sativa",
  "cultivar": "Northern Lights",
  "current_stage": "seedling",
  "age_days": 0,
  "health_score": 100.0,
  "stress_index": 0.0,
  "is_alive": true,
  "created_at": "2026-04-21T10:00:00Z"
}
```

**Ingest Sensor Data:**

```bash
curl -X POST http://localhost:8000/api/v1/plants/550e8400-e29b-41d4-a716-446655440000/telemetry \
  -H "Content-Type: application/json" \
  -d '{
    "sensor_id": "DHT22_zone1",
    "sensor_type": "temperature",
    "readings": {
      "temperature": 24.5,
      "humidity": 62.3,
      "vpd": 1.2
    }
  }'
```

**Get Plant Health:**

```bash
curl http://localhost:8000/api/v1/plants/550e8400-e29b-41d4-a716-446655440000/health
```

Response:
```json
{
  "plant_id": "550e8400-e29b-41d4-a716-446655440000",
  "overall_health": 87.5,
  "stress_level": 12.4,
  "growth_trend": "improving",
  "components": {
    "temperature_score": {"name": "temperature_score", "score": 92.0, "status": "normal"},
    "humidity_score": {"name": "humidity_score", "score": 85.3, "status": "normal"},
    "moisture_score": {"name": "moisture_score", "score": 88.2, "status": "normal"}
  },
  "anomalies": []
}
```

**Get Sensor History:**

```bash
curl "http://localhost:8000/api/v1/plants/550e8400-e29b-41d4-a716-446655440000/history?metric=temperature&start=2026-04-15T00:00:00&end=2026-04-21T23:59:59&resolution=5m"
```

**List Plants:**

```bash
curl "http://localhost:8000/api/v1/plants?zone=greenhouse_1&stage=flowering&per_page=50"
```

**Log Event:**

```bash
curl -X POST http://localhost:8000/api/v1/plants/550e8400-e29b-41d4-a716-446655440000/events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "irrigation",
    "description": "Daily watering",
    "irrigation_volume_ml": 500,
    "automated": true,
    "trigger_source": "SCADA_rule_5"
  }'
```

---

## Integration with Existing System

### Arduino → Smart-Home → Plant Registry

**Flow:**

1. **Arduino** sends CSV: `24.5,62.3,1.2,45.2,...` (serial at 115200 baud)
2. **Smart-home Flask app** receives in `serial_reader()` thread
3. **Plant Registry listener** (new) maps sensor to plant
4. **POST to telemetry endpoint** with mapped plant_id
5. **InfluxDB** stores time-series data
6. **Health engine** calculates scores hourly
7. **SCADA control loop** queries recommendations

**Add to smart-home/app.py:**

```python
import requests
import json

# Sensor-to-plant mapping
SENSOR_PLANT_MAP = {
    "DHT22_zone1": "550e8400-e29b-41d4-a716-446655440000",
    "soil_moisture_pot23": "550e8400-e29b-41d4-a716-446655440001",
}

def send_telemetry_to_registry(sensor_id, readings):
    """Send sensor readings to Plant Registry"""
    plant_id = SENSOR_PLANT_MAP.get(sensor_id)
    if not plant_id:
        return
    
    try:
        requests.post(
            f"http://localhost:8000/api/v1/plants/{plant_id}/telemetry",
            json={
                "sensor_id": sensor_id,
                "readings": readings,
            }
        )
    except Exception as e:
        logger.error(f"Registry telemetry failed: {e}")

# In serial_reader() after parsing CSV:
sensor_data = {
    "temperature": t1,
    "humidity": h1,
    "vpd": vpd1,
    "soil_moisture": w1,
    "ec": ec,
    "ph": ph,
}
send_telemetry_to_registry("DHT22_zone1", sensor_data)
```

---

## Troubleshooting

### Database Connection Error

```
Error: "could not connect to server: Connection refused"
```

**Solution:**

1. Check PostgreSQL is running: `sudo systemctl status postgresql`
2. Verify DATABASE_URL in `.env`
3. Check credentials: `psql -U postgres -d plant_registry`

### InfluxDB Connection Error

```
Error: "Cannot connect to InfluxDB"
```

**Solution:**

1. Check InfluxDB is running: `curl http://localhost:8086/ping`
2. Generate token: InfluxDB UI → Admin → API Tokens → Generate
3. Update INFLUX_TOKEN in `.env`

### No Sensor Data

```
HTTPException: No sensor data found
```

**Solution:**

1. Verify telemetry endpoint is receiving data: POST test
2. Check InfluxDB bucket exists
3. Verify plant_id is correct UUID format
4. Check sensor readings are being written: InfluxDB UI → Data Explorer

### Health Score Always 0

```
Overall health is 0.0 for all plants
```

**Solution:**

1. Check health_engine.py is configured correctly
2. Verify sensor data is in valid ranges
3. Run health calculation manually:
   ```python
   from registry.health_engine import calculate_all_plant_health
   from registry.database import SessionLocal
   from registry.influx_client import get_influx_client
   
   db = SessionLocal()
   influx = get_influx_client()
   calculate_all_plant_health(db, influx)
   ```

### Slow Queries

**Symptoms:** Health endpoint takes > 2 seconds

**Solution:**

1. Add database indexes:
   ```sql
   CREATE INDEX idx_plants_zone_stage ON plants(zone_id, current_stage);
   CREATE INDEX idx_health_logs_plant_timestamp ON health_logs(plant_id, timestamp DESC);
   ```

2. Increase InfluxDB retention policy:
   ```bash
   influx retention list
   ```

3. Enable query caching in InfluxDB UI

---

## Next Steps

1. ✅ Deploy PostgreSQL + InfluxDB
2. ✅ Create Plant records via API
3. ✅ Ingest sensor data from Arduino
4. ✅ Monitor health scores
5. ⏳ Add QR code scanning UI
6. ⏳ Implement mobile app (React Native)
7. ⏳ Build valuation engine
8. ⏳ Export/auction layer

---

## Support

**Issues?** Check:
- [Registry module notes](./README.md)
- [API Endpoints](./api.py) - Swagger docs at `/docs`
- [Models](./models.py) - SQLAlchemy schema
- [Health Engine](./health_engine.py) - Scoring logic

---

**Deployment:** follow the controller deployment section in [`../README.md`](../README.md); the former production deployment guide is not present in this tree.
