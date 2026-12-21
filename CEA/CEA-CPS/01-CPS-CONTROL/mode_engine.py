// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
drivers/mode_engine.py
Automation engine daemon thread for TIMER/SENSOR modes.
"""

import time
import logging
import traceback

from config import MODE_ENGINE_SLEEP_S, PIN_MODES, logger
from models import pin_states, auto_mode
from models.automation import evaluate_mode
from models.serial_device import send_cmd
import models


def mode_engine(socketio):
    """
    THREAD-SAFE: Automation engine daemon thread.
    
    Responsibilities:
      1. Evaluates TIMER/SENSOR conditions per mode
      2. Generates ON/OFF commands to Arduino
      3. Broadcasts pin_states via Socket.IO
    
    Thread safety:
      - Reads: auto_mode (atomic bool), latest_sensor_data (atomic dict read)
      - Writes: pin_states["modes"] (exclusive writer)
      - Frequency: ~4 Hz (MODE_ENGINE_SLEEP_S = 0.25s)
    
    Integration:
      - Input: Flask API updates pin_states["modes"] config
      - Output: Socket.IO broadcasts pin_states updates
      - Control: send_cmd() manages hardware
    """
    while not models.stop_threads:
        try:
            now_ms = int(time.time() * 1000)
            pin_states["auto_mode"] = models.auto_mode

            for idx, cfg in list(pin_states["modes"].items()):
                typ = str(cfg.get("mode_type", "OFF")).upper()
                pin = PIN_MODES[int(idx)]
                
                desired = evaluate_mode(int(idx), cfg, now_ms)
                
                # Apply state change if needed
                if desired != bool(cfg.get("state", False)):
                    cfg["state"] = desired
                    send_cmd(f"PIN{pin}_{'ON' if desired else 'OFF'}")
                    logger.debug(f"Mode {idx}: PIN{pin} {'ON' if desired else 'OFF'}")
            
            # Broadcast to all WebSocket clients
            socketio.emit("pin_states", pin_states, broadcast=True)
        
        except Exception as e:
            logger.error(f"Mode engine error: {e}")
            traceback.print_exc()
        
        time.sleep(MODE_ENGINE_SLEEP_S)
