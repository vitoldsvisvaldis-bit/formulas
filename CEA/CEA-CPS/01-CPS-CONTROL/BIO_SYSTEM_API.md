# Smart-Home Bio-System REST API Reference

**Base URL:** `/api/v1`  
**Port:** 5000 (default)

---

## BIO-SYSTEM ENDPOINTS

### 1. `/bio/analyze` (GET)
**Full multi-layer system analysis**

Analyzes all 6 control layers (Climate, Root Zone, Energy, Resource, Signal, Time/State) and returns comprehensive diagnostic report with limiting factors, recommendations, and health score.

**Request:**
```bash
GET /api/v1/bio/analyze
```

**Response:**
```json
{
  "timestamp": "2026-04-20T10:30:45.123456",
  "current_state": "EXPANSION",
  "elapsed_days": 12.5,
  "layer_status": {
    "climate": {
      "layer": "climate",
      "status": "optimal",
      "severity": "ok",
      "t1": 24.5,
      "h1": 65,
      "vpd1": 1.2,
      "t2": 24.3,
      "h2": 64,
      "vpd2": 1.1,
      "limiting_factor": null
    },
    "root_zone": {
      "layer": "root_zone",
      "status": "optimal",
      "water_availability": "optimal",
      "ec": 1850,
      "ph": 5.8,
      "tds": 1200,
      "limiting_factor": null
    },
    "energy": {
      "layer": "energy",
      "status": "good",
      "par": 850,
      "spectrum": "full",
      "photoperiod_hours": 14,
      "limiting_factor": null
    },
    "resource": {
      "layer": "resource",
      "status": "optimal",
      "available": "high",
      "growth_vs_accumulation": 0.75,
      "limiting_factor": null
    },
    "signal": {
      "layer": "signal",
      "growth_signal": "high",
      "stress_signal": "none",
      "mode": "expansion",
      "allocation_signal": "default",
      "limiting_factor": null
    },
    "time_state": {
      "layer": "time_state",
      "current_state": "EXPANSION",
      "elapsed_days": 12.5,
      "state_history": [
        {"state": "INIT", "elapsed_days": 0.2},
        {"state": "BUILD", "elapsed_days": 8.5}
      ],
      "limiting_factor": null
    }
  },
  "limiting_factors": [],
  "dominant_flow": "balanced",
  "recommendation": {
    "action_type": "maintain",
    "reason": "System in optimal balance for current state",
    "expected_timeframe": "continuous",
    "effect": "sustained growth"
  },
  "system_health": {
    "score": 100,
    "status": "excellent",
    "limiting_factor_count": 0
  }
}
```

---

### 2. `/bio/state` (GET)
**Quick system state snapshot**

Returns simplified current state (for dashboards, quick checks).

**Request:**
```bash
GET /api/v1/bio/state
```

**Response:**
```json
{
  "current_state": "EXPANSION",
  "elapsed_days": 12.5,
  "climate_status": "optimal",
  "root_zone_status": "optimal",
  "energy_status": "good",
  "signal_mode": "expansion",
  "last_analysis": { ... }  // Last full analysis object
}
```

---

### 3. `/bio/layers` (GET)
**Detailed layer-by-layer status**

Get status of all 6 control layers (useful for detailed diagnostics).

**Request:**
```bash
GET /api/v1/bio/layers
```

**Response:**
```json
{
  "climate": { ... },
  "root_zone": { ... },
  "energy": { ... },
  "resource": { ... },
  "signal": { ... },
  "time_state": { ... }
}
```

---

### 4. `/bio/health` (GET)
**System health score**

Returns overall health (0-100 scale) and limiting factors summary.

**Request:**
```bash
GET /api/v1/bio/health
```

**Response:**
```json
{
  "health": {
    "score": 100,
    "status": "excellent",
    "limiting_factor_count": 0
  },
  "current_state": "EXPANSION",
  "limiting_factors": []
}
```

**Health Score Interpretation:**
- 90-100: **Excellent** → System balanced, continue current management
- 75-89: **Good** → Minor limiting factors, monitor closely
- 60-74: **Fair** → Multiple limiting factors, intervention needed
- 40-59: **Poor** → Significant stress, immediate correction required
- < 40: **Critical** → Severe imbalance, emergency intervention

---

### 5. `/bio/recommendation` (GET)
**Management recommendation**

Returns recommended action based on current limiting factors and system state.

**Request:**
```bash
GET /api/v1/bio/recommendation
```

**Response:**
```json
{
  "recommendation": {
    "action_type": "reduce_vpd",
    "reason": "High vapor pressure deficit stressing transpiration",
    "methods": [
      "increase humidity",
      "reduce temperature",
      "increase airflow"
    ],
    "expected_timeframe": "1-3 hours",
    "effect": "reduced water stress, improved stability"
  },
  "dominant_flow": "water",
  "limiting_factors": ["HIGH_VPD_STRESS"]
}
```

**Common Action Types:**
- `maintain` - System optimal, no changes needed
- `reduce_vpd` - High VPD stress detected
- `increase_irrigation` - Root zone water limited
- `increase_light` - Energy input insufficient
- `reduce_ec` - Salt stress from high EC
- `investigate` - Unknown limiting factor, needs diagnosis

---

### 6. `/bio/log` (GET)
**Analysis history**

Get last N analysis entries (useful for trending, decision history).

**Request:**
```bash
GET /api/v1/bio/log?limit=20
```

**Query Parameters:**
- `limit`: Number of entries to return (default: 20, max: 100)

**Response:**
```json
{
  "log": [
    { ... analysis object ... },
    { ... analysis object ... }
  ],
  "total_entries": 87
}
```

---

### 7. `/bio/reset` (POST)
**Clear analysis history**

Reset all analysis logs (useful for starting new cycle or clearing debug data).

**Request:**
```bash
POST /api/v1/bio/reset
Content-Type: application/json
```

**Response:**
```json
{
  "status": "ok",
  "message": "Bio-system analysis log cleared"
}
```

---

## INTEGRATION WITH EXISTING ENDPOINTS

Bio-system data is also available through:

### Cycle Status: `GET /cycle/status`
```json
{
  "running": true,
  "lights_auto": true,
  "cycle_start_ts": 1713619200.0,
  "elapsed_days": 12.5,
  "current_stage_idx": 2,
  "last_stage_idx": 2
}
```

Bio-system is automatically invoked here and provides context for state transitions.

---

## SYSTEM STATE MACHINE

```
INIT (0-3 days)
  ↓ Structure established
BUILD (3-10 days)
  ↓ Vegetative growth complete
EXPANSION (10-25 days)
  ↓ Maximum growth power achieved
TRANSITION (25-35 days)
  ↓ Switching to output mode
PRODUCTION (35-50 days)
  ↓ Output accumulation complete
STABILIZATION (50-60 days)
  ↓ Quality stabilization
RIPENING (60+ days)
  → Cycle complete
```

---

## LIMITING FACTORS (Common)

### Climate Layer:
- `HIGH_VPD_STRESS` (VPD > 2.5)
- `LOW_VPD_DISEASE_RISK` (VPD < 0.2)
- `COLD_STRESS` (T < 15°C)
- `HEAT_STRESS` (T > 32°C)

### Root Zone:
- `WATER_LIMITED` (w_avg < 30%)
- `SALT_STRESS` (EC > 2200 µS/cm)
- `PH_OUT_OF_RANGE` (pH < 5.0 or > 7.0)

### Energy:
- `LIGHT_LIMITED` (PAR < 200 µmol/m²/s)
- `SHORT_PHOTOPERIOD` (< 10 hours)

### Resource:
- `NUTRIENT_LIMITED` (EC < 1200)

### Signal:
- `SEVERE_STRESS` (Multiple simultaneous limiting factors)

---

## USAGE EXAMPLES

### Example 1: Get comprehensive analysis every 5 minutes
```python
import requests
import time

while True:
    resp = requests.get("http://localhost:5000/api/v1/bio/analyze")
    data = resp.json()
    
    print(f"State: {data['current_state']}")
    print(f"Health: {data['system_health']['status']} ({data['system_health']['score']}/100)")
    print(f"Limiting: {data['limiting_factors']}")
    print(f"Action: {data['recommendation']['action_type']}")
    
    time.sleep(300)  # 5 minutes
```

### Example 2: Alert on critical health score
```python
resp = requests.get("http://localhost:5000/api/v1/bio/health")
health = resp.json()["health"]

if health["score"] < 40:
    print(f"🚨 CRITICAL: Health {health['score']}/100 - {health['status']}")
    send_alert()
```

### Example 3: Apply recommendation automatically
```python
resp = requests.get("http://localhost:5000/api/v1/bio/recommendation")
rec = resp.json()["recommendation"]

if rec["action_type"] == "reduce_vpd":
    # Increase humidity via climate control API
    requests.post("http://localhost:5000/humidifier", 
                  json={"speed": 100})

elif rec["action_type"] == "increase_irrigation":
    # Increase pump speed via pump control API
    requests.post("http://localhost:5000/pump",
                  json={"cmd": "speed", "speed": 200})
```

---

## DAEMON THREAD INTEGRATION

**cycle_engine** now includes bio-system analysis:
- Runs analysis every ~2 seconds (CYCLE_ENGINE_SLEEP_S)
- Logs health status and limiting factors
- Provides context for light spectrum selection based on system state

No additional configuration needed - bio-system is automatically initialized on first API call.

---

## NOTES

- All timestamps are ISO-8601 format
- System state machine transitions are based on elapsed_days (not calendar dates)
- Limiting factors are collected from all 6 layers and ranked by severity
- Health score = 100 - (15 × number_of_limiting_factors)
- Response times: < 100ms for all endpoints
