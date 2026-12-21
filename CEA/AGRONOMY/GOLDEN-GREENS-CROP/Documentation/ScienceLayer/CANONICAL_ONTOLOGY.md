# Golden Greens Crop® — Canonical Ontology

**Version:** 1.0 | **Date:** May 15, 2026  
**Purpose:** Unified vocabulary for cultivation intelligence

---

## 🎯 Core Concepts

### Phase (Temporal State)
- **INIT:** Germination to first true leaves
- **VEGETATIVE:** Active growth, leaf development
- **TRANSITION:** Pre-flowering preparation
- **GENERATIVE:** Reproductive development
- **BULKING:** Fruit/flower maturation
- **RIPENING:** Final maturation
- **STABILIZATION:** Harvest preparation

### Stress (Biological Load)
- **Scale:** 0-100% (0 = optimal, 100 = critical)
- **Types:** Water, nutrient, light, temperature, pathogen
- **Thresholds:** Yellow (>50%), Red (>70%)

### Event (System Occurrence)
- **Sensor Reading:** Raw telemetry data
- **Actuation:** Control system response
- **Alert:** Threshold breach notification
- **Transition:** Phase advancement
- **Intervention:** Manual operator action

### Treatment (Corrective Action)
- **Irrigation:** Water/nutrient delivery
- **Lighting:** PPFD/spectrum adjustment
- **Climate:** Temperature/humidity control
- **Sanitation:** Pathogen prevention
- **Nutrition:** Fertilizer adjustment

### Irrigation (Water Management)
- **Frequency:** Events per day
- **Volume:** Liters per square meter
- **EC Target:** 1.8-2.5 mS/cm
- **pH Target:** 5.8-7.2
- **Dryback:** 50-70% substrate moisture

### Response (System Reaction)
- **Condition:** Stress > threshold
- **Action:** Parameter adjustment
- **Duration:** Time window for effect
- **Rollback:** Reversion logic

---

## 📊 Standardized Metrics

### Environmental
- **VPD:** Vapor pressure deficit (kPa)
- **PPFD:** Photosynthetic photon flux density (μmol/m²/s)
- **DLI:** Daily light integral (mol/m²/day)
- **Temperature:** Air and root zone (°C)
- **Humidity:** Relative humidity (%)
- **CO2:** Concentration (ppm)

### Biological
- **ABA:** Abscisic acid levels (ng/g)
- **ISR:** Induced systemic resistance activation (0-1)
- **ROS:** Reactive oxygen species balance (ratio)
- **Transpiration:** Water loss rate (g/m²/h)
- **Photosynthesis:** CO2 assimilation rate (μmol/m²/s)

### Operational
- **Yield Potential:** 0-100% score
- **Stability Index:** Variance in optimal ranges
- **Efficiency:** Resource utilization (%)
- **Recovery Speed:** Hours to optimal after stress

---

## 🔧 Control Parameters

### Setpoints
```yaml
phase: generative
environmental:
  vpd_day: 1.4
  vpd_night: 1.2
  temperature_air: 24
  temperature_root: 22
  humidity: 65
  co2: 850

lighting:
  ppfd: 420
  spectrum_red_blue: 2.5
  photoperiod: 16

irrigation:
  ec_target: 2.3
  ph_target: 6.2
  dryback_target: 60
  frequency: 4

biological:
  aba_target: 50
  isr_activation: 0.8
  ros_balance: 1.1
```

### Limits
```yaml
alerts:
  vpd_high: 1.8
  vpd_low: 0.8
  ec_high: 2.8
  ec_low: 1.6
  temperature_high: 28
  temperature_low: 16
  stress_critical: 80
```

---

## 🎮 Decision Framework

### Rule Types
1. **Threshold Rules:** If metric > threshold → action
2. **Trend Rules:** If metric trending → prediction
3. **Correlation Rules:** If A and B → C adjustment
4. **Phase Rules:** Different logic per growth stage
5. **Emergency Rules:** Immediate response protocols

### Priority Levels
1. **Critical:** System safety (power, sensors)
2. **High:** Biological stress (>70%)
3. **Medium:** Optimization opportunities
4. **Low:** Efficiency improvements
5. **Info:** Monitoring notifications

---

## 📈 Performance Indicators

### Yield Metrics
- **Potential Score:** f(I, B, N, L, C)
- **Stability:** Standard deviation from optimal
- **Recovery:** Time to return to optimal
- **Efficiency:** Output per input unit

### Operational Metrics
- **Uptime:** System availability (%)
- **Accuracy:** Control precision (%)
- **Interventions:** Manual actions per week
- **Alerts:** False positive rate (%)

### Biological Metrics
- **Stress Events:** Count per phase
- **Pathogen Pressure:** Incidence rate
- **Hormonal Balance:** Deviation from targets
- **ISR Activation:** Immune response strength

---

## 🔄 Process Flows

### Standard Cycle
1. **Initialization:** Baseline establishment
2. **Monitoring:** Continuous telemetry
3. **Analysis:** Stress and trend detection
4. **Decision:** Rule evaluation and recommendation
5. **Action:** Parameter adjustment
6. **Verification:** Outcome measurement
7. **Learning:** Model refinement

### Emergency Flow
1. **Detection:** Critical threshold breach
2. **Alert:** Immediate notification
3. **Isolation:** Affected system containment
4. **Response:** Automated correction
5. **Recovery:** Gradual return to optimal
6. **Analysis:** Root cause determination
7. **Prevention:** Rule adjustment

---

## 🏷️ Naming Conventions

### Components
- **CultivationSystem:** Stereell, AsterX
- **IntelligenceLayer:** Telemetry, Automation, AI
- **Infrastructure:** Vydra, SBHolder, GVagon
- **Biology:** ActivilleBIO, Hormotix, Alchemic

### Files
- **Models:** `*_model.py`
- **Controllers:** `*_controller.py`
- **Services:** `*_service.py`
- **Configs:** `*_config.yaml`
- **Schemas:** `*_schema.json`

### APIs
- **Endpoints:** `/api/v1/{resource}/{action}`
- **Methods:** GET (read), POST (create), PUT (update), DELETE (remove)
- **Responses:** JSON with status, data, errors

---

This ontology provides the foundation for:
- Consistent communication across teams
- Standardized configuration files
- Unified API interfaces
- Scalable system architecture
- AI training data preparation