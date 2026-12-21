# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python
"""
Golden Greens Crop® IoT Controller v2.0
Modularized Flask + Socket.IO application.

Architecture:
  - config.py: Configuration & constants
  - models/: Global state, sensor data, automation logic
  - drivers/: Daemon threads (serial_reader, mode_engine, cycle_engine)
  - api/: REST endpoints and WebSocket handlers
  - integrations/: External services (Telegram, etc.)

Thread safety: 3 daemon threads + Flask/SocketIO
All state coordination via atomic operations and mutexes.
"""

import os
import sys
import signal
import threading
import time
import logging

# ════════════════════════════════════════════════════════════════
# IMPORTS
# ════════════════════════════════════════════════════════════════

import eventlet
eventlet.monkey_patch()

from flask import render_template
from config import logger, HOST, PORT, CYCLE_ENGINE_ENABLED
from api import app, socketio
from api.routes import register_routes
from models.serial_device import open_serial_with_retry, close_serial
from drivers import serial_reader
from drivers.mode_engine import mode_engine
from drivers.cycle_engine import cycle_engine
import models


# ════════════════════════════════════════════════════════════════
# SIGNAL HANDLERS & SHUTDOWN
# ════════════════════════════════════════════════════════════════

def _graceful_shutdown():
    """
    Graceful shutdown: set stop flag, wait for threads to exit.
    Called by signal handlers.
    """
    logger.info("Graceful shutdown initiated...")
    models.stop_threads = True
    time.sleep(3.0)  # Wait for daemon threads to exit
    
    close_serial()
    logger.info("Graceful shutdown complete")


def sig_handler(signum, frame):
    """Signal handler for SIGTERM/SIGINT."""
    logger.warning(f"Received signal {signum}, shutting down...")
    _graceful_shutdown()
    sys.exit(0)


# ════════════════════════════════════════════════════════════════
# DAEMON THREAD STARTUP
# ════════════════════════════════════════════════════════════════

def start_daemon_threads():
    """Start all daemon threads."""
    
    # Serial reader thread
    reader_thread = threading.Thread(target=serial_reader, daemon=True)
    reader_thread.start()
    logger.info("Serial reader thread started")
    
    # Mode engine thread (automation: TIMER/SENSOR)
    mode_thread = threading.Thread(target=mode_engine, args=(socketio,), daemon=True)
    mode_thread.start()
    logger.info("Mode engine thread started")
    
    # Cycle engine thread (growth cycle automation)
    if CYCLE_ENGINE_ENABLED:
        cycle_thread = threading.Thread(target=cycle_engine, daemon=True)
        cycle_thread.start()
        logger.info("Cycle engine thread started")


# ════════════════════════════════════════════════════════════════
# APPLICATION SETUP
# ════════════════════════════════════════════════════════════════

def setup_app():
    """Initialize application."""
    
    # Register routes
    register_routes(app, socketio)
    
    # Register signal handlers
    signal.signal(signal.SIGTERM, sig_handler)
    signal.signal(signal.SIGINT, sig_handler)
    
    # Open serial connection
    if not open_serial_with_retry():
        logger.warning("Arduino not found, continuing without hardware...")
    
    # Start daemon threads
    start_daemon_threads()
    
    logger.info("✓ Application initialized successfully")


# ════════════════════════════════════════════════════════════════
# ENTRY POINT
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    setup_app()
    
    logger.info(f"Starting Flask server on {HOST}:{PORT}")
    logger.info("Press CTRL+C to shutdown")
    
    socketio.run(
        app,
        host=HOST,
        port=PORT,
        debug=False,
        allow_unsafe_werkzeug=True,
    )
