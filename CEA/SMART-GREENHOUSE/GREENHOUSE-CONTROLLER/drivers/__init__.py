# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
drivers/__init__.py
Daemon thread management module.
"""

import time
import csv
import logging
import traceback
import threading

from config import SERIAL_READER_SLEEP_S, logger
from models import latest_sensor_data, ser_lock
import models


def serial_reader():
    """
    THREAD-SAFE: Serial data reader daemon thread.
    
    Responsibilities:
      1. Reads CSV line from Arduino (24 fields)
      2. Parses sensor data
      3. Atomically updates latest_sensor_data dict
    
    Thread safety:
      - Reads: ser (protected by ser_lock)
      - Writes: latest_sensor_data (atomic dict assignment)
      - Frequency: ~2.5 Hz (SERIAL_READER_SLEEP_S = 0.4s)
    
    Arduino CSV format:
      t1, h1, vpd1, w1, t2, h2, vpd2, w2, w_avg,
      ph_raw_adc, ph_voltage, ph_comp,
      tds_raw_adc, tds_voltage, ec_uS_cm, tds_ppm,
      gas_adc, gas_voltage,
      floatTrig, pump_running, pump_speed, thyristor, toggle_state, active_mode_idx
    """
    csv_fields = [
        "t1", "h1", "vpd1", "w1", "t2", "h2", "vpd2", "w2", "w_avg",
        "ph_raw_adc", "ph_voltage", "ph_comp",
        "tds_raw_adc", "tds_voltage", "ec_uS_cm", "tds_ppm",
        "gas_adc", "gas_voltage",
        "floatTrig", "pump_running", "pump_speed", "thyristor", "toggle_state", "active_mode_idx"
    ]
    
    while not models.stop_threads:
        try:
            with ser_lock:
                if not models.ser or not models.ser.is_open:
                    time.sleep(1.0)
                    continue
                
                line = models.ser.readline().decode("utf-8").strip()
            
            if not line:
                time.sleep(SERIAL_READER_SLEEP_S)
                continue
            
            # Parse CSV
            values = line.split(",")
            if len(values) < len(csv_fields):
                logger.debug(f"Incomplete CSV line: {line}")
                time.sleep(SERIAL_READER_SLEEP_S)
                continue
            
            # Atomic write to latest_sensor_data
            new_data = {}
            for field, value in zip(csv_fields, values):
                try:
                    new_data[field] = float(value.strip())
                except ValueError:
                    new_data[field] = 0.0
            
            latest_sensor_data.clear()
            latest_sensor_data.update(new_data)
            logger.debug(f"Sensor data updated: {len(new_data)} fields")
        
        except Exception as e:
            logger.warning(f"Serial reader error: {e}")
            traceback.print_exc()
        
        time.sleep(SERIAL_READER_SLEEP_S)
