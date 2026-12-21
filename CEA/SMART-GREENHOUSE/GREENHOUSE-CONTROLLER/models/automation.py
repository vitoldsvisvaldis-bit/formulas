# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/automation.py
Automation engine logic: TIMER and SENSOR modes.
"""

from config import PIN_MODES, logger
from models import pin_states, latest_sensor_data
from models.serial_device import send_cmd
import models


def _sensor_value_for(sensor_name: str):
    """
    THREAD-SAFE: Reads from latest_sensor_data dict (atomic read in CPython).
    Maps UI/CFG sensor names to Arduino-generated values.
    """
    if not sensor_name:
        return None

    sensor_name = str(sensor_name)
    mapping = {
        "pH": "ph_comp",
        "TDS": "tds_ppm",
        "temp": "w_avg",
        "h1": "h1",
        "h2": "h2",
        "vpd1": "vpd1",
        "vpd2": "vpd2",
        "gas": "gas_voltage",
        "gas_voltage": "gas_voltage",
        "float_trig": "float_trig",
        "float": "float_trig",
    }
    
    key = mapping.get(sensor_name)
    if key:
        return latest_sensor_data.get(key)
    return None


def set_auto_mode(enabled: bool):
    """
    THREAD-SAFE: Stop/start TIMER/SENSOR automation.
    
    Semantics:
      - auto_mode=True: TIMER/SENSOR modes can affect outputs
      - auto_mode=False: TIMER/SENSOR outputs forced OFF, manual ON/OFF remains
    
    Thread pattern: Flask API calls this -> mode_engine() checks flag and applies
    """
    models.auto_mode = bool(enabled)
    pin_states["auto_mode"] = models.auto_mode

    if not models.auto_mode:
        # Immediately force off TIMER/SENSOR outputs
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
        logger.info("Automation disabled - all TIMER/SENSOR outputs forced OFF")


def evaluate_mode(idx: int, cfg: dict, now_ms: int) -> bool:
    """
    Evaluate automation mode logic for one pin.
    Returns: desired ON/OFF state (True=ON, False=OFF)
    """
    typ = str(cfg.get("mode_type", "OFF")).upper()
    
    if typ == "ON":
        return True
    
    elif typ == "OFF":
        return False
    
    elif typ == "TIMER":
        if not models.auto_mode:
            cfg["_active"] = False
            cfg["_timer_ms"] = 0
            cfg["_until_ms"] = 0
            return False
        
        timer_ms = int(cfg.get("_timer_ms", 0) or 0)
        if timer_ms > 0 and not cfg.get("_active", False):
            cfg["_active"] = True
            cfg["_until_ms"] = now_ms + timer_ms
        
        if cfg.get("_active", False):
            if now_ms < int(cfg.get("_until_ms", 0) or 0):
                return True
            else:
                cfg["_active"] = False
                cfg["_timer_ms"] = 0
                cfg["_until_ms"] = 0
                return False
        return False
    
    elif typ == "SENSOR":
        if not models.auto_mode:
            cfg["_active"] = False
            cfg["_timer_ms"] = 0
            cfg["_until_ms"] = 0
            return False
        
        sensor_cfg = cfg.get("sensor_cfg") or {}
        sensor = sensor_cfg.get("sensor")
        val = _sensor_value_for(sensor)
        
        if val is None:
            return False
        
        try:
            minv = float(sensor_cfg.get("min", -1e9))
            maxv = float(sensor_cfg.get("max", 1e9))
        except (ValueError, TypeError):
            minv, maxv = -1e9, 1e9
        
        return (val >= minv and val <= maxv)
    
    return False
