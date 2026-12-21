# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
api/__init__.py
API route registration and error handling.
"""

from flask import Flask, jsonify, request
from flask_socketio import SocketIO
import logging

from config import logger, HOST, PORT, API_PREFIX, LOG_LEVEL

# Create Flask app
app = Flask(__name__, template_folder="templates")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

logger = logging.getLogger("greenhouse-controller")


@app.before_request
def log_incoming_request():
    """Log all incoming HTTP requests."""
    logger.info(f"HTTP {request.method} {request.path}")


@app.errorhandler(Exception)
def handle_unhandled_exception(error):
    """Global exception handler."""
    logger.exception(f"Unhandled exception while handling {request.path}")
    
    if request.path.startswith(API_PREFIX) or request.path.startswith("/api/"):
        return jsonify({
            "error": "internal_server_error",
            "message": str(error)
        }), 500
    
    return jsonify({
        "error": "internal_server_error",
        "message": "An unexpected error occurred."
    }), 500


@app.route("/")
def index():
    """Serve main HTML page."""
    from flask import render_template
    return render_template("index.html")


@app.route("/health")
@app.route(f"{API_PREFIX}/health")
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "service": "greenhouse-controller",
        "version": "2.0.0"
    })


@app.route(f"{API_PREFIX}/info")
def api_info():
    """Service information endpoint."""
    return jsonify({
        "service": "greenhouse-controller",
        "version": "2.0.0",
        "status": "ok"
    })
