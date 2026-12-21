from __future__ import annotations

from math import isnan
from typing import Any


FIELD_NAMES: tuple[str, ...] = (
    "t1",
    "h1",
    "vpd1",
    "w1",
    "t2",
    "h2",
    "vpd2",
    "w2",
    "w_avg",
    "ph_raw_adc",
    "ph_voltage",
    "ph_comp",
    "tds_raw_adc",
    "tds_voltage",
    "ec_uS_cm",
    "tds_ppm",
    "eco2",
    "tvoc",
    "float_trig",
    "pump_running",
    "pump_speed",
    "thyristor",
    "toggle_state",
    "active_mode",
)

FIELD_COUNT = len(FIELD_NAMES)
NULL_SENTINEL = -999.0


def parse_csv_line(line: str) -> dict[str, float | None]:
    """
    Parse one historical Arduino telemetry CSV frame.

    Compatibility semantics preserved from the legacy server:
      - fields are positional;
      - values are parsed as float;
      - -999 and NaN become None;
      - invalid numeric values become None;
      - missing fields become None;
      - extra fields are ignored.
    """
    parts = line.strip().split(",")
    data: dict[str, float | None] = {}

    for index, field_name in enumerate(FIELD_NAMES):
        if index >= len(parts):
            data[field_name] = None
            continue

        try:
            value = float(parts[index])
        except ValueError:
            data[field_name] = None
            continue

        if value == NULL_SENTINEL or isnan(value):
            data[field_name] = None
        else:
            data[field_name] = value

    return data


def telemetry_field_count(data: dict[str, Any]) -> int:
    """Return the canonical telemetry field count."""
    return sum(1 for field_name in FIELD_NAMES if field_name in data)
