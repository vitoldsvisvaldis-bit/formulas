# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/__init__.py
Shared global state and constants for daemon coordination.
"""

import threading
from config import PIN_MODES

# ────────────────────────────────────────────────────────
# GLOBAL MUTABLE STATE (Thread-safe coordination)
# ────────────────────────────────────────────────────────

# 1. SENSOR DATA
# THREAD-SAFE: Written by serial_reader(), read by mode_engine() + Flask
# No lock needed (dict assignment is atomic in CPython GIL)
latest_sensor_data = {}

# 2. AUTOMATION STATE MACHINE
# THREAD-SAFE: Modified by set_auto_mode() via mode_engine()
# mode_engine() is exclusive writer, Flask only updates flags
pin_states = {
    "auto_mode": False,
    "toggle": False,
    "pump": {"running": False, "speed": 128},
    "thyristor": False,
    "modes": {
        str(i): {
            "mode_type": "OFF",  # OFF | ON | TIMER | SENSOR
            "state": False,
            "sensor_cfg": None,
            "_timer_ms": 0,
            "_active": False,
            "_until_ms": 0,
        }
        for i in range(6)
    },
}

# 3. GROWTH CYCLE AUTOMATION
# THREAD-SAFE: cycle_engine() reads schedule, applies light modes
cycle_state = {
    "running": False,
    "lights_auto": True,
    "cycle_start_ts": None,
    "stages": [],
    "last_stage_idx": None,
    "last_photoperiod_on": None,
}

# 4. LIGHT RECIPES & ACTIVE MODE
# THREAD-SAFE: Updates from Flask API (light config)
light_recipes = {}  # Populated by _default_light_recipes()
active_light_mode = 0

# 5. SERIAL COMMUNICATION (Protected by mutex)
# THREAD-SAFE: ser_lock protects all ser.read/write operations
ser = None
ser_lock = threading.Lock()

# 6. SHUTDOWN SIGNALING
# THREAD-SAFE: Atomic boolean flag, checked by all daemon threads
stop_threads = False

# 7. AUTOMATION ENABLED FLAG
# THREAD-SAFE: Simple boolean, updated by set_auto_mode()
auto_mode = False

# 8. BIO-SYSTEM MODEL (Multi-layer control system)
# THREAD-SAFE: Read by multiple threads, writes only by analysis engine
# Imports at runtime to avoid circular dependencies
bio_system = None

def _init_bio_system():
    """Lazy initialization of bio_system to avoid circular imports."""
    global bio_system
    if bio_system is None:
        from models.bio_system import BioSystem
        bio_system = BioSystem()
    return bio_system
