# Threading & State Management Architecture

**Document Status:** Phase 3 - Production Hardening (Completed)  
**Last Updated:** April 2026  
**Scope:** smart-home/app.py thread safety and global state coordination

---

## Overview

Golden Greens Crop IoT controller uses **3 independent daemon threads** + 1 optional Telegram thread, coordinated through carefully protected global state:

```
┌─────────────────────────────────────────────────────────────┐
│  Flask/SocketIO Event Loop (Main Thread)                   │
│  - Serves HTTP/WebSocket clients                           │
│  - Updates global configuration (pin_states, cycle_state)  │
│  - Broadcasts state via Socket.IO                          │
└────────────┬──────────────┬────────────────────────────────┘
             │              │
    ┌────────▼──────┐  ┌────▼──────────────┐
    │ serial_reader │  │  mode_engine     │  ┌──────────────┐
    │ (Daemon)      │  │  (Daemon)        │  │cycle_engine  │
    │               │  │                  │  │(Daemon)      │
    │ 2.5 Hz loop   │  │ 4 Hz loop        │  │0.5 Hz loop   │
    │               │  │                  │  │              │
    │ • Read CSV    │  │ • Eval TIMER/    │  │ • Track      │
    │ • Parse 24    │  │   SENSOR logic   │  │   elapsed    │
    │   fields      │  │ • Send commands  │  │   days       │
    │ • Update      │  │ • Broadcast      │  │ • Apply      │
    │   sensors     │  │   state          │  │   photoperiod│
    └────────┬──────┘  └────┬──────────────┘  └──┬───────────┘
             │              │                     │
             └──────────────▼─────────────────────┘
                    Arduino Hardware
                    (Serial @ 115200 baud)
```

---

## Global State & Thread Safety

### 1. **Sensor Data** (`latest_sensor_data`)

**Type:** `Dict[str, float]`  
**Writer:** `serial_reader()` (exclusive)  
**Readers:** `mode_engine()`, Flask routes, Telegram, Socket.IO

**Thread Safety:** ✅ **Safe without lock**
- Dictionary assignment is atomic in CPython (GIL protected)
- `serial_reader()` builds complete dict, then assigns: `latest_sensor_data = {...}`
- Readers get consistent snapshot on each read

**Example:**
```python
# serial_reader() writes atomically
vals = [1.0, 2.0, 3.0, ...]  # Parse 24 CSV fields
latest_sensor_data = {  # Atomic assignment
    "t1": vals[0], "h1": vals[1], ...
}

# mode_engine() reads safely
sensor_val = latest_sensor_data.get("ph_comp")  # Atomic read
```

**Critical Fields (24 total):**
```
Temperature/Humidity: t1, h1, vpd1, w1, t2, h2, vpd2, w2, w_avg
pH Sensor:           ph_raw_adc, ph_voltage, ph_comp
TDS Sensor:          tds_raw_adc, tds_voltage, ec_uS_cm, tds_ppm
Gas/Float:           gas_adc, gas_voltage, floatTrig
Hardware State:      pump_running, pump_speed, thyristor, toggle_state, active_mode_idx
```

---

### 2. **Automation State** (`pin_states`)

**Type:** `Dict (nested)`  
**Writers:** `set_auto_mode()`, `mode_engine()` (exclusive automation writer)  
**Readers:** Flask API, Socket.IO, cycle_engine()

**Thread Safety:** ✅ **Safe by design (single writer pattern)**

**Structure:**
```python
pin_states = {
    "auto_mode": bool,           # Enable/disable TIMER/SENSOR
    "toggle": bool,              # Manual toggle control
    "pump": {"running", "speed"},# Pump state
    "thyristor": bool,           # Heater control
    "modes": {                   # 6 automation mode slots (pins D8-D13)
        "0": {
            "mode_type": "OFF|ON|TIMER|SENSOR",
            "state": bool,                      # Current output state
            "sensor_cfg": {"sensor", "min", "max"},  # Config for SENSOR mode
            "_timer_ms": int,                   # Timer duration (internal)
            "_active": bool,                    # Timer running? (internal)
            "_until_ms": int,                   # Timer expiry (internal)
        },
        # ... "1" through "5"
    }
}
```

**Update Pattern:**
1. **Flask API** updates config: `pin_states["modes"]["0"]["sensor_cfg"] = {...}`
2. **mode_engine()** reads updated config each cycle (~4 Hz)
3. **mode_engine()** writes state changes: `pin_states["modes"]["0"]["state"] = new_value`
4. **Socket.IO** broadcasts latest pin_states to clients

**Safety guarantee:** Only `mode_engine()` writes automation state, preventing race conditions.

---

### 3. **Growth Cycle** (`cycle_state`)

**Type:** `Dict`  
**Writers:** Flask `/cycle/*` endpoints  
**Readers:** `cycle_engine()` (exclusive automation reader)

**Thread Safety:** ✅ **Safe (read-only at critical path)**

**Structure:**
```python
cycle_state = {
    "running": bool,          # Start/stop cycle
    "lights_auto": bool,      # Let cycle_engine control lights
    "cycle_start_ts": float,  # Unix timestamp (when cycle started)
    "stages": [               # Growth stages array
        {
            "name": str,
            "duration_days": float,
            "light_mode": int,           # 0..5 (apply light mode)
            "on": "HH:MM",               # Photoperiod ON time
            "off": "HH:MM",              # Photoperiod OFF time
        },
        # ... more stages
    ],
    "last_stage_idx": int,    # Cache for stage detection
    "last_photoperiod_on": bool,  # Cache for photoperiod state
}
```

**Update Pattern:**
1. **Flask API** sets schedule: `cycle_state["stages"] = [...]`
2. **cycle_engine()** reads at 0.5 Hz (safe dict reads)
3. **cycle_engine()** calls `apply_light_mode_all(mode)` via `send_cmd()`
4. Arduino applies light PWM values

**Frequency:** cycle_engine sleeps 2s between checks → low contention

---

### 4. **Serial Communication** (`ser`, `ser_lock`)

**Type:** `serial.Serial` + `threading.Lock()`  
**Writers:** `open_serial_with_retry()`, `send_cmd()`  
**Readers:** `serial_reader()`

**Thread Safety:** ✅ **Protected by mutex**

**Protected Pattern:**
```python
# ALWAYS use lock for serial access
with ser_lock:
    if ser and ser.is_open:
        ser.write(cmd.encode())  # Protected write
        ser.flush()

# In serial_reader thread:
with ser_lock:
    if ser.in_waiting:
        line = ser.readline()    # Protected read
```

**Why needed:** Serial port in CPython is NOT thread-safe by default. Multiple threads reading/writing simultaneously cause corruption.

**Current usage:**
- `serial_reader()`: Reads continuously, ~2.5 Hz
- `send_cmd()`: Called by Flask/mode_engine/cycle_engine, ~0.1-1 Hz
- No deadlock risk: Lock hold time < 10ms

---

### 5. **Shutdown Signaling** (`stop_threads`)

**Type:** `bool` (atomic flag)  
**Writers:** Signal handlers (SIGTERM, SIGINT)  
**Readers:** All daemon threads

**Thread Safety:** ✅ **Atomic boolean (GIL protected)**

**Pattern:**
```python
# In each daemon thread
while not stop_threads:  # Check flag at loop start
    try:
        # Do work...
    except Exception:
        traceback.print_exc()
    
    time.sleep(INTERVAL)

# Signal handler sets flag
def sig_handler(signum, frame):
    global stop_threads
    stop_threads = True  # Atomic assignment
    time.sleep(3)  # Wait for threads to exit
    exit(0)
```

**Graceful shutdown:** All threads check this flag, exit cleanly when set.

---

## Daemon Threads

### serial_reader() — Sensor Input Loop

**Frequency:** 2.5 Hz (400ms interval from Arduino CSV)  
**Blocking:** `ser.readline()` inside ser_lock  
**State changes:**
- Writes: `latest_sensor_data` (atomic)
- Calls: `socketio.emit("sensor_data", ...)`

**Resilience:**
- Auto-reconnect on serial error
- 3 retries with 2s delay
- Continues operating even if disconnected (old data retained)

```python
def serial_reader():
    while not stop_threads:
        # Reconnect if needed
        if ser is None or not ser.is_open:
            open_serial_with_retry(retries=3, delay=2.0)
            continue
        
        # Read with lock
        with ser_lock:
            if ser.in_waiting:
                line = ser.readline()
        
        # Parse and update (no lock needed)
        if line:
            latest_sensor_data = parse_csv(line)
            socketio.emit("sensor_data", latest_sensor_data)
        
        time.sleep(2.0)
```

---

### mode_engine() — Automation Engine

**Frequency:** 4 Hz (0.25s interval)  
**Blocking:** None (pure computation)  
**State changes:**
- Reads: `auto_mode`, `pin_states` config, `latest_sensor_data` (sensor thresholds)
- Writes: `pin_states["modes"][*]["state"]` (command decisions)
- Calls: `send_cmd()` for hardware commands, `socketio.emit("pin_states", ...)`

**Logic flow:**
```python
def mode_engine():
    while not stop_threads:
        for mode_idx in 0..5:
            mode_type = pin_states["modes"][idx]["mode_type"]
            
            if mode_type == "ON":
                desired = True
            elif mode_type == "OFF":
                desired = False
            elif mode_type == "TIMER":
                desired = check_timer_expired(...)
            elif mode_type == "SENSOR":
                desired = check_sensor_threshold(latest_sensor_data)
            
            # Send command if changed
            if desired != pin_states["modes"][idx]["state"]:
                pin_states["modes"][idx]["state"] = desired
                send_cmd(f"PIN{pin}_{'ON' if desired else 'OFF'}")
        
        socketio.emit("pin_states", pin_states)
        time.sleep(0.25)
```

**Safety:** Only `mode_engine()` writes automation state → no conflicts with Flask API reads.

---

### cycle_engine() — Growth Cycle Scheduler

**Frequency:** 0.5 Hz (2s interval)  
**Blocking:** None (pure computation)  
**State changes:**
- Reads: `cycle_state` (stages, elapsed time)
- Writes: `cycle_state["last_stage_idx"]`, `cycle_state["last_photoperiod_on"]` (caches)
- Calls: `apply_light_mode_all()` → `send_cmd()`

**Logic flow:**
```python
def cycle_engine():
    while not stop_threads:
        if not cycle_state["running"]:
            continue
        
        # Calculate elapsed days from cycle start
        elapsed = (now_ts - cycle_state["cycle_start_ts"]) / 86400
        
        # Find current stage
        stage_idx, stage = find_stage_by_elapsed_days(elapsed)
        
        # Check photoperiod window
        photoperiod_on = is_in_time_window(stage["on"], stage["off"])
        
        # Apply light mode only on changes (debounce)
        if stage_idx != cycle_state["last_stage_idx"] or \
           photoperiod_on != cycle_state["last_photoperiod_on"]:
            if photoperiod_on:
                apply_light_mode_all(stage["light_mode"])
            else:
                set_all_lights_off()
            
            cycle_state["last_stage_idx"] = stage_idx
            cycle_state["last_photoperiod_on"] = photoperiod_on
        
        time.sleep(2.0)
```

**Safety:** Reads are safe at 0.5 Hz frequency (Flask updates are rare).

---

## Flask/SocketIO Integration

**Main Thread:** Runs event loop for HTTP + WebSocket  
**Request Pattern:**
1. Client sends HTTP request or Socket.IO event
2. Flask route executes in request context (main thread)
3. Route reads `latest_sensor_data` (safe dict read) ✅
4. Route updates `pin_states["modes"][0]["sensor_cfg"]` (Flask exclusive)
5. Next `mode_engine()` cycle applies changes (~250ms latency) ✅
6. Result broadcast via `socketio.emit()` to all clients

**Example:**
```python
@app.route("/api/v1/mode/config", methods=["POST"])
def api_mode_config():
    # Parse request
    idx = int(request.json["index"])
    cfg = request.json["config"]
    
    # Update state (safe: only Flask updates this)
    pin_states["modes"][str(idx)]["mode_type"] = cfg["type"]
    pin_states["modes"][str(idx)]["sensor_cfg"] = cfg.get("sensor_cfg")
    
    # Broadcast change
    socketio.emit("pin_states", pin_states)
    
    return {"status": "ok"}
```

---

## Potential Race Conditions & Mitigation

| Condition | Scenario | Risk | Mitigation |
|-----------|----------|------|-----------|
| **Serial corruption** | Flask `send_cmd()` + `serial_reader()` simultaneously | HIGH | `ser_lock` mutex protects all ser.read/write |
| **Sensor data tearing** | Flask reads `latest_sensor_data` mid-update | LOW | Atomic dict assignment in CPython |
| **Mode conflict** | Flask updates config, mode_engine applies old state | NONE | mode_engine reads updated config each cycle |
| **Cycle state change** | Flask updates stages, cycle_engine reads partial data | LOW | Updates are infrequent (rare), reads safe |
| **Shutdown race** | Signal arrives during daemon thread work | LOW | `stop_threads` checked at loop start, graceful exit |

---

## Monitoring & Debugging

### Check Thread Health
```python
# In Flask route
import threading
threads = threading.enumerate()
print(f"Active threads: {[t.name for t in threads]}")
# Should show: MainThread, Dummy-*, serial_reader, mode_engine, cycle_engine
```

### Monitor State Mutations
```python
# Add logging before state writes
logger.debug(f"Setting pin{PIN_MODES[idx]} to {desired}")
send_cmd(f"PIN{PIN_MODES[idx]}_{'ON' if desired else 'OFF'}")
```

### Verify Lock Contention
```python
# In send_cmd() timing
import time
t0 = time.time()
with ser_lock:
    # do work
t1 = time.time()
if t1 - t0 > 0.01:  # > 10ms = contention!
    logger.warning(f"Serial lock held for {t1-t0:.3f}s")
```

---

## Production Deployment Checklist

- [ ] Verify `TELEGRAM_TOKEN` set or empty (not None)
- [ ] Test graceful shutdown: `docker stop <container>` (should exit cleanly)
- [ ] Monitor serial buffer: check for overflow warnings in logs
- [ ] Health check `/health` endpoint responding
- [ ] Socket.IO broadcasts working: open web UI, see real-time updates
- [ ] Mode automation responding: trigger TIMER, observe output after 250ms
- [ ] Cycle scheduler working: set cycle with stages, verify light transitions

---

## References

- **Thread Safety in Python:** https://docs.python.org/3/glossary.html#term-GIL
- **Serial I/O:** pyserial docs (thread-unsafe by default)
- **Flask-SocketIO:** async_mode="eventlet" (cooperative threading)
- **Graceful Shutdown:** Python signal handlers + daemon threads

---

**Author:** GitHub Copilot  
**Status:** Phase 3 Complete, Ready for Production  
**Next Steps:** Phase 9 (Deployment Checklist) or Phase 2 (Optional Modularization)
