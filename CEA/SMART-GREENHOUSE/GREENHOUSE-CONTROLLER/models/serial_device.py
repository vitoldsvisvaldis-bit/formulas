# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/serial_device.py
Serial communication with Arduino.
"""

import time
import logging
import serial
import serial.tools.list_ports
import traceback

from config import SERIAL_BAUD, SERIAL_TIMEOUT, logger
from models import ser_lock
import models

def find_arduino_port():
    """Detect Arduino USB port from available serial ports."""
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
    """
    Attempt to open serial port with retries.
    THREAD-SAFE: Protected by ser_lock.
    """
    for attempt in range(retries):
        port = find_arduino_port()
        if not port:
            logger.warning(f"Arduino port not found (attempt {attempt+1}/{retries})")
            time.sleep(delay)
            continue
        try:
            with ser_lock:
                models.ser = serial.Serial(port, SERIAL_BAUD, timeout=SERIAL_TIMEOUT)
            logger.info(f"Serial opened: {port} @ {SERIAL_BAUD} baud")
            return True
        except Exception as e:
            logger.warning(f"Open serial failed (attempt {attempt+1}/{retries}): {e}")
            time.sleep(delay)
    logger.error(f"Failed to open serial after {retries} retries")
    return False


def send_cmd(cmd: str):
    """
    Send command to Arduino via serial.
    THREAD-SAFE: Protected by ser_lock mutex.
    Used by: Flask API routes, mode_engine(), cycle_engine()
    """
    with ser_lock:
        try:
            if models.ser and models.ser.is_open:
                if not cmd.endswith("\n"):
                    cmd += "\n"
                models.ser.write(cmd.encode("utf-8"))
                models.ser.flush()
                logger.debug(f"Sent: {cmd.strip()}")
        except Exception as e:
            logger.error(f"Serial write failed: {e}")
            traceback.print_exc()


def close_serial():
    """Close serial connection gracefully."""
    with ser_lock:
        try:
            if models.ser and models.ser.is_open:
                models.ser.close()
                logger.info("Serial closed")
        except Exception as e:
            logger.warning(f"Close serial failed: {e}")
