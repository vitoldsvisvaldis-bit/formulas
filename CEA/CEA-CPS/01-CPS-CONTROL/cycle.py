// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/cycle.py
Growth cycle automation: photoperiod and stage management.
"""

import datetime
import logging

from config import logger
from models import cycle_state
from models.light import apply_light_mode_all, set_all_lights_off


def _parse_hhmm(s: str) -> datetime.time:
    """Parse HH:MM time string."""
    s = (s or "").strip()
    hh, mm = s.split(":")
    return datetime.time(int(hh), int(mm))


def _in_photoperiod(now_dt: datetime.datetime, on_hhmm: str, off_hhmm: str) -> bool:
    """
    Check if current time is within photoperiod window.
    Handles windows that cross midnight.
    """
    on_t = _parse_hhmm(on_hhmm)
    off_t = _parse_hhmm(off_hhmm)
    now_t = now_dt.time()

    if on_t <= off_t:
        # Window does not cross midnight
        return on_t <= now_t <= off_t
    else:
        # Window crosses midnight
        return now_t >= on_t or now_t <= off_t


def _stage_index_for_elapsed_days(elapsed_days: float):
    """
    Determine current growth stage based on elapsed days.
    Returns: (stage_idx, stage_dict) or (None, None) if no stages
    """
    if not cycle_state["stages"]:
        return None, None
    
    remaining = elapsed_days
    for idx, st in enumerate(cycle_state["stages"]):
        dur = float(st.get("duration_days", 0) or 0)
        if dur <= 0:
            continue
        if remaining < dur:
            return idx, st
        remaining -= dur
    
    # After last stage
    return len(cycle_state["stages"]) - 1, cycle_state["stages"][-1]


def evaluate_cycle():
    """
    Evaluate current cycle state and apply light modes.
    Called by cycle_engine daemon thread.
    Returns: True if state changed, False otherwise
    """
    if not cycle_state["running"] or cycle_state["cycle_start_ts"] is None:
        return False

    now_dt = datetime.datetime.now()
    now_ts = now_dt.timestamp()
    elapsed_days = (now_ts - float(cycle_state["cycle_start_ts"])) / 86400.0

    stage_idx, stage = _stage_index_for_elapsed_days(elapsed_days)
    if stage_idx is None:
        return False

    light_mode = int(stage.get("light_mode", 0) or 0)
    on_hhmm = stage.get("on", "00:00")
    off_hhmm = stage.get("off", "00:00")

    photoperiod_on = _in_photoperiod(now_dt, on_hhmm, off_hhmm)

    # Check if state changed
    changed = (
        (stage_idx != cycle_state["last_stage_idx"]) or
        (photoperiod_on != cycle_state["last_photoperiod_on"])
    )

    if changed:
        if photoperiod_on and cycle_state["lights_auto"]:
            apply_light_mode_all(light_mode)
            logger.info(f"Growth cycle: stage {stage_idx}, lights ON (mode {light_mode})")
        else:
            set_all_lights_off()
            logger.info(f"Growth cycle: stage {stage_idx}, lights OFF")

        cycle_state["last_stage_idx"] = stage_idx
        cycle_state["last_photoperiod_on"] = photoperiod_on

    return changed
