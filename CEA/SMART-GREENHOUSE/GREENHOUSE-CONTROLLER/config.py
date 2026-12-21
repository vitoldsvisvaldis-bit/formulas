# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Configuration module for Golden Greens Crop IoT Controller.
Loads environment variables and defines system constants.
"""

import os
import logging

# ────────────────────────────────────────────────────────
# SERIAL COMMUNICATION
# ────────────────────────────────────────────────────────
SERIAL_BAUD = int(os.environ.get("SERIAL_BAUD", "115200"))
SERIAL_TIMEOUT = float(os.environ.get("SERIAL_TIMEOUT", "0.1"))

# ────────────────────────────────────────────────────────
# FLASK & API
# ────────────────────────────────────────────────────────
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "5000"))
API_PREFIX = "/api/v1"

# ────────────────────────────────────────────────────────
# LOGGING
# ────────────────────────────────────────────────────────
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("greenhouse-controller")

# ────────────────────────────────────────────────────────
# TELEGRAM
# ────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")

# ────────────────────────────────────────────────────────
# AUTOMATION ENGINE
# ────────────────────────────────────────────────────────
MODE_ENGINE_SLEEP_S = float(os.environ.get("MODE_ENGINE_SLEEP_S", "0.25"))
CYCLE_ENGINE_SLEEP_S = 2.0
SERIAL_READER_SLEEP_S = 0.4

# ────────────────────────────────────────────────────────
# ARDUINO HARDWARE
# ────────────────────────────────────────────────────────
PIN_MODES = [8, 9, 10, 11, 12, 13]  # Mode control pins D8..D13

# ────────────────────────────────────────────────────────
# LIGHT SYSTEM
# ────────────────────────────────────────────────────────
SPECTRUM_CHANNELS = ["UV", "cldW", "HW", "R", "FR", "BtmB", "BtmS"]
LIGHT_LEVELS = ["off", "min", "min-mid", "mid", "mid-max", "max"]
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

# ────────────────────────────────────────────────────────
# GROWTH CYCLE
# ────────────────────────────────────────────────────────
CYCLE_ENGINE_ENABLED = True
