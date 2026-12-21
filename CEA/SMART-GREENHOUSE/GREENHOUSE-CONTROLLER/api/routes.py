# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
api/routes.py
All REST API endpoints for automation, lighting, and growth cycles.
"""

from flask import request, jsonify, current_app
import logging
import datetime

from config import (
    logger, API_PREFIX, LIGHT_PLANKS_COUNT, LIGHT_MODES_COUNT,
    SPECTRUM_CHANNELS, PIN_MODES
)
from models import pin_states, cycle_state, latest_sensor_data, auto_mode
from models.automation import set_auto_mode
from models.light import apply_light_mode, apply_light_mode_all, set_all_lights_off
from models.cycle import _stage_index_for_elapsed_days
from models.serial_device import send_cmd
import models


def register_routes(app, socketio):
    """Register all API routes."""
    
    # ────────────────────────────────────────────────────────
    # STATE QUERIES
    # ────────────────────────────────────────────────────────
    
    @app.route("/get_states")
    def api_get_states():
        """Get current automation and pin states."""
        return jsonify({
            "auto_mode": models.auto_mode,
            "pin_states": pin_states,
            "sensor_data": latest_sensor_data
        })
    
    # ────────────────────────────────────────────────────────
    # AUTOMATION: ON/OFF/TIMER/SENSOR MODES
    # ────────────────────────────────────────────────────────
    
    @app.route("/auto", methods=["POST"])
    def api_auto():
        """Enable/disable automation."""
        data = request.get_json(silent=True) or {}
        state = str(data.get("state", "off")).lower()
        enabled = state in ("on", "true", "1", "enabled", "auto")
        set_auto_mode(enabled)
        socketio.emit("pin_states", pin_states, broadcast=True)
        return jsonify({"status": "ok", "auto_mode": models.auto_mode})
    
    @app.route("/mode/config", methods=["POST"])
    def api_mode_config():
        """
        Configure one mode pin (TIMER/SENSOR/ON/OFF).
        Payload: {index: 0..5, type: 'OFF'|'ON'|'TIMER'|'SENSOR', ...}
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
            return jsonify({
                "error": f"type must be one of: {', '.join(valid_types)}"
            }), 400
        
        cfg = pin_states["modes"][idx]
        cfg["mode_type"] = typ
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
                return jsonify({
                    "error": f"sensor must be one of: {', '.join(valid_sensors)}"
                }), 400
            
            try:
                min_val = float(sensor_cfg.get("min", -1e9))
                max_val = float(sensor_cfg.get("max", 1e9))
                if min_val > max_val:
                    return jsonify({"error": "sensor min must be <= max"}), 400
            except (ValueError, TypeError):
                return jsonify({"error": "sensor min/max must be numbers"}), 400
            
            cfg["sensor_cfg"] = {"sensor": sensor_name, "min": min_val, "max": max_val}
        
        # Direct ON/OFF control
        elif typ in ("ON", "OFF"):
            pin = PIN_MODES[int(idx)]
            cfg["state"] = (typ == "ON")
            send_cmd(f"PIN{pin}_{typ}")
        
        socketio.emit("pin_states", pin_states, broadcast=True)
        return jsonify({"status": "ok"})
    
    # ────────────────────────────────────────────────────────
    # MANUAL CONTROLS
    # ────────────────────────────────────────────────────────
    
    @app.route("/toggle", methods=["POST"])
    def api_toggle():
        """Toggle main switch."""
        data = request.get_json(silent=True) or {}
        state = str(data.get("state", "off")).lower()
        if state == "on":
            send_cmd("TOGGLE_ON")
            pin_states["toggle"] = True
        else:
            send_cmd("TOGGLE_OFF")
            pin_states["toggle"] = False
        socketio.emit("pin_states", pin_states, broadcast=True)
        return jsonify({"status": "ok"})
    
    @app.route("/button", methods=["POST"])
    def api_button():
        """Press button."""
        send_cmd("BUTTON")
        return jsonify({"status": "ok"})
    
    @app.route("/pump", methods=["POST"])
    def api_pump():
        """Control pump (start/stop/speed)."""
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
        socketio.emit("pin_states", pin_states, broadcast=True)
        return jsonify({"status": "ok"})
    
    @app.route("/thyristor", methods=["POST"])
    def api_thyristor():
        """Control thyristor (heating element)."""
        data = request.get_json(silent=True) or {}
        state = str(data.get("state", "off")).lower()
        if state == "on":
            send_cmd("THYRISTOR_ON")
            pin_states["thyristor"] = True
        else:
            send_cmd("THYRISTOR_OFF")
            pin_states["thyristor"] = False
        socketio.emit("pin_states", pin_states, broadcast=True)
        return jsonify({"status": "ok"})
    
    # ────────────────────────────────────────────────────────
    # LIGHTING CONTROL
    # ────────────────────────────────────────────────────────
    
    @app.route("/light_config", methods=["GET"])
    def api_light_config_get():
        """Get light configuration."""
        return jsonify({
            "plank_count": LIGHT_PLANKS_COUNT,
            "mode_count": LIGHT_MODES_COUNT,
            "channels": SPECTRUM_CHANNELS,
            "recipes": models.light_recipes,
            "active_light_mode": models.active_light_mode,
        })
    
    @app.route("/light_config", methods=["POST"])
    def api_light_config_post():
        """Update light recipes."""
        data = request.get_json(silent=True) or {}
        recipes = data.get("recipes")
        
        if not isinstance(recipes, dict):
            return jsonify({"error": "recipes must be an object"}), 400
        
        models.light_recipes = recipes
        if "active_light_mode" in data:
            try:
                models.active_light_mode = int(data.get("active_light_mode"))
            except Exception:
                pass
        
        return jsonify({"status": "ok"})
    
    @app.route("/light/apply", methods=["POST"])
    def api_light_apply_one():
        """Apply light mode to one plank."""
        data = request.get_json(silent=True) or {}
        plank_id = int(data.get("plankId", 0))
        mode_idx = int(data.get("modeIdx", 0))
        
        if not (0 <= plank_id < LIGHT_PLANKS_COUNT) or not (0 <= mode_idx < LIGHT_MODES_COUNT):
            return jsonify({"error": "out of range"}), 400
        
        apply_light_mode(plank_id, mode_idx)
        return jsonify({"status": "ok"})
    
    @app.route("/light/apply_all", methods=["POST"])
    def api_light_apply_all():
        """Apply light mode to all planks."""
        data = request.get_json(silent=True) or {}
        mode_idx = int(data.get("modeIdx", 0))
        if not (0 <= mode_idx < LIGHT_MODES_COUNT):
            return jsonify({"error": "out of range"}), 400
        
        apply_light_mode_all(mode_idx)
        return jsonify({"status": "ok"})
    
    @app.route("/light/off", methods=["POST"])
    def api_light_off():
        """Turn off all lights."""
        set_all_lights_off()
        return jsonify({"status": "ok"})
    
    # ────────────────────────────────────────────────────────
    # GROWTH CYCLE AUTOMATION
    # ────────────────────────────────────────────────────────
    
    @app.route("/cycle/status", methods=["GET"])
    def api_cycle_status():
        """Get growth cycle status."""
        now_ts = datetime.datetime.now().timestamp()
        elapsed_days = None
        current_stage_idx = None
        
        if cycle_state["running"] and cycle_state["cycle_start_ts"] is not None:
            elapsed_days = (now_ts - float(cycle_state["cycle_start_ts"])) / 86400.0
            current_stage_idx, _ = _stage_index_for_elapsed_days(elapsed_days)
        
        return jsonify({
            "running": cycle_state["running"],
            "lights_auto": cycle_state["lights_auto"],
            "cycle_start_ts": cycle_state["cycle_start_ts"],
            "elapsed_days": elapsed_days,
            "current_stage_idx": current_stage_idx,
            "last_stage_idx": cycle_state["last_stage_idx"],
        })
    
    @app.route("/cycle/config", methods=["POST"])
    def api_cycle_config():
        """Configure growth cycle stages."""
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
            normalized.append({
                "name": str(st.get("name", "Stage")),
                "duration_days": float(st.get("duration_days", 0) or 0),
                "light_mode": int(st.get("light_mode", 0) or 0),
                "on": str(st.get("on", "00:00")),
                "off": str(st.get("off", "00:00")),
            })
        
        cycle_state["stages"] = normalized
        
        # Start if cycle_start provided
        iso = data.get("cycleStartISO")
        if iso:
            try:
                dt = datetime.datetime.fromisoformat(iso)
                cycle_state["cycle_start_ts"] = dt.timestamp()
                cycle_state["running"] = True
            except Exception:
                return jsonify({"error": "bad cycleStartISO"}), 400
        
        return jsonify({"status": "ok", "stages": cycle_state["stages"]})
    
    @app.route("/cycle/start", methods=["POST"])
    def api_cycle_start():
        """Start growth cycle."""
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
        """Stop growth cycle."""
        cycle_state["running"] = False
        cycle_state["cycle_start_ts"] = None
        cycle_state["last_stage_idx"] = None
        cycle_state["last_photoperiod_on"] = None
        set_all_lights_off()
        return jsonify({"status": "ok"})
    
    @app.route("/cycle/lights_auto", methods=["POST"])
    def api_cycle_lights_auto():
        """Toggle automatic light control in cycle."""
        data = request.get_json(silent=True) or {}
        enabled = bool(data.get("enabled", True))
        cycle_state["lights_auto"] = enabled
        if not enabled:
            set_all_lights_off()
        return jsonify({
            "status": "ok",
            "lights_auto": cycle_state["lights_auto"]
        })
    
    # ────────────────────────────────────────────────────────
    # BIO-SYSTEM: MULTI-LAYER MANAGEMENT
    # ────────────────────────────────────────────────────────
    
    @app.route(f"{API_PREFIX}/bio/analyze", methods=["GET"])
    def api_bio_analyze():
        """
        Analyze current system state across all 6 layers.
        Returns: comprehensive bio-system analysis with limiting factors
        """
        bio = models._init_bio_system()
        
        # Get current cycle start timestamp (if running)
        cycle_start_ts = None
        if cycle_state["running"] and cycle_state["cycle_start_ts"]:
            cycle_start_ts = float(cycle_state["cycle_start_ts"])
        
        # Run full analysis
        analysis = bio.analyze(latest_sensor_data, cycle_start_ts)
        
        return jsonify(analysis)
    
    @app.route(f"{API_PREFIX}/bio/state", methods=["GET"])
    def api_bio_state():
        """Get current bio-system state (simplified)."""
        bio = models._init_bio_system()
        state = bio.get_state()
        return jsonify(state)
    
    @app.route(f"{API_PREFIX}/bio/layers", methods=["GET"])
    def api_bio_layers():
        """Get detailed layer status."""
        bio = models._init_bio_system()
        analysis = bio.analyze(latest_sensor_data)
        return jsonify(bio.layer_status if hasattr(bio, 'layer_status') else analysis.get('layer_status', {}))
    
    @app.route(f"{API_PREFIX}/bio/health", methods=["GET"])
    def api_bio_health():
        """Get system health score and status."""
        bio = models._init_bio_system()
        analysis = bio.analyze(latest_sensor_data)
        return jsonify({
            "health": analysis.get("system_health"),
            "current_state": analysis.get("current_state"),
            "limiting_factors": analysis.get("limiting_factors", []),
        })
    
    @app.route(f"{API_PREFIX}/bio/recommendation", methods=["GET"])
    def api_bio_recommendation():
        """Get current management recommendation."""
        bio = models._init_bio_system()
        analysis = bio.analyze(latest_sensor_data)
        return jsonify({
            "recommendation": analysis.get("recommendation"),
            "dominant_flow": analysis.get("dominant_flow"),
            "limiting_factors": analysis.get("limiting_factors", []),
        })
    
    @app.route(f"{API_PREFIX}/bio/log", methods=["GET"])
    def api_bio_log():
        """Get analysis history (last N entries)."""
        bio = models._init_bio_system()
        limit = int(request.args.get("limit", 20))
        limit = max(1, min(100, limit))
        
        return jsonify({
            "log": bio.analysis_log[-limit:],
            "total_entries": len(bio.analysis_log),
        })
    
    @app.route(f"{API_PREFIX}/bio/reset", methods=["POST"])
    def api_bio_reset():
        """Reset bio-system analysis log."""
        bio = models._init_bio_system()
        bio.analysis_log = []
        bio.time_state.state_history = []
        return jsonify({"status": "ok", "message": "Bio-system analysis log cleared"})
