# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
api/crop_steering_routes.py
Crop Steering control endpoints for the Flask API.

Integrates CropSteeringEngine and ControlSystem into REST API.
"""

from flask import request, jsonify
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# These will be imported from main app
crop_steering_engine = None
control_system = None
socketio = None


def register_crop_steering_routes(app, cs_engine, ctrl_system, sio):
    """
    Register Crop Steering endpoints to Flask app.
    
    Args:
        app: Flask application
        cs_engine: CropSteeringEngine instance
        ctrl_system: ControlSystem instance
        sio: Flask-SocketIO instance
    """
    global crop_steering_engine, control_system, socketio
    crop_steering_engine = cs_engine
    control_system = ctrl_system
    socketio = sio
    
    # ════════════════════════════════════════════════════════════════
    # CROP STEERING LIFECYCLE
    # ════════════════════════════════════════════════════════════════
    
    @app.route("/api/v1/crop_steering/start", methods=["POST"])
    def api_crop_steering_start():
        """
        Start a new growth cycle.
        
        Returns:
            {
                "status": "ok",
                "phase": "INIT",
                "day_in_phase": 0,
                "total_days": 0,
                "timestamp": ISO8601
            }
        """
        try:
            state = crop_steering_engine.start_cycle()
            
            socketio.emit("crop_steering_state", {
                "phase": state.phase.value,
                "day_in_phase": state.day_in_phase,
                "total_days": state.total_days,
                "timestamp": datetime.now().isoformat()
            }, broadcast=True)
            
            logger.info("Growth cycle started: %s", state.phase.value)
            
            return jsonify({
                "status": "ok",
                "phase": state.phase.value,
                "day_in_phase": state.day_in_phase,
                "total_days": state.total_days,
                "timestamp": datetime.now().isoformat()
            })
        except Exception as e:
            logger.error("Failed to start cycle: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    @app.route("/api/v1/crop_steering/status", methods=["GET"])
    def api_crop_steering_status():
        """
        Get current crop state.
        
        Returns: Full CropState as JSON
        """
        try:
            state_dict = crop_steering_engine.get_state_dict()
            
            return jsonify({
                "status": "ok",
                "data": state_dict,
                "timestamp": datetime.now().isoformat()
            })
        except Exception as e:
            logger.error("Failed to get status: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    @app.route("/api/v1/crop_steering/update", methods=["POST"])
    def api_crop_steering_update():
        """
        Update crop state with current sensor data.
        
        Request body:
        {
            "sensor_data": {
                "ppfd": 750,
                "vpd": 1.1,
                "vwc": 62,
                "ec": 1.35,
                "ph": 6.05,
                "temperature": 22.5,
                ...
            },
            "elapsed_seconds": 60  (optional)
        }
        """
        try:
            data = request.get_json(silent=True) or {}
            sensor_data = data.get("sensor_data", {})
            elapsed_seconds = data.get("elapsed_seconds")
            
            # Update engine
            state = crop_steering_engine.update(sensor_data, elapsed_seconds)
            
            # Broadcast state change
            socketio.emit("crop_steering_state", {
                "phase": state.phase.value,
                "day_in_phase": state.day_in_phase,
                "total_days": state.total_days,
                "alerts": state.alerts,
                "timestamp": datetime.now().isoformat()
            }, broadcast=True)
            
            return jsonify({
                "status": "ok",
                "phase": state.phase.value,
                "alerts_count": len(state.alerts)
            })
        except Exception as e:
            logger.error("Failed to update: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    # ════════════════════════════════════════════════════════════════
    # CONTROL ALGORITHMS
    # ════════════════════════════════════════════════════════════════
    
    @app.route("/api/v1/control_command", methods=["GET"])
    def api_control_command():
        """
        Get current control command (all 4 streams).
        
        Returns:
        {
            "light": {PPFD, spectrum},
            "water": {VWC, VPD, EC, pH, irrigation},
            "nutrients": {N, P, K, Ca, Mg, dosing},
            "signals": {aux, ck, ga, aba, stress}
        }
        """
        try:
            crop_state = crop_steering_engine.get_state_dict()
            command = control_system.compute_commands(
                crop_state,
                crop_steering_engine.crop_state.metrics
            )
            
            return jsonify({
                "status": "ok",
                "timestamp": command.timestamp,
                "phase": command.phase,
                "day": command.day,
                "light": {
                    "ppfd": command.light.ppfd,
                    "spectrum_blue": command.light.spectrum_blue,
                    "spectrum_red": command.light.spectrum_red,
                    "spectrum_far_red": command.light.spectrum_far_red,
                    "photoperiod": command.light.photoperiod
                },
                "water": {
                    "vwc_target": command.water.vwc_target,
                    "vpd_day": command.water.vpd_day,
                    "vpd_night": command.water.vpd_night,
                    "ec_target": command.water.ec_target,
                    "ph_target": command.water.ph_target,
                    "irrigation_demand": command.water.irrigation_demand
                },
                "nutrients": {
                    "n_ppm": command.nutrients.n_ppm,
                    "p_ppm": command.nutrients.p_ppm,
                    "k_ppm": command.nutrients.k_ppm,
                    "ca_ppm": command.nutrients.ca_ppm,
                    "mg_ppm": command.nutrients.mg_ppm,
                    "fe_ppm": command.nutrients.fe_ppm,
                    "dosing_rate_ml_min": command.nutrients.dosing_rate_ml_min
                },
                "signals": {
                    "aux_bias": command.signals.aux_bias,
                    "ck_bias": command.signals.ck_bias,
                    "ga_bias": command.signals.ga_bias,
                    "aba_bias": command.signals.aba_bias,
                    "stress_level": command.signals.stress_level,
                    "stress_hormone_boost": command.signals.stress_hormone_boost,
                    "growth_hormone_ratio": command.signals.growth_hormone_ratio
                }
            })
        except Exception as e:
            logger.error("Failed to compute command: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    # ════════════════════════════════════════════════════════════════
    # OPERATOR OVERRIDES
    # ════════════════════════════════════════════════════════════════
    
    @app.route("/api/v1/crop_steering/override", methods=["POST"])
    def api_crop_steering_override():
        """
        Apply manual operator override.
        
        Request body:
        {
            "override_key": "quality_boost",
            "value": 1.0
        }
        
        Available overrides vary by phase:
        - TRANSITION: hold_vegetative, force_flowering, stabilize_vpd
        - BULKING: quality_boost, yield_boost, extend_bulking
        - RIPENING: speed_ripening, extend_ripening
        - STABILIZATION: harvest_now
        """
        try:
            data = request.get_json(silent=True) or {}
            override_key = data.get("override_key", "").lower()
            value = data.get("value", 1.0)
            
            if not override_key:
                return jsonify({"error": "override_key required"}), 400
            
            crop_steering_engine.apply_override(override_key, value)
            
            socketio.emit("override_applied", {
                "override_key": override_key,
                "value": value,
                "phase": crop_steering_engine.crop_state.phase.value,
                "timestamp": datetime.now().isoformat()
            }, broadcast=True)
            
            return jsonify({
                "status": "ok",
                "override": override_key,
                "value": value,
                "phase": crop_steering_engine.crop_state.phase.value
            })
        except Exception as e:
            logger.error("Failed to apply override: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    # ════════════════════════════════════════════════════════════════
    # METRICS & ALERTS
    # ════════════════════════════════════════════════════════════════
    
    @app.route("/api/v1/crop_steering/alerts", methods=["GET"])
    def api_crop_steering_alerts():
        """
        Get current alerts for this phase.
        
        Returns:
        {
            "alerts": [
                {
                    "metric": "vpd",
                    "level": "WARNING|CRITICAL",
                    "value": 1.1,
                    "description": "VPD slightly high"
                }
            ]
        }
        """
        try:
            state = crop_steering_engine.crop_state
            
            return jsonify({
                "status": "ok",
                "phase": state.phase.value,
                "alerts": state.alerts,
                "alert_count": len(state.alerts),
                "critical_count": len([a for a in state.alerts if a["level"] == "CRITICAL"])
            })
        except Exception as e:
            logger.error("Failed to get alerts: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    @app.route("/api/v1/crop_steering/phase_history", methods=["GET"])
    def api_crop_steering_phase_history():
        """
        Get phase transition history.
        
        Returns:
        {
            "history": [
                {
                    "from_phase": "INIT",
                    "to_phase": "VEGETATIVE",
                    "day": 5,
                    "timestamp": ISO8601
                }
            ]
        }
        """
        try:
            state = crop_steering_engine.crop_state
            
            return jsonify({
                "status": "ok",
                "total_transitions": len(state.phase_history),
                "history": state.phase_history
            })
        except Exception as e:
            logger.error("Failed to get history: %s", str(e))
            return jsonify({"error": str(e)}), 500
    
    # ════════════════════════════════════════════════════════════════
    # CONFIGURATION
    # ════════════════════════════════════════════════════════════════
    
    @app.route("/api/v1/crop_steering/phases", methods=["GET"])
    def api_crop_steering_phases():
        """
        Get available phases and their configurations.
        
        Returns:
        {
            "phases": {
                "INIT": {config},
                "VEGETATIVE": {config},
                ...
            }
        }
        """
        try:
            phases_info = {}
            for phase, phase_cfg in crop_steering_engine.phases.items():
                phases_info[phase.value] = {
                    "min_days": phase_cfg.min_days,
                    "max_days": phase_cfg.max_days,
                    "auto_advance": phase_cfg.auto_advance,
                    "metric_limits": {
                        name: {
                            "unit": limit.unit,
                            "low_critical": limit.low_critical,
                            "low_warning": limit.low_warning,
                            "high_warning": limit.high_warning,
                            "high_critical": limit.high_critical
                        }
                        for name, limit in phase_cfg.metric_limits.items()
                    }
                }
            
            return jsonify({
                "status": "ok",
                "phases": phases_info
            })
        except Exception as e:
            logger.error("Failed to get phases: %s", str(e))
            return jsonify({"error": str(e)}), 500


# WebSocket events for real-time updates

def register_crop_steering_events(socketio, cs_engine):
    """
    Register Socket.IO events for Crop Steering real-time updates.
    
    Args:
        socketio: Flask-SocketIO instance
        cs_engine: CropSteeringEngine instance
    """
    
    @socketio.on("crop_steering_subscribe")
    def on_subscribe(data):
        """Client subscribes to crop steering updates"""
        logger.info("Client subscribed to crop steering updates")
        
        # Send initial state
        state_dict = cs_engine.get_state_dict()
        socketio.emit("crop_steering_state", {
            "phase": state_dict["phase"],
            "day_in_phase": state_dict["day_in_phase"],
            "total_days": state_dict["total_days"],
            "alerts": state_dict["alerts"]
        })
    
    @socketio.on("crop_steering_unsubscribe")
    def on_unsubscribe(data):
        """Client unsubscribes from updates"""
        logger.info("Client unsubscribed from crop steering updates")
