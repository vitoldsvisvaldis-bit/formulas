# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/light.py
Light spectrum control and recipes.
"""

from config import (
    SPECTRUM_CHANNELS, 
    LIGHT_LEVELS, 
    LIGHT_LEVEL_TO_PWM,
    LIGHT_PLANKS_COUNT,
    LIGHT_MODES_COUNT,
    logger
)
from models.serial_device import send_cmd
import models


def _default_light_recipes():
    """
    Initialize default light recipes for all planks and modes.
    Each mode sets PWM levels for spectrum channels.
    """
    default_mode = {ch: "off" for ch in SPECTRUM_CHANNELS}
    default_mode["R"] = "mid"
    default_mode["FR"] = "min-mid"
    default_mode["cldW"] = "min-mid"
    default_mode["HW"] = "min"
    default_mode["UV"] = "off"
    default_mode["BtmB"] = "min-mid"
    default_mode["BtmS"] = "min"

    recipes = {}
    for plank in range(LIGHT_PLANKS_COUNT):
        recipes[str(plank)] = {}
        for mode in range(LIGHT_MODES_COUNT):
            m = dict(default_mode)
            # Vary by mode: stronger from min->max
            if mode == 0:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "off", "min", "min", "off"
            elif mode == 1:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "min", "min-mid", "min-mid", "min"
            elif mode == 2:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "min-mid", "mid", "mid", "min-mid"
            elif mode == 3:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "mid", "mid", "mid-max", "mid"
            elif mode == 4:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "mid-max", "mid-max", "mid-max", "mid-max"
            elif mode == 5:
                m["R"], m["cldW"], m["BtmB"], m["BtmS"] = "max", "max", "max", "mid-max"

            recipes[str(plank)][str(mode)] = m
    return recipes


# Initialize default recipes
models.light_recipes = _default_light_recipes()


def _light_recipe_to_pwm(plank_id: str, mode_idx: int):
    """
    Convert light recipe to PWM values.
    Returns: [UV, cldW, HW, R, FR, BtmB, BtmS] as PWM 0..255
    """
    plank_key = str(plank_id)
    mode_key = str(mode_idx)

    mode = models.light_recipes.get(plank_key, {}).get(mode_key, {})
    pwm = []
    for ch in SPECTRUM_CHANNELS:
        level = mode.get(ch, "off")
        pwm.append(int(LIGHT_LEVEL_TO_PWM.get(level, 0)))
    return pwm


def apply_light_mode(plank_id: int, mode_idx: int):
    """
    Send LIGHT_SET command to Arduino for one plank.
    Command format: LIGHT_SET_<plank>_<UV>_<cldW>_<HW>_<R>_<FR>_<BtmB>_<BtmS>
    """
    pwm = _light_recipe_to_pwm(plank_id, mode_idx)
    cmd = f"LIGHT_SET_{plank_id}" + "".join([f"_{v}" for v in pwm])
    send_cmd(cmd)
    logger.debug(f"Applied light mode: plank={plank_id}, mode={mode_idx}")


def apply_light_mode_all(mode_idx: int):
    """Apply light mode to all planks."""
    for plank in range(LIGHT_PLANKS_COUNT):
        apply_light_mode(plank, mode_idx)
    logger.info(f"Applied light mode {mode_idx} to all {LIGHT_PLANKS_COUNT} planks")


def set_all_lights_off():
    """Turn off all light spectrum channels on all planks."""
    for plank in range(LIGHT_PLANKS_COUNT):
        cmd = f"LIGHT_SET_{plank}" + "".join([f"_{0}" for _ in SPECTRUM_CHANNELS])
        send_cmd(cmd)
    logger.info("All lights turned OFF")
