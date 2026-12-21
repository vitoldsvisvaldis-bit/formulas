# CROP STEERING SYSTEM
## Integrated Bio-Process Control Specification

**Project:** Golden Greens Crop IoT System  
**Version:** 2.0 (Multi-Layer Bio-System Architecture)  
**Date:** April 2026  
**Status:** Production Ready  
**Canonical Source:** BIOCONTROLLER_SPEC.md + CROP_STEERING.md + CROP_STEERING_INTEGRATION_README.md

> **CONSOLIDATED DOCUMENT**: This file supersedes separate CROP_STEERING.md, BIOCONTROLLER_SPEC.md, and CROP_STEERING_INTEGRATION_README.md. Use this document as the single source of truth for crop steering architecture, control theory, and integration.

---

## TABLE OF CONTENTS

1. [System Architecture](#1-system-architecture)
2. [Bio-Process Control Theory](#2-bio-process-control-theory)
3. [4-Stream Control Architecture](#3-4-stream-control-architecture)
4. [Phase Machine & State Transitions](#4-phase-machine--state-transitions)
5. [Integration Guide](#5-integration-guide)
6. [API Reference](#6-api-reference)
7. [Operator Protocols](#7-operator-protocols)

---

## 1. SYSTEM ARCHITECTURE

### 1.1. Core Concept

**Crop Steering** is a precision agriculture control system that manages plant growth through physiological phase transitions. The system treats the plant as a **living dynamic system** balancing three fundamental flows:

```
Plant System = f(energy_input, hydraulic_state, environmental_pressure, internal_state)

Three Primary Flows:
  ├─ ENERGY (light: intensity, spectrum, photoperiod)
  ├─ HYDRAULIC (water: availability, osmotic potential, oxygen)
  └─ SIGNAL (hormonal: growth, stress, distribution, ripening)
```

Instead of calendar-based schedules, the system uses **real-time sensor feedback** to adaptively control growth through 7 discrete physiological phases.

### 1.2. Object of Control

The system manages:
- **Living bio-system** with phase-dependent dynamics
- **External environment** constraints (climate, light)
- **Internal state** pressures (age, developmental stage)
- **Resource flows** (water, nutrients, energy)

---

## 2. BIO-PROCESS CONTROL THEORY

### 2.1. Multi-Layer Architecture (6 Control Layers)

The system integrates 6 independent control layers, each managing a specific physiological dimension:

#### **Layer 1: Climate Control** (T, RH, VPD, CO₂)
- **Parameters**: Air temperature (day/night), relative humidity, vapor pressure deficit, CO₂ concentration, air circulation
- **Responsibility**:
  - Controls metabolic rate
  - Regulates transpiration intensity
  - Sets energetic ceiling for growth
- **Sensors**: 
  - Climate 1 zone: t1, h1, vpd1
  - Climate 2 zone: t2, h2, vpd2
  - CO₂: co2_ppm
- **Actuators**: Fans, humidifiers, heaters, CO₂ supply

**Control Setpoints by Phase**:
- INIT: 22–26°C, stable, minimal VPD
- BUILD: 24–28°C, higher VPD (1.0–1.4 kPa)
- TRANSITION: 22–26°C, tight VPD (0.8–1.1 kPa) ⚠️ CRITICAL
- PRODUCTION: 22–26°C, stable, VPD 1.0–1.3 kPa
- RIPENING: 18–24°C, dry (lower VPD), cooler

---

#### **Layer 2: Root Zone** (Water, EC/Osmotic Potential, O₂)
- **Parameters**: Water availability (VWC %), osmotic potential (EC as proxy), root zone oxygen
- **Responsibility**:
  - Manages water and nutrient transport
  - Stress signaling (drought, salinity)
  - System stability
- **Sensors**:
  - Soil moisture: w1, w2, w_avg (%)
  - Electrical conductivity: ec_uS_cm
  - pH: pH_units
  - Water temperature: water_temp_C (16–24°C range)
- **Actuators**: Irrigation pumps, drainage, nutrient solution dosing

**Control Setpoints by Phase**:
- INIT: EC 0.5–1.0 mS/cm (light)
- BUILD: EC 1.2–2.0 mS/cm (strong)
- TRANSITION: EC 1.2–1.8 mS/cm (reduced N)
- PRODUCTION: EC 1.2–2.0 mS/cm (strong)
- RIPENING: EC 0.8–1.4 mS/cm (fade)

---

#### **Layer 3: Energy Input** (Light: Intensity, Spectrum, Photoperiod)
- **Parameters**: PAR (µmol/m²/s), spectral composition (R, G, B, FR), photoperiod hours
- **Responsibility**:
  - Photosynthetic ceiling (maximum carbon fixation)
  - Morphogenesis (plant architecture)
  - Phase transitions (flowering via photoperiod/light quality)
- **Sensors**:
  - Light intensity (PPFD)
  - Spectral channels: UV, Cool White, Warm White, Red, Far-Red, Blue (top/bottom)
- **Actuators**: 6-channel LED panels, power regulation (thyristor)

**Control Setpoints by Phase**:
- INIT: 100–200 µmol/m²/s (gentle)
- BUILD: 400–800 µmol/m²/s (high)
- TRANSITION: 300–600 µmol/m²/s (reduced)
- PRODUCTION: 600–900 µmol/m²/s (maximum)
- RIPENING: 200–400 µmol/m²/s (stress signal)

---

#### **Layer 4: Resource Distribution** (Nutrients: N, P, K, Ca, Mg, Fe)
- **Parameters**: Macro/micronutrient availability, NPK ratios, elemental balance
- **Responsibility**:
  - Resource distribution between vegetative and reproductive organs
  - Growth vs storage allocation
  - Energy transformation efficiency
- **Control Logic**: Integrated with water balance via EC/TDS

**N:P:K Ratios by Phase**:
- INIT: 3-1-2 (minimal)
- BUILD: 20-10-10 (growth)
- TRANSITION: 10-30-20 (P/K boost)
- PRODUCTION: 12-12-36 (K dominant)
- RIPENING: 3-5-30 (K only, fade)

---

#### **Layer 5: Signal/Hormonal System** (Growth, Stress, Ripening Signals)
- **Parameters**: Auxin, cytokinin, gibberellin, abscisic acid (ABA) ratios
- **Responsibility**:
  - Transition between growth modes
  - Stress response coordination
  - Phase switching triggers
- **Realization**: Implemented via climate + light + nutrient logic (Layer 6 FSM)

**Hormone Balance by Mode**:
- **Expansion Mode**: High gibberellin (shoot stretch), High cytokinin (branching)
- **Allocation Mode**: High auxin (apical dominance), High ABA (stress tolerance)

---

#### **Layer 6: Time/State Machine** (Discrete Phases & Hysteresis)
- **Parameters**: Discrete phase states, phase duration windows, response delays
- **Responsibility**:
  - Discretizes continuous living system
  - Manages transition hysteresis (prevents oscillation)
  - Defines valid parameter ranges for other layers
- **Implementation**: 7-state FSM with minimum phase durations

---

### 2.2. Two Fundamental Modes

The system operates in two complementary modes that all layers support:

#### **A. EXPANSION MODE** (Vegetative / Growth)
```
Objective: Maximize structural growth
├─ Growth driver: Maximize light energy input
├─ Pressure: No resource limitation
├─ Signal: "Grow" (high auxin, gibberellin, cytokinin)
├─ Energy: Maximum (intense light, full spectrum)
├─ Water: Optimal (high transpiration, no stress)
├─ Nutrients: High nitrogen, unrestricted
└─ Result: Rapid leaf area expansion, stem elongation
```

**Phases**: INIT, BUILD, EXPANSION (theoretical, not used in current FSM)

#### **B. ALLOCATION MODE** (Generative / Production)
```
Objective: Redirect resources to target organs
├─ Resource driver: Signal shift to flowering/fruiting
├─ Pressure: Mild stress (drought, light shift)
├─ Signal: "Produce" (high ABA, gibberellin, low cytokinin)
├─ Energy: Targeted (spectrum shift R/FR for morphogenesis)
├─ Water: Controlled stress (mild VPD increase, reduced VWC)
├─ Nutrients: Reduced N, increased P/K
└─ Result: Flower initiation, fruit set, quality accumulation
```

**Phases**: TRANSITION, PRODUCTION, STABILIZATION, RIPENING

---

## 3. 4-STREAM CONTROL ARCHITECTURE

The system controls growth through 4 independent streams, each with specific setpoints and feedback loops:

### 3.1. Stream 1: ENERGY (Light Control)

**Purpose**: Regulate photosynthesis ceiling and morphogenesis

**Parameters**:
- **PPFD** (Photosynthetic Photon Flux Density): 0–1500 µmol/m²/s
- **Spectrum**: Red (R), Blue (B), Far-Red (FR), Cool White (CW), Warm White (WW)
- **Photoperiod**: Hours of active light per cycle (12–24h)

**Control Logic**:
```python
def energy_controller(current_phase, elapsed_time, environment):
    # Get target PPFD for current phase
    ppfd_target = phase_config[current_phase]["ppfd_target"]
    
    # Calculate photoperiod
    if current_phase in ["TRANSITION"]:
        photoperiod = 12  # 12h fixed for flowering trigger
    elif current_phase in ["PRODUCTION", "BULKING"]:
        photoperiod = 12  # Maintain flowering
    else:
        photoperiod = 18  # Growth phases (18h+)
    
    # Calculate spectrum ratio (R:FR)
    if current_phase in ["PRODUCTION", "BULKING"]:
        r_fr_ratio = 1.5  # Higher R/FR for flowering
    else:
        r_fr_ratio = 1.0  # Balanced for growth
    
    # Apply intensity with 1-hour ramp
    apply_light(ppfd_target, r_fr_ratio, photoperiod)
```

**Setpoints by Phase**:

| Phase | PPFD µmol/m²/s | Photoperiod | R:FR Ratio | Spectrum Focus |
|-------|---|---|---|---|
| INIT | 100–200 | 16–18h | 1.0 | Blue (gentle) |
| BUILD | 400–800 | 18–24h | 1.0 | Balanced |
| TRANSITION | 300–600 | 12h⚠️ | 1.2 | R boost (red shift) |
| PRODUCTION | 600–900 | 12h | 1.5 | Far-Red reduced |
| RIPENING | 200–400 | 12h | 1.8 | Far-Red minimal |

---

### 3.2. Stream 2: WATER (Hydration & Climate)

**Purpose**: Manage vapor pressure deficit, transpiration rate, and stress signaling

**Parameters**:
- **VWC** (Volumetric Water Content): 30–80%
- **VPD** (Vapor Pressure Deficit): 0.5–2.0 kPa
- **EC** (Electrical Conductivity): 0.5–3.5 mS/cm
- **pH**: 5.5–7.5
- **Water Temperature**: 16–24°C

**Control Logic**:
```python
def water_controller(current_phase, sensors):
    # Get target VPD from phase config
    vpd_min, vpd_max = phase_config[current_phase]["vpd_target"]
    current_vpd = calculate_vpd(sensors.temp, sensors.humidity)
    
    # TRANSITION phase: tighter control ⚠️
    if current_phase == "TRANSITION":
        vpd_tolerance = 0.1  # ±0.1 kPa (tight!)
        if current_vpd > vpd_max + vpd_tolerance:
            dehumidify(intensity=HIGH)  # Emergency cooling
        elif current_vpd < vpd_min - vpd_tolerance:
            humidify(intensity=HIGH)  # Emergency humidify
    else:
        vpd_tolerance = 0.2  # ±0.2 kPa (normal)
        if current_vpd > vpd_max:
            dehumidify(intensity=MEDIUM)
        elif current_vpd < vpd_min:
            humidify(intensity=MEDIUM)
    
    # Maintain water availability (VWC)
    if sensors.vwc < vwc_min:
        irrigate(duration=calculate_duration(vwc_target))
```

**Setpoints by Phase**:

| Phase | VPD kPa | VWC % | EC mS/cm | Water Temp | Strategy |
|-------|---------|-------|---------|-----------|----------|
| INIT | 0.6–0.9 | 60–70% | 0.5–1.0 | 18–22°C | Stable, cool |
| BUILD | 1.0–1.4 | 50–70% | 1.2–2.0 | 19–23°C | High transpire |
| TRANSITION | 0.8–1.1 | 60–75% | 1.2–1.8 | 18–21°C | TIGHT CONTROL ⚠️ |
| PRODUCTION | 1.0–1.3 | 50–70% | 1.2–2.0 | 19–23°C | Controlled stress |
| RIPENING | 0.8–1.2 | 40–60% | 0.8–1.4 | 16–20°C | Dry, cool |

---

### 3.3. Stream 3: NUTRIENTS (NPK Distribution)

**Purpose**: Allocate resources between growth and production

**Parameters**:
- **N:P:K ratio**: Dynamic based on phase
- **Secondary elements**: Ca, Mg, S
- **Micronutrients**: Fe, Mn, Zn, Cu, B, Mo

**Control Logic**:
```python
def nutrient_controller(current_phase, target_ec):
    # Get target NPK ratio from phase
    n_ratio, p_ratio, k_ratio = phase_config[current_phase]["npk"]
    
    # Calculate absolute nutrient concentrations from EC
    # EC is a proxy for total dissolved solids (TDS)
    # Rough conversion: EC (mS/cm) * 500 = TDS (ppm)
    
    total_nutrient_ppm = target_ec * 500
    
    n_ppm = total_nutrient_ppm * (n_ratio / (n_ratio + p_ratio + k_ratio))
    p_ppm = total_nutrient_ppm * (p_ratio / (n_ratio + p_ratio + k_ratio))
    k_ppm = total_nutrient_ppm * (k_ratio / (n_ratio + p_ratio + k_ratio))
    
    # Apply nutrient solution based on ratios
    apply_nutrient_solution(n_ppm, p_ppm, k_ppm)
```

**Nutrient Ratios by Phase**:

| Phase | N:P:K | N ppm | P ppm | K ppm | EC Target | Strategy |
|-------|-------|-------|-------|-------|-----------|----------|
| INIT | 3-1-2 | 45 | 15 | 30 | 0.5–1.0 | Gentle |
| BUILD | 20-10-10 | 200 | 100 | 100 | 1.2–2.0 | Growth |
| TRANSITION | 10-30-20 | 100 | 300 | 200 | 1.2–1.8 | Shift N→P/K |
| PRODUCTION | 12-12-36 | 120 | 120 | 360 | 1.2–2.0 | K boost |
| RIPENING | 3-5-30 | 30 | 50 | 300 | 0.8–1.4 | Fade/K only |

---

### 3.4. Stream 4: SIGNALS (Hormonal Balance)

**Purpose**: Coordinate phase transitions via hormonal logic

**Parameters**:
- **Auxin**: Apical dominance, root formation (HIGH in expansion, LOW in allocation)
- **Cytokinin**: Branching, leaf expansion (HIGH in expansion, LOW in allocation)
- **Gibberellin**: Cell elongation, flowering (HIGH in both modes, but target organs differ)
- **Abscisic Acid (ABA)**: Stress response, ripening (LOW in expansion, HIGH in allocation)

**Realization**: Implemented via indirect control of other layers (layers 1–5)

```python
def signal_controller(current_phase):
    """
    Hormonal balance is controlled by the combination of:
    1. Light spectrum (R/FR, blue ratio)
    2. Temperature (day/night difference)
    3. Water stress (VPD, VWC)
    4. Nutrient ratios (N:P:K, especially K)
    5. Time signals (photoperiod)
    """
    
    expansion_mode = current_phase in ["INIT", "BUILD"]
    allocation_mode = current_phase in ["TRANSITION", "PRODUCTION", "STABILIZATION", "RIPENING"]
    
    if expansion_mode:
        # High auxin + cytokinin: maximize leaf/stem growth
        # Signal via: High light intensity, high N, high transpiration
        apply_mode("EXPANSION")
    
    elif allocation_mode:
        # High ABA, moderate gibberellin: redirect to reproduction
        # Signal via: Low R/FR, mild water stress, high P/K
        apply_mode("ALLOCATION")
```

---

## 4. PHASE MACHINE & STATE TRANSITIONS

### 4.1. Seven-State Finite State Machine (FSM)

The system progresses through 7 discrete physiological phases:

```
INIT (0–5d)
  ↓ [root vigor strong & age > 3d]
BUILD (5–15d)  
  ├─ Early Build (5–8d): rapid structural growth
  └─ Late Build (8–15d): slow growth, readying
  ↓ [plant reaches threshold LAI + age > 12d]
TRANSITION ⚠️ (15–18d)
  ├─ Critical Window: precise climate control required
  ├─ Photoperiod drop: 18h → 12h
  ├─ Temperature drop: 24–28°C → 22–26°C
  └─ EC reduction: 1.4–2.0 → 1.2–1.8
  ↓ [visible flower initiation & stable for 2–3d]
PRODUCTION (18–50d)
  ├─ Early Production (18–25d): flower development
  ├─ Mid Production (25–35d): fruit set
  └─ Late Production (35–50d): bulking
  ↓ [fruit diameter plateaus & age > 45d]
STABILIZATION (50–65d)
  ├─ Quality focus: cool, slightly stressed
  ├─ Continue nutrient supply (K dominant)
  └─ Reduce light intensity 10–20%
  ↓ [quality index target met OR age > 60d]
RIPENING (65–70d)
  ├─ Final finish: 5–7 days
  ├─ Progressively cool: 22°C → 18°C
  └─ Fade nutrients: EC drop to 0.8–1.0
  ↓ [harvest criteria met]
[END OF CYCLE]
```

### 4.2. Transition Triggers

Each transition requires:
1. **Minimum phase duration** (prevent oscillation)
2. **Biological trigger** (plant signal)
3. **Confirmation window** (2–3 days confirmation)
4. **Rollback logic** (return to previous phase if signal fails)

**Transition Details**:

#### INIT → BUILD
```
Minimum Duration: 3 days
Trigger Criteria:
  ├─ Age > 3 days AND
  ├─ Root vigor strong (soil moisture stable) AND
  └─ Seedling established (no wilting for 12h)
Confirmation: 2 consecutive days with stable vigor
Rollback: If wilting → return to INIT (extend watering)
```

#### BUILD → TRANSITION
```
Minimum Duration: 12 days
Trigger Criteria:
  ├─ Age > 12 days AND
  ├─ Plant height > LAI_threshold AND
  ├─ Operator command OR system signal (calendar-based)
  └─ No obvious disease/stress
Confirmation: 2 consecutive days with criteria met
Rollback: If disease detected → stay in BUILD (treat first)
```

#### TRANSITION → PRODUCTION
```
Minimum Duration: 3 days
Trigger Criteria:
  ├─ Visible flower clusters (5+ nodes) AND
  ├─ EC reduction successful (no salt shock) AND
  ├─ Stable for 2–3 days AND
  └─ VPD control maintained (no wilting)
Confirmation: 3 consecutive days with flowers visible
Rollback: If wilting detected → return to TRANSITION (slow warming)
Hysteresis: Stay minimum 3 days before checking rollback
```

#### PRODUCTION → STABILIZATION
```
Minimum Duration: 45 days
Trigger Criteria:
  ├─ Fruit diameter stable (< 2% change per day) AND
  ├─ Age > 45 days AND
  ├─ Quality metrics improving (sugar accumulation)
  └─ System health good (no major stress)
Confirmation: 5 consecutive days with stable diameter
Rollback: If diameter resumes growth → stay in PRODUCTION
```

#### STABILIZATION → RIPENING
```
Minimum Duration: 60 days from cycle start
Trigger Criteria:
  ├─ Quality target met (lab analysis if available) OR
  ├─ Age > 60 days from cycle start OR
  ├─ Operator command
  └─ (any of above)
Confirmation: Immediate upon command
Rollback: Can return to STABILIZATION if operator chooses
```

### 4.3. Hysteresis & Stability

The system prevents oscillation through:

1. **Minimum phase durations** (don't transition too early)
2. **Confirmation windows** (require stable 2–3 days)
3. **Threshold hysteresis** (0.5°C, 0.1 kPa deadbands)
4. **Rollback delays** (require 2–3 days of failure before rolling back)

---

## 5. INTEGRATION GUIDE

### 5.1. File Structure

```
smart-home/
│
├── models/
│   ├── crop_steering.py           (FSM + CropSteeringEngine)
│   └── control_algorithm.py        (4-stream PID controllers)
│
├── api/
│   └── crop_steering_routes.py     (REST API endpoints)
│
├── firmware/
│   └── CropSteeringController.ino  (Arduino support)
│
├── static/
│   └── js/crop_steering_panel.js   (Web UI)
│
└── Documentation/
    ├── CROP_STEERING_SYSTEM.md     (THIS FILE - consolidated)
    ├── OPERATOR_PROTOCOL.md        (Decision procedures)
    ├── OPERATOR_WORKBOOK.md        (Checklists)
    └── DIAGRAMS_ARCHITECTURE.md    (Visual system maps)
```

### 5.2. Integration Steps

#### Step 1: Import Models
```python
# In app.py, around line 50
from models.crop_steering import crop_steering_engine, CropState, PlantPhase
from models.control_algorithm import control_system, FullSystemCommand
from api.crop_steering_routes import register_crop_steering_routes, register_crop_steering_events
```

#### Step 2: Register API Routes
```python
# In app.py, around line 300 (after existing routes)
register_crop_steering_routes(app, crop_steering_engine, control_system, socketio)
register_crop_steering_events(socketio, crop_steering_engine)
```

#### Step 3: Initialize in Main Loop
```python
# In app.py cycle_engine() daemon thread
def cycle_engine():
    global current_cycle_state
    
    while True:
        time.sleep(2)  # 0.5 Hz loop (2 second cycle)
        
        # Read current sensors
        sensors = read_sensors()
        
        # Update crop steering
        crop_steering_engine.update(sensors)
        
        # Get control commands
        commands = control_system.compute_commands(
            current_phase=crop_steering_engine.current_phase,
            sensors=sensors
        )
        
        # Apply to hardware
        apply_commands(commands)
        
        # Broadcast to UI
        socketio.emit('crop_state_update', {
            'phase': crop_steering_engine.current_phase.name,
            'commands': commands.to_dict(),
            'sensor_data': sensors.to_dict()
        })
```

### 5.3. Database Schema

```sql
-- Cycles table
CREATE TABLE cycles (
    id SERIAL PRIMARY KEY,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    crop_type VARCHAR(100),
    target_yield FLOAT,
    phase_transitions JSON  -- Array of {phase, timestamp, sensors}
);

-- Phase logs
CREATE TABLE phase_logs (
    id SERIAL PRIMARY KEY,
    cycle_id INT REFERENCES cycles(id),
    phase_name VARCHAR(50),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    duration_days FLOAT,
    avg_temperature FLOAT,
    avg_vpd FLOAT,
    avg_ppfd FLOAT,
    yield_contribution FLOAT
);

-- Sensor readings
CREATE TABLE sensor_readings (
    id SERIAL PRIMARY KEY,
    cycle_id INT REFERENCES cycles(id),
    timestamp TIMESTAMP,
    temperature FLOAT,
    humidity FLOAT,
    vpd FLOAT,
    vwc FLOAT,
    ec FLOAT,
    ph FLOAT,
    ppfd FLOAT,
    water_temp FLOAT
);
```

---

## 6. API REFERENCE

### 6.1. Start New Cycle

```
POST /api/v1/crop_steering/start
Content-Type: application/json

{
  "crop_type": "tomato",
  "target_yield": 25.0,
  "target_yield_unit": "kg",
  "initial_phase": "INIT",
  "notes": "Spring production"
}

Response:
{
  "cycle_id": 42,
  "status": "started",
  "current_phase": "INIT",
  "start_time": "2026-04-28T10:00:00Z"
}
```

### 6.2. Get Cycle Status

```
GET /api/v1/crop_steering/status?cycle_id=42

Response:
{
  "cycle_id": 42,
  "current_phase": "BUILD",
  "elapsed_days": 8.5,
  "phase_duration_days": 15,
  "sensors": {
    "temperature": 25.2,
    "humidity": 65,
    "vpd": 1.05,
    "vwc": 62,
    "ec": 1.6,
    "ppfd": 650
  },
  "control_commands": {
    "light": {"ppfd": 650, "photoperiod": 18, "spectrum": {"r": 1.0, "fr": 1.0}},
    "climate": {"target_temp": 25, "target_vpd": 1.1},
    "irrigation": {"on": true, "rate": 0.5},
    "nutrients": {"npk": "20-10-10", "ec": 1.6}
  },
  "next_transition_in": 6.5,
  "next_phase": "TRANSITION"
}
```

### 6.3. Override Phase

```
POST /api/v1/crop_steering/override
Content-Type: application/json

{
  "cycle_id": 42,
  "new_phase": "PRODUCTION",
  "reason": "Manual advance due to visible flowering"
}

Response:
{
  "status": "success",
  "cycle_id": 42,
  "previous_phase": "TRANSITION",
  "new_phase": "PRODUCTION",
  "timestamp": "2026-04-28T14:30:00Z"
}
```

### 6.4. Manual Control Command

```
POST /api/v1/crop_steering/manual_command
Content-Type: application/json

{
  "cycle_id": 42,
  "command_type": "climate",
  "target_temperature": 23,
  "target_vpd": 1.0,
  "override_until": "2026-04-28T15:00:00Z"
}

Response:
{
  "status": "accepted",
  "override_end": "2026-04-28T15:00:00Z",
  "revert_to_phase": "BUILD"
}
```

---

## 7. OPERATOR PROTOCOLS

### 7.1. Emergency Procedures

#### **ALERT: VPD Out of Range During TRANSITION**

```
⚠️ CRITICAL ZONE - VPD > 1.2 kPa during TRANSITION phase

IMMEDIATE ACTION (< 5 minutes):
  1. Check humidity reading (may be sensor error)
  2. Enable all exhaust fans (maximum)
  3. Close irrigation (reduce transpiration)
  4. Enable evaporative cooler if available
  5. Verify water temp < 20°C (cold roots ↓ transpiration)

IF VPD remains > 1.2 kPa after 5 minutes:
  6. Reduce light intensity 20% (stress signal will confuse system)
  7. Increase air circulation (ceiling fans)
  8. Open any available vents/doors for emergency cooling
  9. Notify operator - may need to extend TRANSITION phase

RECOVERY:
  - Once VPD returns to 0.8–1.1 kPa range, maintain for 3 days
  - Do NOT attempt to force transition to PRODUCTION
  - System may rollback to BUILD if shock detected
```

#### **ALERT: Wilting During TRANSITION**

```
⚠️ CRITICAL - Plant wilting detected during TRANSITION

IMMEDIATE ACTION (< 2 minutes):
  1. Check soil moisture (VWC sensor)
  2. If VWC < 40%: IRRIGATE immediately (full cycle)
  3. If VWC > 60%: Problem is environmental/vascular
      ├─ Check EC (may be salt shock)
      ├─ Check temperature (too cold < 18°C?)
      └─ Check root zone (oxygen starvation?)
  4. Stop any ongoing nutrient adjustments
  5. Pause crop steering (manual mode)

RECOVERY PATH:
  - If irrigation resolved wilting: wait 12h, resume auto mode
  - If not irrigation: investigate root zone environment
  - If no obvious cause: return to BUILD phase (slow transition)
```

### 7.2. Operator Decision Trees

See separate `OPERATOR_PROTOCOL.md` for detailed decision trees covering:
- When to manually override automaton
- How to extend phases for slow plants
- How to accelerate phases for fast plants
- Disease/pest response procedures
- Environmental emergency procedures

---

## 8. REFERENCE DATA

### Temperature Ranges (from growth_stages.json)

All temperatures in °C, measured at plant canopy level:

| Parameter | Min | Max | Target | Notes |
|-----------|-----|-----|--------|-------|
| Air (day) | 20 | 28 | 24–26 | Growth dependent |
| Air (night) | 16 | 24 | 18–22 | 4–6°C cooler than day |
| Water | 16 | 24 | 19–22 | Below air temp to promote roots |
| Root Zone | 16 | 24 | 18–21 | Same as water; cooler = better roots |
| VPD | 0.6 | 1.4 | Varies | See phase table |

### Phase Duration (Target Days)

| Phase | Min Days | Typical | Max Days | Notes |
|-------|----------|---------|----------|-------|
| INIT | 3 | 5 | 7 | Extend if germination slow |
| BUILD | 10 | 15 | 20 | Depends on plant size target |
| TRANSITION | 2 | 3 | 5 | CRITICAL - ⚠️ precision required |
| PRODUCTION | 30 | 35 | 45 | Depends on yield target |
| STABILIZATION | 10 | 15 | 20 | Quality development |
| RIPENING | 3 | 5 | 7 | Can extend for extra ripening |

---

## CHANGELOG

**Version 2.0** (Apr 28, 2026)
- Consolidated BIOCONTROLLER_SPEC.md + CROP_STEERING.md + CROP_STEERING_INTEGRATION_README.md
- Added complete 6-layer control theory
- Added 4-stream architecture with detailed control logic
- Added state machine transitions with hysteresis
- Marked TRANSITION phase as critical zone ⚠️
- Added emergency procedures

**Version 1.5** (Apr 20, 2026)
- Added integration guide
- Added API reference
- Added database schema

**Version 1.0** (Apr 1, 2026)
- Initial BIOCONTROLLER_SPEC.md creation

---

**Status**: Production Ready  
**Last Updated**: April 28, 2026  
**Maintainer**: CropSteeringEngine Team
