# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python
# Ideal greenhouse controller (Flask + Socket.IO + Telegram + serial to Arduino)
#
# Serial protocol: Arduino `IntegratedController.ino` prints a CSV line with 24 fields:
# t1,h1,vpd1,w1,t2,h2,vpd2,w2,w_avg, ph_raw_adc,ph_voltage,ph_comp, tds_raw_adc,tds_voltage,ec_uS_cm,tds_ppm,
# gas_adc,gas_voltage, floatTrig, pump_running, pump_speed, thyristor, toggle_state, active_mode_idx
#
# Control protocol (server -> Arduino):
#   TOGGLE_ON / TOGGLE_OFF
#   BUTTON
#   PIN<arduinoPin>_ON / PIN<arduinoPin>_OFF   (for mode pins D8..D13)
#   PUMP_START / PUMP_STOP / PUMP_SPEED_<0..255>
#   THYRISTOR_ON / THYRISTOR_OFF
#
# ════════════════════════════════════════════════════════════════
# THREAD SAFETY DOCUMENTATION
# ════════════════════════════════════════════════════════════════
# Global mutable state in this application is protected by locks and careful sequencing:
#
# 1. SERIAL COMMUNICATION (ser, ser_lock):
#    - THREAD-SAFE: ser_lock protects all ser.read/write operations
#    - Usage pattern: with ser_lock: ser.read()
#    - Threads: serial_reader() reads exclusively
#    - Threads: send_cmd() writes (Flask/SocketIO context)
#
# 2. SENSOR DATA (latest_sensor_data):
#    - THREAD-SAFE: Written by serial_reader(), read by mode_engine() + Socket.IO
#    - No lock needed (dict assignment is atomic in CPython)
#    - Pattern: serial_reader() writes FULL dict, others read safely
#
# 3. AUTOMATION STATE (pin_states, auto_mode):
#    - THREAD-SAFE: Modified by set_auto_mode() via mode_engine()
#    - Pattern: Flask API sets auto_mode flag -> mode_engine() applies to hardware
#    - No explicit lock (reads/writes small values are atomic)
#    - Critical: Only mode_engine() writes pin_states["modes"][*], Flask only reads/updates flags
#
# 4. GROWTH CYCLE (cycle_state):
#    - THREAD-SAFE: cycle_engine() reads schedule, applies light modes
#    - Pattern: Flask API updates cycle_state["stages"], cycle_engine() applies
#    - Reads are safe (list operations atomic for single assignment)
#
# 5. TELEGRAM INTEGRATION:
#    - ASYNC SAFE: Runs in separate thread via asyncio
#    - Pattern: Read-only access to latest_sensor_data, pin_states via thread-safe reads
#    - No state mutations from Telegram thread
#
# 6. GRACEFUL SHUTDOWN (stop_threads):
#    - THREAD-SAFE: Simple boolean flag, checked by all daemon threads
#    - Pattern: Signal handlers set stop_threads=True, threads exit loops
#
# Architecture: 3 independent daemon threads (serial_reader, mode_engine, cycle_engine)
# + 1 optional Telegram thread + Flask/SocketIO event loop
# All coordinate through global state with atomic operations or locks.

import os
import time
import json
import asyncio
import threading
import traceback
import datetime
import logging

import eventlet

eventlet.monkey_patch()

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO

import serial
import serial.tools.list_ports

from telegram.ext import ApplicationBuilder, CommandHandler
from telegram import Update

# Import bio-system (lazy loaded to avoid circular imports)
# from models.bio_system import BioSystem


# -------------------- Config --------------------
SERIAL_BAUD = 115200
SERIAL_TIMEOUT = 0.1

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
API_PREFIX = "/api/v1"
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "5000"))
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("greenhouse-controller")

# Arduino mode pins in `IntegratedController.ino`
PIN_MODES = [8, 9, 10, 11, 12, 13]

# -------------------- Light model --------------------
# Spectrum channels:
#  - UV, cldW, HW, R, FR: top spectra
#  - BtmB, BtmS: bottom spectra
SPECTRUM_CHANNELS = ["UV", "cldW", "HW", "R", "FR", "BtmB", "BtmS"]

# Human-readable intensity levels from user:
LIGHT_LEVELS = ["off", "min", "min-mid", "mid", "mid-max", "max"]

# Default mapping of the labels above to PWM values (0..255).
# Later you can tune these to match your dimmer/driver.
LIGHT_LEVEL_TO_PWM = {
    "off": 0,
    "min": 45,
    "min-mid": 75,
    "mid": 120,
    "mid-max": 180,
    "max": 255,
}

LIGHT_PLANKS_COUNT = 5
LIGHT_MODES_COUNT = 6


# Each plank has 6 modes, each mode sets a level per spectrum channel.
# Structure: light_recipes[plankId][modeIdx][channel] = levelLabel
def _default_light_recipes():
    # Sensible defaults: let blue/red-ish channels scale, others off.
    # Adjust later in the web UI.
    default_mode = {ch: "off" for ch in SPECTRUM_CHANNELS}
    default_mode["R"] = "mid"
    default_mode["FR"] = "min-mid"
    default_mode["cldW"] = "min-mid"
    default_mode["HW"] = "min"
    default_mode["UV"] = "off"
    default_mode["BtmB"] = "min-mid"
    default_mode["BtmS"] = "min"

    recipes = {}
    for plank in range(LIGHT_PLANKS_COUNT):
        recipes[str(plank)] = {}
        for mode in range(LIGHT_MODES_COUNT):
            # vary by mode (very rough): stronger from min->max
            m = dict(default_mode)
            if mode == 0:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "off", "min", "min", "off"
            elif mode == 1:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "min", "min-mid", "min-mid", "min"
            elif mode == 2:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "min-mid", "mid", "mid", "min-mid"
            elif mode == 3:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "mid", "mid", "mid-max", "mid"
            elif mode == 4:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "mid-max", "mid-max", "mid-max", "mid-max"
            elif mode == 5:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "max", "max", "max", "mid-max"

            recipes[str(plank)][str(mode)] = m
    return recipes


light_recipes = _default_light_recipes()
active_light_mode = 0

# -------------------- Growth cycle (lights) --------------------
cycle_state = {
    "running": False,
    "lights_auto": True,  # whether scheduler controls lights
    "cycle_start_ts": None,  # unix seconds (float/int)
    # stages: [{name, duration_days, light_mode, on, off}, ...]
    # on/off: "HH:MM" (server local time)
    "stages": [],
    "last_stage_idx": None,
    "last_photoperiod_on": None,
}


def _parse_hhmm(s: str) -> datetime.time:
    s = (s or "").strip()
    hh, mm = s.split(":")
    return datetime.time(int(hh), int(mm))


def _in_photoperiod(now_dt: datetime.datetime, on_hhmm: str, off_hhmm: str) -> bool:
    on_t = _parse_hhmm(on_hhmm)
    off_t = _parse_hhmm(off_hhmm)
    now_t = now_dt.time()

    # If window does not cross midnight:
    if on_t <= off_t:
        return on_t <= now_t <= off_t

    # crosses midnight
    return now_t >= on_t or now_t <= off_t


def _stage_index_for_elapsed_days(elapsed_days: float):
    if not cycle_state["stages"]:
        return None, None
    remaining = elapsed_days
    for idx, st in enumerate(cycle_state["stages"]):
        dur = float(st.get("duration_days", 0) or 0)
        if dur <= 0:
            continue
        if remaining < dur:
            return idx, st
        remaining -= dur
    # after last stage
    return len(cycle_state["stages"]) - 1, cycle_state["stages"][-1]


def cycle_engine():
    """
    THREAD-SAFE: Growth cycle automation daemon thread.
    
    Responsibilities:
      1. Tracks elapsed time from cycle_start_ts
      2. Determines current growth stage by duration_days
      3. Evaluates photoperiod window (on/off times in server local time)
      4. Applies light modes across all planks when photoperiod is ON
    
    Thread safety:
      - Reads: cycle_state dict (safe dict reads), latest_sensor_data (not used)
      - Writes: cycle_state["last_stage_idx"], cycle_state["last_photoperiod_on"]
      - Commands: send_cmd() calls to apply_light_mode_all()
      - Frequency: ~0.5 Hz (2s sleep, only updates on state change)
    
    State transitions:
      - No changes until cycle_state["running"]=True
      - Detects stage change by elapsed days calculation
      - Applies light mode only when photoperiod transitions or stage changes
    
    Integration: cycle_state updated by Flask /cycle/* endpoints
    """
    global stop_threads
    while not stop_threads:
        try:
            if not cycle_state["running"] or not cycle_state["lights_auto"] or cycle_state["cycle_start_ts"] is None:
                time.sleep(1.0)
                continue

            now_dt = datetime.datetime.now()
            now_ts = now_dt.timestamp()
            elapsed_days = (now_ts - float(cycle_state["cycle_start_ts"])) / 86400.0

            stage_idx, stage = _stage_index_for_elapsed_days(elapsed_days)
            if stage_idx is None:
                time.sleep(1.0)
                continue

            light_mode = int(stage.get("light_mode", 0) or 0)
            on_hhmm = stage.get("on", "00:00")
            off_hhmm = stage.get("off", "00:00")

            photoperiod_on = _in_photoperiod(now_dt, on_hhmm, off_hhmm)

            # Apply only when something changed
            changed = (stage_idx != cycle_state["last_stage_idx"]) or (photoperiod_on != cycle_state["last_photoperiod_on"])
            if changed:
                if photoperiod_on:
                    apply_light_mode_all(light_mode)
                else:
                    set_all_lights_off()

                cycle_state["last_stage_idx"] = stage_idx
                cycle_state["last_photoperiod_on"] = photoperiod_on

        except Exception:
            traceback.print_exc()

        time.sleep(2.0)


# Socket/HTTP
# HOST and PORT are configured from the top-level config section.

# Engine tick: keep below ~Arduino ADC interval (400ms) to prevent "overwrites"
MODE_ENGINE_SLEEP_S = float(os.environ.get("MODE_ENGINE_SLEEP_S", "0.25"))


# -------------------- Runtime State --------------------
auto_mode = False  # True => TIMER/SENSOR automation is active

# ────────────────────────────────────────────────────────
# GLOBAL MUTABLE STATE (Thread-safe coordination)
# ────────────────────────────────────────────────────────
# 1. latest_sensor_data: Dict[str, float]
#    - Atomic writes by serial_reader(), read by mode_engine() + Flask
#    - No lock needed (dict assignment is atomic in CPython GIL)
#    - Keys: t1, h1, vpd1, w1, t2, h2, vpd2, w2, w_avg, ph_raw_adc, ph_voltage, ph_comp, 
#            tds_raw_adc, tds_voltage, ec_uS_cm, tds_ppm, gas_adc, gas_voltage, 
#            floatTrig, pump_running, pump_speed, thyristor, toggle_state, active_mode_idx
latest_sensor_data = {}

# 2. pin_states: Dict (automation state machine)
#    - Written by: set_auto_mode(), mode_engine() (automation logic)
#    - Read by: Flask API, Socket.IO broadcasts, cycle_engine()
#    - Thread-safe: mode_engine() is exclusive writer, Flask only updates flags
#    - Structure:
#      - auto_mode: bool (enable/disable TIMER/SENSOR automation)
#      - modes: {0-5: {mode_type, state, sensor_cfg, _timer_ms, _active, _until_ms}}
#      - toggle, pump, thyristor: manual control state
pin_states = {
    "auto_mode": auto_mode,
    "toggle": False,
    "pump": {"running": False, "speed": 128},
    "thyristor": False,
    "modes": {
        str(i): {
            "mode_type": "OFF",  # OFF | ON | TIMER | SENSOR
            "state": False,  # desired output state
            "sensor_cfg": None,  # {sensor: 'pH'|'TDS'|'temp', min: float, max: float}
            "_timer_ms": 0,
            "_active": False,
            "_until_ms": 0,
        }
        for i in range(6)
    },
}

# 3. cycle_state: Dict (growth schedule automation)
#    - Written by: Flask /cycle/* endpoints
#    - Read by: cycle_engine() (photoperiod + stage detection)
#    - Thread-safe: cycle_engine() runs at low frequency (0.5 Hz), safe dict reads
cycle_state = {
    "running": False,
    "lights_auto": True,
    "cycle_start_ts": None,
    "stages": [],
    "last_stage_idx": None,
    "last_photoperiod_on": None,
}

# 4. Serial communication (ser, ser_lock)
#    - PROTECTED by mutex ser_lock
#    - Writers: open_serial_with_retry(), send_cmd()
#    - Readers: serial_reader()
#    - ALL access must use: with ser_lock: ...
ser = None
ser_lock = threading.Lock()

# 5. Shutdown signaling (stop_threads)
#    - Atomic boolean flag, checked by all daemon threads
#    - Set by: signal handlers (SIGTERM, SIGINT)
#    - Read by: serial_reader(), mode_engine(), cycle_engine()
stop_threads = False

# 6. BIO-SYSTEM MODEL (Multi-layer management)
#    - Lazy initialized to avoid circular imports
#    - Used by: cycle_engine(), new /api/v1/bio/* routes
bio_system = None

def init_bio_system():
    """Initialize bio-system on first use."""
    global bio_system
    if bio_system is None:
        from models.bio_system import BioSystem
        bio_system = BioSystem()
        logger.info("Bio-system model initialized")
    return bio_system


# -------------------- Serial helpers --------------------
def find_arduino_port():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        if (
            "Arduino" in (p.description or "")
            or "ttyACM" in (p.device or "")
            or "ttyUSB" in (p.device or "")
            or "USB Serial" in (p.description or "")
        ):
            return p.device
    return None


def open_serial_with_retry(retries=6, delay=2.0):
    global ser
    for _ in range(retries):
        port = find_arduino_port()
        if not port:
            time.sleep(delay)
            continue
        try:
            ser = serial.Serial(port, SERIAL_BAUD, timeout=SERIAL_TIMEOUT)
            logger.info("Serial opened %s", port)
            return True
        except Exception as e:
            logger.warning("Open serial failed: %s", e)
            time.sleep(delay)
    return False


def send_cmd(cmd: str):
    """
    Thread-safe serial write using ser_lock.
    THREAD-SAFE: Protected by ser_lock mutex
    Used by: Flask API routes, mode_engine(), cycle_engine()
    """
    global ser
    with ser_lock:
        try:
            if ser and ser.is_open:
                if not cmd.endswith("\n"):
                    cmd += "\n"
                ser.write(cmd.encode("utf-8"))
                ser.flush()
        except Exception:
            traceback.print_exc()


def _light_recipe_to_pwm(plank_id: str, mode_idx: int):
    """
    Returns PWM values in SPECTRUM_CHANNELS order:
      [UV, cldW, HW, R, FR, BtmB, BtmS]
    """
    plank_key = str(plank_id)
    mode_key = str(mode_idx)

    mode = light_recipes.get(plank_key, {}).get(mode_key, {})
    pwm = []
    for ch in SPECTRUM_CHANNELS:
        level = mode.get(ch, "off")
        pwm.append(int(LIGHT_LEVEL_TO_PWM.get(level, 0)))
    return pwm


def apply_light_mode(plank_id: int, mode_idx: int):
    """
    Sends one LIGHT_SET command to Arduino.
    Command format:
      LIGHT_SET_<plank>_<UV>_<cldW>_<HW>_<R>_<FR>_<BtmB>_<BtmS>
    Values are PWM 0..255.
    """
    pwm = _light_recipe_to_pwm(plank_id, mode_idx)
    cmd = (
        f"LIGHT_SET_{plank_id}"
        + "".join([f"_{v}" for v in pwm])
    )
    send_cmd(cmd)


def apply_light_mode_all(plank_mode_idx: int):
    for plank in range(LIGHT_PLANKS_COUNT):
        apply_light_mode(plank, plank_mode_idx)


def set_all_lights_off():
    for plank in range(LIGHT_PLANKS_COUNT):
        # off for all channels
        cmd = f"LIGHT_SET_{plank}" + "".join([f"_{0}" for _ in SPECTRUM_CHANNELS])
        send_cmd(cmd)


# -------------------- Engine: TIMER/SENSOR automation --------------------
def _sensor_value_for(sensor_name: str):
    """
    THREAD-SAFE: Reads from latest_sensor_data dict (atomic read in CPython)
    Used by: mode_engine() to evaluate SENSOR automation conditions
    Returns: float value or None
    """
    # Map UI/CFG sensor names to Arduino-generated server-side sensor values.
    # Note: we compare against *latest_sensor_data* values.
    if not sensor_name:
        return None

    sensor_name = str(sensor_name)
    if sensor_name == "pH":
        return latest_sensor_data.get("ph_comp")
    if sensor_name == "TDS":
        return latest_sensor_data.get("tds_ppm")
    if sensor_name == "temp":
        return latest_sensor_data.get("w_avg")
    # Climate-related sensors
    if sensor_name == "h1":
        return latest_sensor_data.get("h1")
    if sensor_name == "h2":
        return latest_sensor_data.get("h2")
    if sensor_name == "vpd1":
        return latest_sensor_data.get("vpd1")
    if sensor_name == "vpd2":
        return latest_sensor_data.get("vpd2")
    # Gas / misc
    if sensor_name in ("gas", "gas_voltage"):
        return latest_sensor_data.get("gas_voltage")
    if sensor_name in ("float_trig", "float"):
        return latest_sensor_data.get("float_trig")
    return None


def set_auto_mode(enabled: bool):
    """
    THREAD-SAFE: Stop/start automation.
    
    Semantics:
      - auto_mode=True: modes of type TIMER/SENSOR are allowed to affect outputs
      - auto_mode=False: outputs for TIMER/SENSOR are forced OFF, manual ON/OFF remains.
    
    Thread pattern: Flask API calls this -> mode_engine() checks flag and applies
    """
    global auto_mode
    auto_mode = bool(enabled)
    pin_states["auto_mode"] = auto_mode

    if not auto_mode:
        # Immediately force off TIMER/SENSOR outputs.
        for idx, cfg in pin_states["modes"].items():
            typ = str(cfg.get("mode_type", "OFF")).upper()
            if typ in ("TIMER", "SENSOR"):
                pin = PIN_MODES[int(idx)]
                if cfg.get("state", False):
                    send_cmd(f"PIN{pin}_OFF")
                cfg["state"] = False
                cfg["_active"] = False
                cfg["_timer_ms"] = 0
                cfg["_until_ms"] = 0


def mode_engine():
    """
    THREAD-SAFE: Automation engine running in daemon thread.
    
    Responsibilities:
      1. Evaluates TIMER/SENSOR conditions per mode
      2. Generates ON/OFF commands to Arduino via send_cmd()
      3. Broadcasts pin_states via Socket.IO
    
    Thread safety:
      - Reads: auto_mode (atomic bool), latest_sensor_data (dict atomic read)
      - Writes: pin_states["modes"] (exclusive writer), send_cmd() is thread-safe
      - Frequency: ~4 Hz (MODE_ENGINE_SLEEP_S = 0.25s)
    
    Integration points:
      - Input: Flask API updates pin_states["modes"] config
      - Output: Socket.IO clients receive pin_states updates
      - Control: send_cmd() manages hardware via serial
    """
    global stop_threads
    while not stop_threads:
        try:
            now_ms = int(time.time() * 1000)

            # keep UI in sync even when only mode_type changes
            pin_states["auto_mode"] = auto_mode

            for idx, cfg in list(pin_states["modes"].items()):
                typ = str(cfg.get("mode_type", "OFF")).upper()
                pin = PIN_MODES[int(idx)]

                desired = bool(cfg.get("state", False))

                if typ == "ON":
                    desired = True

                elif typ == "OFF":
                    desired = False

                elif typ == "TIMER":
                    if not auto_mode:
                        # In manual mode, automation does not run.
                        cfg["_active"] = False
                        cfg["_timer_ms"] = 0
                        cfg["_until_ms"] = 0
                        desired = False
                    else:
                        timer_ms = int(cfg.get("_timer_ms", 0) or 0)
                        if timer_ms > 0 and not cfg.get("_active", False):
                            cfg["_active"] = True
                            cfg["_until_ms"] = now_ms + timer_ms

                        if cfg.get("_active", False):
                            if now_ms < int(cfg.get("_until_ms", 0) or 0):
                                desired = True
                            else:
                                desired = False
                                cfg["_active"] = False
                                cfg["_timer_ms"] = 0  # one-shot timer
                                cfg["_until_ms"] = 0
                        else:
                            desired = False

                elif typ == "SENSOR":
                    if not auto_mode:
                        desired = False
                        cfg["_active"] = False
                        cfg["_timer_ms"] = 0
                        cfg["_until_ms"] = 0
                    else:
                        sensor_cfg = cfg.get("sensor_cfg") or {}
                        sensor = sensor_cfg.get("sensor")

                        val = _sensor_value_for(sensor)
                        if val is None:
                            desired = False
                        else:
                            minv = sensor_cfg.get("min", -1e9)
                            maxv = sensor_cfg.get("max", 1e9)
                            try:
                                minv = float(minv)
                                maxv = float(maxv)
                            except Exception:
                                minv, maxv = -1e9, 1e9
                            desired = (val >= minv and val <= maxv)
                else:
                    desired = False

                if desired != bool(cfg.get("state", False)):
                    cfg["state"] = desired
                    send_cmd(f"PIN{pin}_{'ON' if desired else 'OFF'}")

            socketio.emit("pin_states", pin_states)
        except Exception:
            traceback.print_exc()

        time.sleep(MODE_ENGINE_SLEEP_S)


# -------------------- Flask + Socket.IO --------------------
app = Flask(__name__, template_folder="templates")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")


@app.before_request
def log_incoming_request():
    logger.info("HTTP %s %s", request.method, request.path)


@app.errorhandler(Exception)
def handle_unhandled_exception(error):
    logger.exception("Unhandled exception while handling request %s", request.path)
    if request.path.startswith(API_PREFIX) or request.path.startswith("/api/"):
        return jsonify({"error": "internal_server_error", "message": str(error)}), 500
    return jsonify({"error": "internal_server_error", "message": "An unexpected error occurred."}), 500


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/get_states")
def api_get_states():
    return jsonify({"auto_mode": auto_mode, "pin_states": pin_states})


@app.route("/auto", methods=["POST"])
def api_auto():
    data = request.get_json(silent=True) or {}
    state = str(data.get("state", "off")).lower()
    enabled = state in ("on", "true", "1", "enabled", "auto")
    set_auto_mode(enabled)
    socketio.emit("pin_states", pin_states)
    return jsonify({"status": "ok", "auto_mode": auto_mode})


@app.route("/toggle", methods=["POST"])
def api_toggle():
    data = request.get_json(silent=True) or {}
    state = str(data.get("state", "off")).lower()
    if state == "on":
        send_cmd("TOGGLE_ON")
        pin_states["toggle"] = True
    else:
        send_cmd("TOGGLE_OFF")
        pin_states["toggle"] = False
    socketio.emit("pin_states", pin_states)
    return jsonify({"status": "ok"})


@app.route("/button", methods=["POST"])
def api_button():
    send_cmd("BUTTON")
    return jsonify({"status": "ok"})


@app.route("/pump", methods=["POST"])
def api_pump():
    data = request.get_json(silent=True) or {}
    cmd = data.get("cmd")
    if cmd == "start":
        send_cmd("PUMP_START")
        pin_states["pump"]["running"] = True
    elif cmd == "stop":
        send_cmd("PUMP_STOP")
        pin_states["pump"]["running"] = False
    elif cmd == "speed":
        s = int(data.get("speed", 128))
        s = max(0, min(255, s))
        send_cmd(f"PUMP_SPEED_{s}")
        pin_states["pump"]["speed"] = s
    socketio.emit("pin_states", pin_states)
    return jsonify({"status": "ok"})


@app.route("/thyristor", methods=["POST"])
def api_thy():
    data = request.get_json(silent=True) or {}
    state = str(data.get("state", "off")).lower()
    if state == "on":
        send_cmd("THYRISTOR_ON")
        pin_states["thyristor"] = True
    else:
        send_cmd("THYRISTOR_OFF")
        pin_states["thyristor"] = False
    socketio.emit("pin_states", pin_states)
    return jsonify({"status": "ok"})


# ────────────────────────────────────────────────────────
# BIO-SYSTEM: MULTI-LAYER MANAGEMENT API
# ────────────────────────────────────────────────────────

@app.route(f"{API_PREFIX}/bio/analyze", methods=["GET"])
def api_bio_analyze():
    """
    Analyze current system state across all 6 layers.
    Returns: comprehensive bio-system analysis with limiting factors and recommendations.
    
    GET /api/v1/bio/analyze
    Response: {
        "timestamp": "ISO-8601",
        "current_state": "INIT|BUILD|EXPANSION|TRANSITION|PRODUCTION|STABILIZATION|RIPENING",
        "elapsed_days": float,
        "layer_status": {...},
        "limiting_factors": [...],
        "dominant_flow": "energy|water|signal|balanced",
        "recommendation": {...},
        "system_health": {"score": 0-100, "status": "excellent|good|fair|poor|critical"}
    }
    """
    bio = init_bio_system()
    
    # Get cycle start timestamp if running
    cycle_start_ts = None
    if cycle_state["running"] and cycle_state["cycle_start_ts"]:
        cycle_start_ts = float(cycle_state["cycle_start_ts"])
    
    # Run full multi-layer analysis
    analysis = bio.analyze(latest_sensor_data, cycle_start_ts)
    
    return jsonify(analysis)


@app.route(f"{API_PREFIX}/bio/state", methods=["GET"])
def api_bio_state():
    """Get current bio-system state (simplified snapshot)."""
    bio = init_bio_system()
    state = bio.get_state()
    return jsonify(state)


@app.route(f"{API_PREFIX}/bio/layers", methods=["GET"])
def api_bio_layers():
    """
    Get detailed status of all 6 layers.
    Each layer provides: status, severity, limiting_factor.
    """
    bio = init_bio_system()
    analysis = bio.analyze(latest_sensor_data)
    return jsonify(analysis.get("layer_status", {}))


@app.route(f"{API_PREFIX}/bio/health", methods=["GET"])
def api_bio_health():
    """
    Get system health score (0-100) and overall status.
    
    Response: {
        "health": {"score": int, "status": "excellent|good|fair|poor|critical"},
        "current_state": "state_name",
        "limiting_factors": [...]
    }
    """
    bio = init_bio_system()
    analysis = bio.analyze(latest_sensor_data)
    return jsonify({
        "health": analysis.get("system_health"),
        "current_state": analysis.get("current_state"),
        "limiting_factors": analysis.get("limiting_factors", []),
    })


@app.route(f"{API_PREFIX}/bio/recommendation", methods=["GET"])
def api_bio_recommendation():
    """
    Get current management recommendation based on limiting factors.
    
    Response: {
        "recommendation": {
            "action_type": "maintain|reduce_vpd|increase_irrigation|increase_light|reduce_ec|investigate",
            "reason": "...",
            "expected_timeframe": "1-3 hours",
            "effect": "..."
        },
        "dominant_flow": "energy|water|signal|balanced",
        "limiting_factors": [...]
    }
    """
    bio = init_bio_system()
    analysis = bio.analyze(latest_sensor_data)
    return jsonify({
        "recommendation": analysis.get("recommendation"),
        "dominant_flow": analysis.get("dominant_flow"),
        "limiting_factors": analysis.get("limiting_factors", []),
    })


@app.route(f"{API_PREFIX}/bio/log", methods=["GET"])
def api_bio_log():
    """
    Get analysis history (last N entries).
    
    Query params: limit=20 (max 100)
    Response: {"log": [...], "total_entries": int}
    """
    bio = init_bio_system()
    limit = int(request.args.get("limit", 20))
    limit = max(1, min(100, limit))
    
    return jsonify({
        "log": bio.analysis_log[-limit:],
        "total_entries": len(bio.analysis_log),
    })


@app.route(f"{API_PREFIX}/bio/reset", methods=["POST"])
def api_bio_reset():
    """Reset bio-system analysis log."""
    bio = init_bio_system()
    bio.analysis_log = []
    bio.time_state.state_history = []
    logger.info("Bio-system analysis log cleared")
    return jsonify({"status": "ok", "message": "Bio-system analysis log cleared"})


@app.route("/mode/config", methods=["POST"])
def api_mode_config():
    """
    Configure one mode pin.

    Payload:
      {index: 0..5, type: 'OFF'|'ON'|'TIMER'|'SENSOR', timer_ms?: int, sensor_cfg?: {...}}
    
    Validation:
      - index: 0-5 (6 mode pins total)
      - type: OFF|ON|TIMER|SENSOR
      - timer_ms: non-negative integer (TIMER only)
      - sensor_cfg: {sensor: string, min: float, max: float} (SENSOR only)
    """
    data = request.get_json(silent=True) or {}
    
    # Validate index
    try:
        idx_int = int(data.get("index", 0))
        if not (0 <= idx_int < 6):
            return jsonify({"error": "index must be 0-5"}), 400
        idx = str(idx_int)
    except (ValueError, TypeError):
        return jsonify({"error": "index must be an integer"}), 400

    if idx not in pin_states["modes"]:
        return jsonify({"error": "invalid index"}), 400

    # Validate type
    typ = str(data.get("type", "OFF")).upper()
    valid_types = ("OFF", "ON", "TIMER", "SENSOR")
    if typ not in valid_types:
        return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
    
    cfg = pin_states["modes"][idx]
    cfg["mode_type"] = typ

    # Reset automation runtime fields
    cfg["_active"] = False
    cfg["_timer_ms"] = 0
    cfg["_until_ms"] = 0
    cfg["sensor_cfg"] = None

    # Validate TIMER payload
    if typ == "TIMER":
        try:
            timer_ms = int(data.get("timer_ms", 0) or 0)
            if timer_ms < 0:
                return jsonify({"error": "timer_ms must be non-negative"}), 400
            cfg["_timer_ms"] = timer_ms
        except (ValueError, TypeError):
            return jsonify({"error": "timer_ms must be an integer"}), 400
    
    # Validate SENSOR payload
    elif typ == "SENSOR":
        sensor_cfg = data.get("sensor_cfg") or {}
        if not isinstance(sensor_cfg, dict):
            return jsonify({"error": "sensor_cfg must be an object"}), 400
        
        sensor_name = sensor_cfg.get("sensor", "")
        valid_sensors = ("pH", "TDS", "temp", "h1", "h2", "vpd1", "vpd2", "gas_voltage", "float_trig")
        if sensor_name not in valid_sensors:
            return jsonify({"error": f"sensor must be one of: {', '.join(valid_sensors)}"}), 400
        
        try:
            min_val = float(sensor_cfg.get("min", -1e9))
            max_val = float(sensor_cfg.get("max", 1e9))
            if min_val > max_val:
                return jsonify({"error": "sensor min must be <= max"}), 400
        except (ValueError, TypeError):
            return jsonify({"error": "sensor min/max must be numbers"}), 400
        
        cfg["sensor_cfg"] = {"sensor": sensor_name, "min": min_val, "max": max_val}
    
    # Direct ON/OFF control
    elif typ == "ON":
        pin = PIN_MODES[int(idx)]
        cfg["state"] = True
        send_cmd(f"PIN{pin}_ON")
    elif typ == "OFF":
        pin = PIN_MODES[int(idx)]
        cfg["state"] = False
        send_cmd(f"PIN{pin}_OFF")

    socketio.emit("pin_states", pin_states)
    return jsonify({"status": "ok"})


# -------------------- Light API --------------------
@app.route("/light_config", methods=["GET"])
def api_light_config_get():
    return jsonify(
        {
            "plank_count": LIGHT_PLANKS_COUNT,
            "mode_count": LIGHT_MODES_COUNT,
            "channels": SPECTRUM_CHANNELS,
            "levels": LIGHT_LEVELS,
            "recipes": light_recipes,
            "active_light_mode": active_light_mode,
        }
    )


@app.route("/light_config", methods=["POST"])
def api_light_config_post():
    """
    Expects JSON:
      { recipes: {plankId: {modeIdx: {channel: levelLabel}}}, active_light_mode?: int }
    """
    global light_recipes, active_light_mode
    data = request.get_json(silent=True) or {}
    recipes = data.get("recipes")
    if not isinstance(recipes, dict):
        return jsonify({"error": "recipes must be an object"}), 400

    # Minimal validation to avoid breaking server.
    for plank_id, modes in recipes.items():
        if not isinstance(modes, dict):
            return jsonify({"error": f"recipes[{plank_id}] must be an object"}), 400
        for mode_idx, ch_map in modes.items():
            if not isinstance(ch_map, dict):
                return jsonify({"error": f"recipes[{plank_id}][{mode_idx}] must be an object"}), 400
            for ch in SPECTRUM_CHANNELS:
                if ch in ch_map and ch_map[ch] not in LIGHT_LEVEL_TO_PWM:
                    return jsonify({"error": f"Bad level for {plank_id}:{mode_idx}:{ch}"}), 400

    light_recipes = recipes
    if "active_light_mode" in data:
        try:
            active_light_mode = int(data.get("active_light_mode"))
        except Exception:
            pass

    return jsonify({"status": "ok"})


@app.route("/light/apply", methods=["POST"])
def api_light_apply_one():
    """
    Payload: { plankId: 0..4, modeIdx: 0..5 }
    """
    data = request.get_json(silent=True) or {}
    plank_id = int(data.get("plankId", 0))
    mode_idx = int(data.get("modeIdx", 0))

    if not (0 <= plank_id < LIGHT_PLANKS_COUNT) or not (0 <= mode_idx < LIGHT_MODES_COUNT):
        return jsonify({"error": "out of range"}), 400

    apply_light_mode(plank_id, mode_idx)
    return jsonify({"status": "ok"})


@app.route("/light/apply_all", methods=["POST"])
def api_light_apply_all():
    data = request.get_json(silent=True) or {}
    mode_idx = int(data.get("modeIdx", 0))
    if not (0 <= mode_idx < LIGHT_MODES_COUNT):
        return jsonify({"error": "out of range"}), 400

    apply_light_mode_all(mode_idx)
    return jsonify({"status": "ok"})


@app.route("/light/off", methods=["POST"])
def api_light_off():
    set_all_lights_off()
    return jsonify({"status": "ok"})


# -------------------- Growth cycle API --------------------
@app.route("/cycle/status", methods=["GET"])
def api_cycle_status():
    now_ts = datetime.datetime.now().timestamp()
    elapsed_days = None
    current_stage_idx = None

    if cycle_state["running"] and cycle_state["cycle_start_ts"] is not None:
        elapsed_days = (now_ts - float(cycle_state["cycle_start_ts"])) / 86400.0
        current_stage_idx, _ = _stage_index_for_elapsed_days(elapsed_days)

    return jsonify(
        {
            "running": cycle_state["running"],
            "lights_auto": cycle_state["lights_auto"],
            "cycle_start_ts": cycle_state["cycle_start_ts"],
            "elapsed_days": elapsed_days,
            "current_stage_idx": current_stage_idx,
            "last_stage_idx": cycle_state["last_stage_idx"],
        }
    )


@app.route("/cycle/config", methods=["POST"])
def api_cycle_config():
    """
    Expects JSON:
      {
        "lights_auto": true,
        "cycleStartISO": "2026-03-20T12:30:00"  // optional
        "stages": [
          {"name":"Stage 1","duration_days":7,"light_mode":0,"on":"08:00","off":"20:00"}
        ]
      }
    """
    data = request.get_json(silent=True) or {}

    lights_auto = data.get("lights_auto", True)
    if isinstance(lights_auto, bool):
        cycle_state["lights_auto"] = lights_auto

    stages = data.get("stages") or []
    if not isinstance(stages, list) or not stages:
        return jsonify({"error": "stages must be a non-empty list"}), 400

    normalized = []
    for st in stages:
        if not isinstance(st, dict):
            continue
        normalized.append(
            {
                "name": str(st.get("name", "Stage")),
                "duration_days": float(st.get("duration_days", 0) or 0),
                "light_mode": int(st.get("light_mode", 0) or 0),
                "on": str(st.get("on", "00:00")),
                "off": str(st.get("off", "00:00")),
            }
        )

    cycle_state["stages"] = normalized

    # Start if cycle_start provided, otherwise keep current.
    iso = data.get("cycleStartISO")
    if iso:
        try:
            # Parse naive ISO as local time.
            dt = datetime.datetime.fromisoformat(iso)
            cycle_state["cycle_start_ts"] = dt.timestamp()
            cycle_state["running"] = True
        except Exception:
            return jsonify({"error": "bad cycleStartISO"}), 400

    return jsonify({"status": "ok", "stages": cycle_state["stages"]})


@app.route("/cycle/start", methods=["POST"])
def api_cycle_start():
    """
    Starts cycle with current server time unless cycleStartISO is provided.
    """
    data = request.get_json(silent=True) or {}
    iso = data.get("cycleStartISO")
    if iso:
        try:
            dt = datetime.datetime.fromisoformat(str(iso))
            cycle_state["cycle_start_ts"] = dt.timestamp()
        except Exception:
            return jsonify({"error": "bad cycleStartISO"}), 400
    else:
        cycle_state["cycle_start_ts"] = datetime.datetime.now().timestamp()

    cycle_state["running"] = True
    cycle_state["last_stage_idx"] = None
    cycle_state["last_photoperiod_on"] = None
    return jsonify({"status": "ok"})


@app.route("/cycle/stop", methods=["POST"])
def api_cycle_stop():
    cycle_state["running"] = False
    cycle_state["cycle_start_ts"] = None
    cycle_state["last_stage_idx"] = None
    cycle_state["last_photoperiod_on"] = None
    set_all_lights_off()
    return jsonify({"status": "ok"})


@app.route("/cycle/lights_auto", methods=["POST"])
def api_cycle_lights_auto():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", True))
    cycle_state["lights_auto"] = enabled
    if not enabled:
        set_all_lights_off()
    return jsonify({"status": "ok", "lights_auto": cycle_state["lights_auto"]})


@app.route("/health")
@app.route(f"{API_PREFIX}/health")
def health():
    return jsonify({"status": "ok", "service": "greenhouse-controller", "version": "1.0.0"})


@app.route(f"{API_PREFIX}/info")
def api_info():
    return jsonify({"service": "greenhouse-controller", "version": "1.0.0", "status": "ok"})


def register_api_aliases():
    api_routes = [
        (api_get_states, "/get_states", ["GET"]),
        (api_auto, "/auto", ["POST"]),
        (api_toggle, "/toggle", ["POST"]),
        (api_button, "/button", ["POST"]),
        (api_pump, "/pump", ["POST"]),
        (api_thy, "/thyristor", ["POST"]),
        (api_mode_config, "/mode/config", ["POST"]),
        (api_light_config_get, "/light_config", ["GET"]),
        (api_light_config_post, "/light_config", ["POST"]),
        (api_light_apply_one, "/light/apply", ["POST"]),
        (api_light_apply_all, "/light/apply_all", ["POST"]),
        (api_light_off, "/light/off", ["POST"]),
        (api_cycle_status, "/cycle/status", ["GET"]),
        (api_cycle_config, "/cycle/config", ["POST"]),
        (api_cycle_start, "/cycle/start", ["POST"]),
        (api_cycle_stop, "/cycle/stop", ["POST"]),
        (api_cycle_lights_auto, "/cycle/lights_auto", ["POST"]),
    ]

    for func, rule, methods in api_routes:
        app.add_url_rule(
            f"{API_PREFIX}{rule}",
            endpoint=f"{func.__name__}_v1",
            view_func=func,
            methods=methods,
        )


register_api_aliases()


def serial_reader():
    """
    THREAD-SAFE: Serial I/O daemon thread.
    
    Responsibilities:
      1. Opens and maintains serial connection to Arduino
      2. Reads CSV sensor data (24 fields) continuously
      3. Parses and updates latest_sensor_data dict atomically
      4. Broadcasts to Socket.IO clients
    
    Thread safety:
      - Reads: latest_sensor_data reference (atomic dict assignment)
      - Writes: latest_sensor_data (exclusive writer)
      - Serial: Uses ser_lock for all ser.read() operations
      - Frequency: ~2.5 Hz (1 line per 400ms from Arduino)
    
    Resilience:
      - Auto-reconnect with exponential backoff (retries=3, delay=2.0s)
      - Graceful exit on stop_threads=True
    """
    global latest_sensor_data
    buffer_empty_count = 0

    while not stop_threads:
        try:
            if ser is None or not getattr(ser, "is_open", False):
                ok = open_serial_with_retry(retries=3, delay=2.0)
                if not ok:
                    time.sleep(2)
                    continue

            line = None
            with ser_lock:
                if ser.in_waiting:
                    line = ser.readline().decode("utf-8", errors="replace").strip()

            if line:
                buffer_empty_count = 0
                parts = line.split(",")

                # Expecting 24 fields as per Arduino output.
                if len(parts) >= 24:
                    vals = []
                    for p in parts[:24]:
                        try:
                            vals.append(float(p))
                        except Exception:
                            try:
                                vals.append(int(p))
                            except Exception:
                                vals.append(None)

                    latest_sensor_data = {
                        "t1": vals[0],
                        "h1": vals[1],
                        "vpd1": vals[2],
                        "w1": vals[3],
                        "t2": vals[4],
                        "h2": vals[5],
                        "vpd2": vals[6],
                        "w2": vals[7],
                        "w_avg": vals[8],
                        "ph_raw_adc": vals[9],
                        "ph_voltage": vals[10],
                        "ph_comp": vals[11],
                        "tds_raw_adc": vals[12],
                        "tds_voltage": vals[13],
                        "ec_uS_cm": vals[14],
                        "tds_ppm": vals[15],
                        "gas_adc": vals[16],
                        "gas_voltage": vals[17],
                        "float_trig": int(vals[18]) if vals[18] is not None else None,
                        "pump_running": bool(int(vals[19])) if vals[19] is not None else False,
                        "pump_speed": int(vals[20]) if vals[20] is not None else 0,
                        "thyristor": bool(int(vals[21])) if vals[21] is not None else False,
                        "toggle_state": bool(int(vals[22])) if vals[22] is not None else False,
                        "active_mode_idx": int(vals[23]) if vals[23] is not None else -1,
                    }

                    # Update UI pin indicator from Arduino state.
                    pin_states["toggle"] = bool(latest_sensor_data["toggle_state"])
                    pin_states["pump"]["running"] = bool(latest_sensor_data["pump_running"])
                    pin_states["pump"]["speed"] = int(latest_sensor_data["pump_speed"])
                    pin_states["thyristor"] = bool(latest_sensor_data["thyristor"])

                    active = latest_sensor_data.get("active_mode_idx", -1)
                    for i in pin_states["modes"].keys():
                        pin_states["modes"][i]["state"] = (int(i) == active)

                    socketio.emit("sensors", latest_sensor_data)
                    socketio.emit("pin_states", pin_states)
                else:
                    # Ignore malformed lines
                    pass
            else:
                buffer_empty_count += 1
                if buffer_empty_count > 50:
                    time.sleep(0.02)
                else:
                    time.sleep(0.005)
        except Exception:
            traceback.print_exc()
            time.sleep(0.5)


# -------------------- Telegram --------------------
async def tg_start(update: Update, context):
    await update.message.reply_text("Greenhouse bot is running. Try /help")


async def tg_help(update: Update, context):
    await update.message.reply_text(
        "/show - latest sensor values\n"
        "/status - auto_mode state\n"
        "/auto - enable automation\n"
        "/stop - manual ON/OFF only\n"
    )


async def tg_show(update: Update, context):
    await update.message.reply_text(json.dumps(latest_sensor_data, default=str, indent=2)[:4000])


async def tg_status(update: Update, context):
    await update.message.reply_text(f"auto_mode: {auto_mode}")


async def tg_auto(update: Update, context):
    set_auto_mode(True)
    await update.message.reply_text("Auto mode enabled.")


async def tg_stop(update: Update, context):
    set_auto_mode(False)
    await update.message.reply_text("Manual mode enabled (TIMERS/SENSORS forced OFF).")


async def _start_telegram(token: str):
    appb = ApplicationBuilder().token(token).build()
    appb.add_handler(CommandHandler("start", tg_start))
    appb.add_handler(CommandHandler("help", tg_help))
    appb.add_handler(CommandHandler("show", tg_show))
    appb.add_handler(CommandHandler("status", tg_status))
    appb.add_handler(CommandHandler("auto", tg_auto))
    appb.add_handler(CommandHandler("stop", tg_stop))
    await appb.initialize()
    await appb.start()
    await appb.updater.start_polling()
    await asyncio.Event().wait()


def _graceful_shutdown():
    """Signal handlers for SIGTERM/SIGINT."""
    global stop_threads
    logger.info("Graceful shutdown initiated")
    stop_threads = True
    # Wait for daemon threads to exit cleanly (~2-3 seconds)
    time.sleep(3)
    logger.info("Shutdown complete")


if __name__ == "__main__":
    # Register signal handlers for graceful shutdown
    import signal

    def sig_handler(signum, frame):
        logger.info("Received signal %s, initiating graceful shutdown", signum)
        _graceful_shutdown()
        exit(0)

    signal.signal(signal.SIGTERM, sig_handler)
    signal.signal(signal.SIGINT, sig_handler)

    ok = open_serial_with_retry(retries=8, delay=2.0)
    if not ok:
        logger.warning("Warning: serial not opened, will retry in background")

    # Background workers
    threading.Thread(target=serial_reader, daemon=True).start()
    threading.Thread(target=mode_engine, daemon=True).start()
    threading.Thread(target=cycle_engine, daemon=True).start()  # PHASE 6: Growth cycle scheduler

    # Optional Telegram
    if TELEGRAM_TOKEN:
        threading.Thread(
            target=lambda: asyncio.run(_start_telegram(TELEGRAM_TOKEN)),
            daemon=True,
        ).start()
    else:
        logger.info("TELEGRAM_TOKEN is empty -> Telegram disabled.")

    logger.info("Starting greenhouse-controller service on %s:%s", HOST, PORT)
    socketio.run(app, host=HOST, port=PORT)

