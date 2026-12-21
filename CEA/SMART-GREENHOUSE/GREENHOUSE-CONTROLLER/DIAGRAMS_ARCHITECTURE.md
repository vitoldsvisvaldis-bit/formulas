# CROP STEERING SYSTEM ARCHITECTURE
## Visual System Diagrams (Mermaid)

---

## Diagram 1: System-Level Control Flow

```mermaid
graph LR
    subgraph "Sensors"
        T["Temperature\n(day/night)"]
        RH["Humidity\nRH%"]
        L["Light\nPPFD"]
        W["Water\nVWC%"]
        EC["EC\nmS/cm"]
        PH["pH"]
    end
    
    subgraph "CropSteeringEngine"
        FSM["7-Phase FSM\n(State Machine)"]
        SPT["Setpoint\nGenerator"]
        MET["Metrics\nEvaluator"]
    end
    
    subgraph "ControlAlgorithm"
        ENG["EnergyController\nPID loops"]
        WAT["WaterController\nPID loops"]
        NUT["NutrientController\nPID loops"]
        SIG["SignalController\nHormone balance"]
    end
    
    subgraph "Actuators"
        LGT["Lights\n(PPFD/Spectrum)"]
        CLM["Climate\n(Temp/RH/VPD)"]
        IRR["Irrigation\n(Pump/Valve)"]
        DOS["Dosing\n(Nutrients)"]
    end
    
    T --> FSM
    RH --> FSM
    L --> FSM
    W --> FSM
    EC --> FSM
    PH --> FSM
    
    FSM --> SPT
    SPT --> ENG
    SPT --> WAT
    SPT --> NUT
    SPT --> SIG
    
    L --> ENG
    RH --> WAT
    W --> WAT
    EC --> WAT
    PH --> WAT
    EC --> NUT
    
    ENG --> LGT
    WAT --> CLM
    WAT --> IRR
    NUT --> DOS
    
    MET -.->|Alerts| FSM
```

---

## Diagram 2: Phase Transition State Machine

```mermaid
stateDiagram-v2
    [*] --> INIT: Start Cycle
    
    INIT --> VEGETATIVE: Day ≥ 3 & Root Vigor OK
    note right of INIT
        Duration: 0-5 days
        Focus: Root establishment
        N ratio: 30%
        PPFD: 300 µmol
    end note
    
    VEGETATIVE --> TRANSITION: Day ≥ 5 & Leaf Area OK
    note right of VEGETATIVE
        Duration: 5-15 days
        Focus: Leaf/root growth
        N ratio: 50%
        PPFD: 800 µmol
    end note
    
    TRANSITION --> GENERATIVE: Day ≥ 15 & Floral Signal
    note right of TRANSITION
        ⚠️ CRITICAL ZONE
        Duration: 15-18 days
        VPD ±0.2 kPa (strict)
        N ramp: 50% → 35%
    end note
    
    GENERATIVE --> BULKING: Day ≥ 18 & Fruit Set OK
    note right of GENERATIVE
        Duration: 18-25 days
        Focus: Flower initiation
        N ratio: 20%
        P↑ K↑
    end note
    
    BULKING --> RIPENING: Day ≥ 25 or Size Plateau
    note right of BULKING
        ★ MAIN PRODUCTION
        Duration: 25-50 days
        K ratio: 55% (osmotic)
        Water uptake: 20-40 L/day
    end note
    
    RIPENING --> STABILIZATION: Brix + Color OK
    note right of RIPENING
        Duration: 50-60 days
        Color + Flavor development
        N: 5%, K: 70%
        Day-night: 5-8°C diff
    end note
    
    STABILIZATION --> [*]: Harvest
    note right of STABILIZATION
        Harvest ready
        Hold current conditions
        No growth expected
    end note
    
    VEGETATIVE -.->|Hold| VEGETATIVE
    TRANSITION -.->|Extend| TRANSITION
    BULKING -.->|Extend| BULKING
    RIPENING -.->|Extend| RIPENING
```

---

## Diagram 3: 4-Stream Control Architecture

```mermaid
graph TB
    subgraph "ENERGY STREAM"
        E1["Light Setpoint\n(PPFD, Spectrum)"]
        E2["EnergyController"]
        E3["Lights\n(Spectrum Mix)"]
        E1 --> E2 --> E3
    end
    
    subgraph "WATER STREAM"
        W1["Water Setpoint\n(VWC, VPD, EC, pH)"]
        W2["WaterController"]
        W3["Climate\n(Humidity/Temp)\n+ Irrigation"]
        W1 --> W2 --> W3
    end
    
    subgraph "NUTRIENT STREAM"
        N1["Nutrient Setpoint\n(N:P:K, Ca, Mg)"]
        N2["NutrientController"]
        N3["Dosing System\n(Pump Mix)"]
        N1 --> N2 --> N3
    end
    
    subgraph "SIGNAL STREAM"
        S1["Hormonal Setpoint\n(Aux, CK, GA, ABA)"]
        S2["SignalController"]
        S3["Stress Triggers\n(VPD, Water, Light)"]
        S1 --> S2 --> S3
    end
    
    E2 -->|Feedback| W2
    W2 -->|Feedback| N2
    N2 -->|Feedback| S2
```

---

## Diagram 4: PID Controller Architecture (per stream)

```mermaid
graph LR
    SP["Setpoint"]
    MV["Measured Value"]
    
    SP --> E["Error\nCalculation"]
    MV --> E
    
    E --> P["Proportional\nKp × error"]
    E --> I["Integral\nKi × ∫error"]
    E --> D["Derivative\nKd × d(error)/dt"]
    
    P --> SUM["Σ"]
    I --> SUM
    D --> SUM
    
    SUM --> CLAMP["Clamp\n[min, max]"]
    CLAMP --> RAMP["Ramp Rate\nLimit"]
    
    RAMP --> OUT["Output\nCommand"]
```

---

## Diagram 5: Metric Monitoring & Alert System

```mermaid
graph TB
    subgraph "Sensor Data Stream"
        SD["Sensor Data\n(VPD, EC, pH, etc)"]
    end
    
    subgraph "Phase-Specific Limits"
        PHL["PhaseConfig.metric_limits\n(Phase → Limits Dict)"]
    end
    
    subgraph "Alert Evaluation"
        EVL["Evaluate Alert Level:\nOK / WARNING / CRITICAL"]
        CHECK{{"Current Value\n vs\nLow/High Thresholds"}}
    end
    
    subgraph "Alert Output"
        WARN["Alert List"]
        BROADCAST["Broadcast to UI\n+ Telegram"]
    end
    
    SD --> EVL
    PHL --> EVL
    EVL --> CHECK
    CHECK -->|OK| WARN
    CHECK -->|WARNING| WARN
    CHECK -->|CRITICAL| WARN
    WARN --> BROADCAST
```

---

## Diagram 6: Operator Override Points

```mermaid
graph LR
    subgraph "Operator Decisions"
        D1["Hold Vegetative\n(delay flowering)"]
        D2["Force Flowering\n(trigger generative)"]
        D3["Quality Boost\n(↑K, ↓N)"]
        D4["Yield Boost\n(↑Light, ↑Water)"]
        D5["Harvest Now\n(trigger ripening)"]
    end
    
    subgraph "System Response"
        R1["Extend TRANSITION"]
        R2["Advance to GENERATIVE"]
        R3["Adjust Nutrient Ratios"]
        R4["Adjust Light Schedule"]
        R5["Move to STABILIZATION"]
    end
    
    D1 --> R1
    D2 --> R2
    D3 --> R3
    D4 --> R4
    D5 --> R5
```

---

## Diagram 7: Phase Decision Tree (TRANSITION Zone)

```mermaid
graph TB
    A["TRANSITION Phase\n(Day 15-18)"]
    
    A --> B{"Day ≥ 15\n&\nFloral Signals\nPresent?"}
    
    B -->|YES| C["✓ Biologically Ready"]
    B -->|NO| D["⚠️ Delay"]
    
    C --> E{"VPD\nStable?\n(±0.2 kPa)"}
    D --> D1["Extend TRANSITION\nday +2"]
    D1 --> A
    
    E -->|NO| F["⚠️ Fix VPD First"]
    E -->|YES| G{"EC\nIn Range?\n(1.5-1.8)"}
    
    F --> F1["Stabilize humidity\nCheck equipment"]
    F1 --> E
    
    G -->|NO| H["⚠️ Adjust EC"]
    G -->|YES| I{"No Ca\nDeficiency?"}
    
    H --> H1["Dilute or\nAdd nutrients"]
    H1 --> G
    
    I -->|NO| J["⚠️ Emergency:\nRecover Ca"]
    I -->|YES| K["✓✓✓ READY\nAdvance to GENERATIVE"]
    
    J --> J1["Increase Ca,\nStabilize VPD"]
    J1 --> I
    
    K --> L["→ GENERATIVE Phase"]
```

---

## Diagram 8: Nutrient Ratio Evolution Across Phases

```mermaid
graph LR
    I["INIT\n30N/40P/20K"]
    V["VEG\n50N/20P/25K"]
    T["TRANS\n35N/30P/30K"]
    G["GEN\n20N/35P/40K"]
    B["BULK\n15N/25P/55K"] 
    R["RIPEN\n5N/20P/70K"]
    S["STAB\n2N/15P/80K"]
    
    I --> V
    V --> T
    T --> G
    G --> B
    B --> R
    R --> S
    
    style B fill:#FFD700
    style I fill:#90EE90
```

---

## Diagram 9: Data Flow Integration (Smart-Home System)

```mermaid
graph TB
    subgraph "Arduino Firmware"
        ARD["IntegratedController.ino\n(Serial: 24 fields)"]
    end
    
    subgraph "Python Backend (app.py)"
        SER["serial_reader()\nThread"]
        CS["CropSteeringEngine"]
        CA["ControlSystem"]
        DB["Database\n(history logs)"]
    end
    
    subgraph "API Layer"
        API["/api/v1/crop_steering\n/api/v1/control_command"]
    end
    
    subgraph "Frontend"
        UI["Dashboard\n(React/Vue)"]
        LOG["Operator Log UI"]
    end
    
    ARD -->|CSV Data| SER
    SER -->|latest_sensor_data| CS
    CS -->|crop_state| CA
    CA -->|FullSystemCommand| SER
    
    CS -->|phase_history| DB
    CA -->|commands_log| DB
    
    CS --> API
    CA --> API
    API --> UI
    API --> LOG
    
    UI -->|manual_override| CS
```

---

## Summary Table: Phase Parameters at a Glance

| Phase | Days | PPFD | N% | K% | P% | VPD | EC | Goal |
|-------|------|------|----|----|----|----|----|----|
| INIT | 0-5 | 300 | 30 | 20 | 40 | 0.8 | 1.2 | Root establishment |
| VEG | 5-15 | 800 | 50 | 25 | 20 | 1.2 | 1.4 | Leaf & root growth |
| **TRANS** | 15-18 | 1000 | 35 | 30 | 30 | **0.9** | 1.6 | **⚠️ Critical zone** |
| GEN | 18-25 | 1100 | 20 | 40 | 35 | 1.1 | 1.8 | Flower initiation |
| **BULK** | 25-50 | 1200 | 15 | 55 | 25 | 1.3 | 2.0 | **★ Main production** |
| RIPEN | 50-60 | 1100 | 5 | 70 | 20 | 1.2 | 1.8 | Color & flavor |
| STAB | 60+ | 800 | 2 | 80 | 15 | 1.0 | 1.5 | Harvest ready |
