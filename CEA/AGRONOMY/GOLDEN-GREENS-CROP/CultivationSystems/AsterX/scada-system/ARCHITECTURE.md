graph TB
    subgraph "FRONTEND"
        A["🖥️ React UI<br/>Mandala Control"]
        B["📡 WebSocket Client<br/>Real-time Updates"]
    end

    subgraph "API LAYER"
        C["🌐 REST API<br/>NestJS Controllers"]
        D["🔌 WebSocket Gateway<br/>Socket.IO"]
    end

    subgraph "BUSINESS LOGIC"
        E["🔄 SCADA System<br/>Main Orchestrator"]
        
        subgraph "Core Engines"
            F["⏲️ Time Engine<br/>Cycles & Stages"]
            G["🎮 State Engine<br/>FSM"]
            H["🔀 Multi-Loop Controller<br/>Lelya/Moon/Sun"]
        end
        
        subgraph "Device Management"
            I["⚙️ Device Manager<br/>Command Queue"]
            J["📊 Sensor Processor<br/>Hysteresis & Filtering"]
            K["🎭 Simulator<br/>Virtual Devices"]
        end
        
        subgraph "System Services"
            L["⚠️ Alert System<br/>Threshold Monitoring"]
            M["🎬 Scenario Engine<br/>Automated Recipes"]
            N["📝 Audit Logger<br/>Event Tracking"]
        end
    end

    subgraph "DATA LAYER"
        O["🗄️ PostgreSQL<br/>Persistent Store"]
        P["📍 Redis<br/>Cache & Sessions"]
    end

    subgraph "HARDWARE/EXTERNAL"
        Q["📱 Devices<br/>Sensors & Actuators"]
        R["🔧 Hardware Protocols<br/>Modbus/MQTT/Serial"]
    end

    subgraph "DEPLOYMENT"
        S["🐳 Docker Compose<br/>Complete Stack"]
        T["🔒 Nginx<br/>Reverse Proxy"]
    end

    A --> B
    B --> D
    C --> E
    D --> E

    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    E --> N

    H -.-> F
    H -.-> G
    I --> J
    J --> K
    L -.-> E
    M --> I
    N -.-> E

    E --> O
    E --> P
    
    I --> R
    J -.-> R
    R --> Q

    S -.-> T
    T -.-> A
    T -.-> C
    T -.-> D

    style A fill:#8b5cf6,stroke:#fbbf24,color:#fff
    style E fill:#fbbf24,stroke:#8b5cf6,color:#000
    style F fill:#a78bfa,stroke:#fbbf24
    style G fill:#a78bfa,stroke:#fbbf24
    style H fill:#a78bfa,stroke:#fbbf24
    style I fill:#10b981,stroke:#fbbf24
    style J fill:#10b981,stroke:#fbbf24
    style K fill:#10b981,stroke:#fbbf24
    style L fill:#f87171,stroke:#fbbf24
    style M fill:#f59e0b,stroke:#fbbf24
    style N fill:#3b82f6,stroke:#fbbf24
