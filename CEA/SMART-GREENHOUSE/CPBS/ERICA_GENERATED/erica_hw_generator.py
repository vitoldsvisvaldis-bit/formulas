#!/usr/bin/env python3
"""
ERICA Hardware Resource -> Engineering Artifact Generator
===========================================================

One canonical hardware manifest drives:
  - normalized hardware model
  - firmware node registry
  - SCADA tag registry
  - preliminary BOM
  - KiCad sheet/connectivity manifest
  - unrouted KiCad motherboard scaffold
  - validation report

Important:
  * Historical firmware reconciliation is provenance/evidence only.
  * No old MCU pin assignment is silently copied into the new design.
  * The generated PCB is an UNROUTED architectural scaffold, not a
    production-ready electrical design.
  * 230 VAC remains outside the PCB: upstream certified isolated AC/DC
    produces the 24 VDC field/control input.

No third-party Python packages are required.

Typical Windows use:
  python erica_hw_generator.py --init --manifest ERICA_HARDWARE.json
  python erica_hw_generator.py \
      --manifest ERICA_HARDWARE.json \
      --reconciliation firmware_reconciliation.json \
      --out ERICA_GENERATED

Then open:
  ERICA_GENERATED/ERICA-MOTHERBOARD.kicad_pcb

The manifest is intentionally easy to edit by hand.  It is the source of
truth for the generated artifacts.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "0.3"

DEFAULT_MANIFEST: dict[str, Any] = {
    "project": {
        "id": "ERICAOS-CTRL",
        "name": "ERICA Industrial Controller",
        "revision": "0.1",
        "description": "Single-board, single-enclosure PLC-like controller with distributed local MCU I/O.",
    },
    "power": {
        "architecture": "230VAC -> certified isolated 24VDC -> 12V -> 5V -> 3V3",
        "mains_present_on_pcb": False,
        "rails": [
            {"id": "+24V_FIELD", "voltage": "24V", "role": "field_power"},
            {"id": "+12V", "voltage": "12V", "role": "intermediate"},
            {"id": "+5V", "voltage": "5V", "role": "logic_and_sensors"},
            {"id": "+3V3", "voltage": "3.3V", "role": "digital_logic"},
            {"id": "GND", "voltage": "0V", "role": "reference"},
        ],
    },
    "controllers": [
        {
            "id": "MASTER",
            "role": "deterministic_controller",
            "mcu": "ATmega4809",
            "bus_role": "i2c_master",
            "i2c_address": None,
            "capacity": {"gpio": 20, "adc": 8, "pwm": 6, "uart": 2, "i2c": 1},
        },
        {
            "id": "ENV01",
            "role": "environment_node",
            "mcu": "ATmega328P",
            "bus_role": "i2c_slave",
            "i2c_address": "0x10",
            "capacity": {"gpio": 8, "adc": 4, "pwm": 2, "gpio_expander": 8},
        },
        {
            "id": "WATER01",
            "role": "water_quality_node",
            "mcu": "ATmega328P",
            "bus_role": "i2c_slave",
            "i2c_address": "0x11",
            "capacity": {"gpio": 8, "adc": 8, "pwm": 2, "gpio_expander": 8},
        },
        {
            "id": "IO01",
            "role": "digital_io_node",
            "mcu": "ATmega328P",
            "bus_role": "i2c_slave",
            "i2c_address": "0x12",
            "capacity": {"gpio": 8, "adc": 0, "pwm": 0, "gpio_expander": 48},
        },
        {
            "id": "ACT01",
            "role": "actuator_node",
            "mcu": "ATmega328P",
            "bus_role": "i2c_slave",
            "i2c_address": "0x13",
            "capacity": {"gpio": 8, "adc": 2, "pwm": 8, "gpio_expander": 32},
        },
        {
            "id": "LIGHT01",
            "role": "lighting_node",
            "mcu": "ATmega328P",
            "bus_role": "i2c_slave",
            "i2c_address": "0x14",
            "capacity": {"gpio": 8, "adc": 0, "pwm": 16, "gpio_expander": 16},
        },
    ],
    "buses": [
        {"id": "I2C_LOCAL", "type": "I2C", "role": "local_controller_bus", "topology": "single_board"},
        {"id": "UART_PI", "type": "UART", "role": "edge_gateway_to_master", "topology": "point_to_point"},
        {"id": "RS485_FIELD", "type": "RS485", "role": "field_expansion", "topology": "multi_drop"},
    ],
    "signals": [
        {"id": "DHT22_01", "node": "ENV01", "direction": "input", "interface": "digital", "electrical": "sensor", "quantity": 1, "domain": "environment"},
        {"id": "DHT22_02", "node": "ENV01", "direction": "input", "interface": "digital", "electrical": "sensor", "quantity": 1, "domain": "environment"},
        {"id": "DS18B20", "node": "ENV01", "direction": "input", "interface": "onewire", "electrical": "sensor", "quantity": 4, "domain": "temperature"},
        {"id": "PH", "node": "WATER01", "direction": "input", "interface": "analog", "electrical": "analog_sensor", "quantity": 2, "domain": "water_quality"},
        {"id": "TDS", "node": "WATER01", "direction": "input", "interface": "analog", "electrical": "analog_sensor", "quantity": 2, "domain": "water_quality"},
        {"id": "EC", "node": "WATER01", "direction": "input", "interface": "analog", "electrical": "analog_sensor", "quantity": 2, "domain": "water_quality"},
        {"id": "WATER_LEVEL", "node": "WATER01", "direction": "input", "interface": "digital", "electrical": "dry_contact", "quantity": 4, "domain": "safety", "safety": True},
        {"id": "GAS", "node": "WATER01", "direction": "input", "interface": "analog", "electrical": "analog_sensor", "quantity": 2, "domain": "environment"},
        {"id": "BUTTON", "node": "IO01", "direction": "input", "interface": "digital", "electrical": "dry_contact", "quantity": 24, "domain": "operator"},
        {"id": "LIMIT", "node": "IO01", "direction": "input", "interface": "digital", "electrical": "dry_contact", "quantity": 16, "domain": "safety", "safety": True},
        {"id": "DOOR", "node": "IO01", "direction": "input", "interface": "digital", "electrical": "dry_contact", "quantity": 8, "domain": "safety", "safety": True},
        {"id": "PUMP", "node": "ACT01", "direction": "output", "interface": "pwm", "electrical": "driver_input", "quantity": 4, "domain": "actuation", "safety": True},
        {"id": "VALVE", "node": "ACT01", "direction": "output", "interface": "digital", "electrical": "driver_input", "quantity": 12, "domain": "actuation"},
        {"id": "RELAY", "node": "ACT01", "direction": "output", "interface": "digital", "electrical": "driver_input", "quantity": 12, "domain": "actuation"},
        {"id": "THYRISTOR", "node": "ACT01", "direction": "output", "interface": "pwm", "electrical": "driver_input", "quantity": 2, "domain": "actuation"},
        {"id": "LIGHT_PWM", "node": "LIGHT01", "direction": "output", "interface": "pwm", "electrical": "driver_input", "quantity": 12, "domain": "lighting"},
        {"id": "STATUS", "node": "LIGHT01", "direction": "output", "interface": "digital", "electrical": "led_driver", "quantity": 12, "domain": "indication"},
        {"id": "PI_LINK", "node": "MASTER", "direction": "bidirectional", "interface": "uart", "electrical": "logic", "quantity": 1, "domain": "control"},
        {"id": "RS485_PORT", "node": "MASTER", "direction": "bidirectional", "interface": "rs485", "electrical": "field_bus", "quantity": 1, "domain": "expansion"},
    ],
    "connectors": [
        {"id": "J_PWR", "role": "24V_FIELD_POWER", "signals": [], "family": "power"},
        {"id": "J_PI", "role": "Raspberry_Pi_UART", "signals": ["PI_LINK"], "family": "service"},
        {"id": "J_I2C", "role": "LOCAL_I2C", "signals": [], "family": "expansion"},
        {"id": "J_RS485", "role": "FIELD_RS485", "signals": ["RS485_PORT"], "family": "field"},
        {"id": "J_ENV", "role": "ENVIRONMENT", "signals": ["DHT22_01", "DHT22_02", "DS18B20"], "family": "field"},
        {"id": "J_WATER", "role": "WATER_SENSORS", "signals": ["PH", "TDS", "EC", "WATER_LEVEL", "GAS"], "family": "field"},
        {"id": "J_DI", "role": "DIGITAL_INPUTS", "signals": ["BUTTON", "LIMIT", "DOOR"], "family": "field"},
        {"id": "J_ACT", "role": "ACTUATORS", "signals": ["PUMP", "VALVE", "RELAY", "THYRISTOR"], "family": "field"},
        {"id": "J_LIGHT", "role": "LIGHTING", "signals": ["LIGHT_PWM", "STATUS"], "family": "field"},
    ],
    "components": [
        {"ref": "U1", "value": "ATmega4809", "role": "MASTER MCU", "qty": 1},
        {"ref": "U2", "value": "ATmega328P", "role": "ENV NODE MCU", "qty": 1},
        {"ref": "U3", "value": "ATmega328P", "role": "WATER NODE MCU", "qty": 1},
        {"ref": "U4", "value": "ATmega328P", "role": "DIGITAL IO NODE MCU", "qty": 1},
        {"ref": "U5", "value": "ATmega328P", "role": "ACTUATOR NODE MCU", "qty": 1},
        {"ref": "U6", "value": "ATmega328P", "role": "LIGHT NODE MCU", "qty": 1},
        {"ref": "U7", "value": "MCP23017", "role": "GPIO EXPANDER", "qty": 6},
        {"ref": "U8", "value": "ADS1115", "role": "PRECISION ADC", "qty": 2},
        {"ref": "U9", "value": "RS485 Transceiver", "role": "FIELD BUS", "qty": 1},
        {"ref": "D1", "value": "24V TVS", "role": "FIELD TRANSIENT PROTECTION", "qty": 1},
        {"ref": "F1", "value": "Field Fuse/PTC", "role": "24V INPUT PROTECTION", "qty": 4},
        {"ref": "J_PWR", "value": "24V/GND", "role": "POWER INPUT", "qty": 1},
    ],
    "rules": {
        "max_i2c_nodes": 16,
        "reserve_master_gpio_percent": 20,
        "require_watchdog": True,
        "require_debug_header": True,
        "require_test_points": True,
        "mains_on_pcb": False,
    },
}


def die(message: str, code: int = 2) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(code)


def save_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        die(f"Manifest not found: {path}")
    if path.suffix.lower() != ".json":
        die("This bootstrap intentionally uses JSON so it needs only Python's standard library.")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        die(f"Cannot parse JSON manifest {path}: {exc}")
    if not isinstance(value, dict):
        die("Manifest root must be an object.")
    return value


def validate_manifest(model: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not model.get("project", {}).get("id"):
        errors.append("project.id missing")
    controllers = model.get("controllers", [])
    signals = model.get("signals", [])
    connectors = model.get("connectors", [])

    node_ids = [str(x.get("id")) for x in controllers]
    if len(node_ids) != len(set(node_ids)):
        errors.append("duplicate controller id")
    node_set = set(node_ids)

    addresses: list[str] = []
    for node in controllers:
        role = str(node.get("bus_role", ""))
        if role == "i2c_slave":
            addr = str(node.get("i2c_address", ""))
            if not re.fullmatch(r"0x[0-9A-Fa-f]{2}", addr):
                errors.append(f"{node.get('id')}: invalid I2C address {addr!r}")
            addresses.append(addr.lower())
        capacity = node.get("capacity", {})
        for resource in ("gpio", "adc", "pwm"):
            try:
                if int(capacity.get(resource, 0)) < 0:
                    errors.append(f"{node.get('id')}: negative capacity {resource}")
            except (TypeError, ValueError):
                errors.append(f"{node.get('id')}: invalid capacity {resource}")
    if len(addresses) != len(set(addresses)):
        errors.append("duplicate I2C slave address")

    signal_ids = [str(x.get("id")) for x in signals]
    if len(signal_ids) != len(set(signal_ids)):
        errors.append("duplicate signal id")
    signal_set = set(signal_ids)

    for sig in signals:
        if sig.get("node") not in node_set:
            errors.append(f"signal {sig.get('id')}: unknown node {sig.get('node')}")
        try:
            if int(sig.get("quantity", 1)) < 1:
                errors.append(f"signal {sig.get('id')}: quantity must be >= 1")
        except (TypeError, ValueError):
            errors.append(f"signal {sig.get('id')}: invalid quantity")

    for conn in connectors:
        for sig_id in conn.get("signals", []):
            if sig_id not in signal_set:
                errors.append(f"connector {conn.get('id')}: unknown signal {sig_id}")

    rules = model.get("rules", {})
    if rules.get("mains_on_pcb") or model.get("power", {}).get("mains_present_on_pcb"):
        errors.append("mains_on_pcb=True is intentionally unsupported by this generator")
    return errors


def resource_for_signal(sig: dict[str, Any]) -> str:
    interface = str(sig.get("interface", "")).lower()
    direction = str(sig.get("direction", "")).lower()
    mapping = {
        "analog": "adc",
        "pwm": "pwm",
        "uart": "uart",
        "i2c": "i2c",
        "rs485": "uart",
        "spi": "spi",
    }
    if interface in mapping:
        return mapping[interface]
    # Dense digital I/O is deliberately modeled as expander resources rather
    # than pretending a small MCU has unlimited GPIO.
    if interface == "digital":
        return "gpio_expander" if direction in {"input", "output"} else "gpio"
    return "gpio"


def allocate_resources(model: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    model = deepcopy(model)
    issues: list[str] = []
    nodes = {str(n["id"]): n for n in model.get("controllers", [])}
    used: dict[str, Counter[str]] = {node_id: Counter() for node_id in nodes}

    for sig in model.get("signals", []):
        node_id = str(sig["node"])
        resource = resource_for_signal(sig)
        quantity = int(sig.get("quantity", 1))
        allocations = []
        for idx in range(quantity):
            used[node_id][resource] += 1
            allocations.append({
                "index": idx + 1,
                "resource": resource,
                "channel": f"{resource.upper()}{used[node_id][resource]-1:02d}",
            })
        sig["allocated"] = allocations

    for node_id, counter in used.items():
        capacity = nodes[node_id].get("capacity", {})
        for resource in ("gpio", "adc", "pwm", "uart", "gpio_expander"):
            demand = int(counter.get(resource, 0))
            cap = int(capacity.get(resource, 0))
            if demand > cap:
                issues.append(f"{node_id}: {resource} demand {demand} exceeds capacity {cap}")

    return model, issues


def signal_instances(model: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for sig in model.get("signals", []):
        for allocation in sig.get("allocated", []):
            row = {k: v for k, v in sig.items() if k != "allocated"}
            quantity = int(sig.get("quantity", 1))
            row["instance"] = sig["id"] if quantity == 1 else f"{sig['id']}_{allocation['index']:02d}"
            row["resource"] = allocation["resource"]
            row["channel"] = allocation["channel"]
            result.append(row)
    return result


def derive_firmware_nodes(model: dict[str, Any]) -> dict[str, Any]:
    by_node: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for sig in signal_instances(model):
        by_node[str(sig["node"])].append(sig)
    nodes = []
    for node in model.get("controllers", []):
        node_id = str(node["id"])
        nodes.append({
            "id": node_id,
            "mcu": node.get("mcu"),
            "role": node.get("role"),
            "bus_role": node.get("bus_role"),
            "i2c_address": node.get("i2c_address"),
            "watchdog_required": bool(model.get("rules", {}).get("require_watchdog", True)),
            "signals": [
                {
                    "id": s["instance"],
                    "base_signal": s["id"],
                    "direction": s["direction"],
                    "interface": s["interface"],
                    "resource": s["resource"],
                    "channel": s["channel"],
                    "domain": s.get("domain"),
                    "electrical": s.get("electrical"),
                    "safety": bool(s.get("safety", False)),
                }
                for s in by_node[node_id]
            ],
        })
    return {"schema": "ERICA-FIRMWARE-NODES/0.1", "source": "canonical_hardware_model", "nodes": nodes}


def derive_scada_tags(model: dict[str, Any]) -> dict[str, Any]:
    tags = []
    for sig in signal_instances(model):
        datatype = "command" if sig["direction"] == "output" else "measurement" if sig["interface"] == "analog" else "state"
        tags.append({
            "tag": f"ERICA.{str(sig.get('domain', 'general')).upper()}.{str(sig['instance']).upper()}",
            "node": sig["node"],
            "signal": sig["instance"],
            "datatype": datatype,
            "direction": sig["direction"],
            "interface": sig["interface"],
            "safety": bool(sig.get("safety", False)),
        })
    return {"schema": "ERICA-SCADA-TAGS/0.1", "source": "canonical_hardware_model", "tags": tags}


def derive_bom(model: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for comp in model.get("components", []):
        rows.append({
            "Reference": comp.get("ref"),
            "Value": comp.get("value"),
            "Role": comp.get("role"),
            "Quantity": int(comp.get("qty", 1)),
            "DNP": "yes" if comp.get("dnp") else "no",
            "Status": "preliminary",
            "Source": "canonical_model",
        })
    refs = {str(r["Reference"]) for r in rows}
    implied = [
        ("J_DEBUG", "DEBUG_HEADER", "Programming/debug interface"),
        ("TP1", "TEST_POINT", "+24V field test point"),
        ("TP2", "TEST_POINT", "+5V test point"),
        ("TP3", "TEST_POINT", "+3V3 test point"),
        ("TP4", "TEST_POINT", "GND test point"),
        ("R_I2C", "I2C_PULLUPS", "Local I2C pull-up network"),
    ]
    for ref, value, role in implied:
        if ref not in refs:
            rows.append({"Reference": ref, "Value": value, "Role": role, "Quantity": 1, "DNP": "no", "Status": "placeholder_for_selection", "Source": "architecture_rule"})
    return rows


def sheet_manifest(model: dict[str, Any]) -> list[dict[str, str]]:
    rows = [
        {"Sheet": "01_POWER", "Description": "24V input, protection and 12V/5V/3V3 rails", "Domain": "power"},
        {"Sheet": "02_MASTER", "Description": "ATmega4809 master, clocks, reset, watchdog, service", "Domain": "controller"},
        {"Sheet": "03_NODES", "Description": "Local MCU nodes and I2C topology", "Domain": "distributed_io"},
        {"Sheet": "04_SENSORS", "Description": "Environment, temperature and water-quality inputs", "Domain": "sensors"},
        {"Sheet": "05_ACTUATORS", "Description": "Pump, valve, relay and thyristor interfaces", "Domain": "actuators"},
        {"Sheet": "06_LIGHTING", "Description": "PWM lighting and status indication", "Domain": "lighting"},
        {"Sheet": "07_CONNECTORS", "Description": "Field, service, power and expansion connectors", "Domain": "connectors"},
        {"Sheet": "08_SERVICE", "Description": "Debug, programming, test points", "Domain": "service"},
    ]
    for bus in model.get("buses", []):
        rows.append({"Sheet": "03_NODES", "Description": f"BUS {bus['id']}: {bus['type']} / {bus['role']}", "Domain": "bus"})
    for rail in model.get("power", {}).get("rails", []):
        rows.append({"Sheet": "01_POWER", "Description": f"RAIL {rail['id']}: {rail['voltage']} / {rail['role']}", "Domain": "power"})
    return rows


def read_reconciliation(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    if not path.exists():
        return {"error": f"not found: {path}"}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"error": str(exc)}


def reconciliation_summary(data: dict[str, Any] | None) -> dict[str, Any]:
    if data is None:
        return {"present": False}
    if "error" in data:
        return {"present": True, "error": data["error"], "used_as": "provenance_only"}
    summary = data.get("summary", {}) if isinstance(data, dict) else {}
    return {
        "present": True,
        "firmware_candidates": summary.get("firmware_candidates"),
        "current_candidates": summary.get("current_candidates"),
        "legacy_or_alternate": summary.get("legacy_or_alternate"),
        "unknown": summary.get("unknown"),
        "pin_assignments": summary.get("pin_assignments"),
        "conflicts": summary.get("conflicts"),
        "used_as": "provenance_only",
        "historical_pins_copied": False,
    }


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def esc(value: Any) -> str:
    return str(value).replace("\\", "\\\\").replace('"', '\\"')


def fp(ref: str, value: str, x: float, y: float, pad_count: int, pitch: float = 2.54, through: bool = False) -> str:
    width = max(7.0, (pad_count - 1) * pitch + 3.0)
    lines = [
        f'  (footprint "ERICA:GENERIC_{re.sub(r"[^A-Za-z0-9_]+", "_", ref)}"',
        '    (layer "F.Cu")',
        f'    (at {x:.3f} {y:.3f})',
        f'    (property "Reference" "{esc(ref)}" (at 0 -4 0) (layer "F.SilkS"))',
        f'    (property "Value" "{esc(value)}" (at 0 4 0) (layer "F.Fab"))',
        f'    (fp_rect (start {-width/2:.3f} -2.5) (end {width/2:.3f} 2.5) (stroke (width 0.25) (type default)) (fill none) (layer "F.SilkS"))',
    ]
    for i in range(pad_count):
        px = (i - (pad_count - 1) / 2) * pitch
        pnum = i + 1
        if through:
            lines.append(f'    (pad "{pnum}" thru_hole circle (at {px:.3f} 0) (size 2 2) (drill 1) (layers "*.Cu" "*.Mask"))')
        else:
            shape = "rect" if i == 0 else "roundrect"
            extra = " (roundrect_rratio 0.2)" if shape == "roundrect" else ""
            lines.append(f'    (pad "{pnum}" smd {shape} (at {px:.3f} 0) (size 1.6 1.6) (layers "F.Cu" "F.Paste" "F.Mask"){extra})')
    lines.append("  )")
    return "\n".join(lines)


def generate_pcb(model: dict[str, Any], path: Path) -> None:
    # 180 x 110 mm board. This is deliberately a scaffold with functional zones.
    x0, y0, w, h = 10.0, 10.0, 180.0, 110.0
    lines = [
        '(kicad_pcb (version 20240108) (generator "erica_hw_generator")',
        '  (general (thickness 1.6))',
        '  (paper "A4")',
        '  (layers',
        '    (0 "F.Cu" signal)',
        '    (31 "B.Cu" signal)',
        '    (36 "B.SilkS" user "b.silkscreen")',
        '    (37 "F.SilkS" user "f.silkscreen")',
        '    (44 "Edge.Cuts" user)',
        '  )',
        '  (setup (pad_to_mask_clearance 0))',
        '  (net 0 "")',
        '  (net 1 "GND")',
        '  (net 2 "+24V_FIELD")',
        '  (net 3 "+12V")',
        '  (net 4 "+5V")',
        '  (net 5 "+3V3")',
        f'  (gr_rect (start {x0:.3f} {y0:.3f}) (end {x0+w:.3f} {y0+h:.3f}) (stroke (width 0.5) (type default)) (fill none) (layer "Edge.Cuts"))',
    ]

    zones = [
        ("POWER", 15, 15, 42, 100),
        ("MASTER", 62, 15, 43, 50),
        ("LOCAL MCU NODES", 110, 15, 75, 55),
        ("FIELD I/O", 62, 72, 123, 43),
    ]
    for label, x, y, zw, zh in zones:
        lines.append(f'  (gr_rect (start {x} {y}) (end {x+zw} {y+zh}) (stroke (width 0.20) (type dash)) (fill none) (layer "F.SilkS"))')
        lines.append(f'  (gr_text "{esc(label)}" (at {x+3} {y+3}) (layer "F.SilkS") (effects (font (size 1.5 1.5) (thickness 0.25)) (justify left)))')

    # Mounting holes.
    for i, (hx, hy) in enumerate(((18, 18), (182, 18), (18, 102), (182, 102)), 1):
        lines.append(
            f'  (footprint "ERICA:M3_MOUNT" (layer "F.Cu") (at {hx} {hy}) '
            f'(property "Reference" "H{i}" (at 0 -3 0) (layer "F.SilkS")) '
            f'(property "Value" "M3" (at 0 3 0) (layer "F.Fab")) '
            '(pad "1" thru_hole circle (at 0 0) (size 4 4) (drill 3.2) (layers "*.Cu" "*.Mask")))'
        )

    # Power block.
    lines.append(fp("J_PWR", "+24V_FIELD / GND", 30, 30, 4, through=True))
    lines.append(fp("F1", "FIELD_PROTECTION", 30, 48, 4, through=True))
    lines.append(fp("U_POWER", "DC/DC RAILS", 30, 70, 8, through=False))

    # Controller placement.
    positions = {
        "MASTER": (83, 36),
        "ENV01": (122, 34),
        "WATER01": (149, 34),
        "IO01": (122, 57),
        "ACT01": (149, 57),
        "LIGHT01": (176, 57),
    }
    refs = {}
    for idx, node in enumerate(model.get("controllers", []), 1):
        node_id = str(node["id"])
        x, y = positions.get(node_id, (70 + 20 * idx, 30 + 15 * idx))
        ref = f"U{idx}"
        refs[node_id] = ref
        caps = node.get("capacity", {})
        pads = max(8, min(32, int(caps.get("gpio", 8)) + int(caps.get("adc", 0)) + int(caps.get("pwm", 0))) // 2)
        lines.append(fp(ref, str(node.get("mcu", "MCU")), x, y, pads))
        lines.append(f'  (gr_text "{esc(node_id)} / {esc(node.get("role", ""))}" (at {x} {y+7}) (layer "F.SilkS") (effects (font (size 1.1 1.1) (thickness 0.2))))')

    # Connectors grouped along the field edge.
    conn_pos = [
        ("J_PI", 70, 82), ("J_I2C", 96, 82), ("J_RS485", 122, 82),
        ("J_ENV", 154, 82), ("J_WATER", 70, 97), ("J_DI", 100, 97),
        ("J_ACT", 135, 97), ("J_LIGHT", 169, 97),
    ]
    conn_map = {cid: (x, y) for cid, x, y in conn_pos}
    for conn in model.get("connectors", []):
        cid = str(conn["id"])
        if cid == "J_PWR":
            continue
        x, y = conn_map.get(cid, (70, 100))
        count = 2
        signal_lookup = {s["id"]: s for s in model.get("signals", [])}
        for sid in conn.get("signals", []):
            if sid in signal_lookup:
                count += min(10, int(signal_lookup[sid].get("quantity", 1)))
        lines.append(fp(cid, str(conn.get("role", "FIELD")), x, y, min(24, count), through=True))

    # Local I2C bus representation as silk + copper placeholders, intentionally not routed.
    lines.append('  (gr_text "I2C_LOCAL / UNROUTED" (at 140 70) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.2))))')
    lines.append('  (gr_text "230VAC EXTERNAL / CERTIFIED ISOLATED 24VDC INPUT" (at 105 116) (layer "F.SilkS") (effects (font (size 1.3 1.3) (thickness 0.25))))')
    lines.append('  (gr_text "ERICAOS-CTRL / RESOURCE ARCHITECTURE / UNROUTED" (at 100 8) (layer "F.SilkS") (effects (font (size 1.6 1.6) (thickness 0.25))))')
    lines.append(")")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_report(model: dict[str, Any], validation_errors: list[str], allocation_errors: list[str], recon: dict[str, Any] | None) -> str:
    instances = signal_instances(model)
    node_counts = Counter(s["node"] for s in instances)
    resource_counts = Counter(s["resource"] for s in instances)
    lines = [
        f"# {model['project']['name']} — Canonical Hardware Model",
        "",
        f"- Schema: `{SCHEMA_VERSION}`",
        f"- Revision: `{model['project'].get('revision', 'n/a')}`",
        "- Status: **RESOURCE ARCHITECTURE / PRE-ROUTE**",
        "",
        "## System roles",
        "",
        "- ThinkPad T14s / NixOS: engineering workstation",
        "- Pixel / Termux: remote-access and service terminal",
        "- Raspberry Pi 4 / Alpine: edge/server/SCADA/gateway and board discovery",
        "- ERICA motherboard: PLC-like deterministic control + distributed local MCU I/O",
        "",
        f"## Power architecture: `{model['power']['architecture']}`",
        "",
        "Mains is intentionally outside the generated PCB. The board accepts the downstream isolated DC rail.",
        "",
        "## Controllers",
        "",
        "| Node | MCU | Role | Bus role | Address |",
        "|---|---|---|---|---|",
    ]
    for n in model.get("controllers", []):
        lines.append(f"| {n['id']} | {n.get('mcu','')} | {n.get('role','')} | {n.get('bus_role','')} | {n.get('i2c_address') or 'MASTER'} |")
    lines += [
        "",
        "## Resource demand",
        "",
        "| Resource | Instances |",
        "|---|---:|",
    ]
    for k, v in sorted(resource_counts.items()):
        lines.append(f"| {k} | {v} |")
    lines += ["", "| Node | Signal instances |", "|---|---:|"]
    for k, v in sorted(node_counts.items()):
        lines.append(f"| {k} | {v} |")
    lines += [
        "",
        "## Validation",
        "",
        f"- Manifest issues: **{len(validation_errors)}**",
        f"- Resource capacity issues: **{len(allocation_errors)}**",
    ]
    for issue in validation_errors + allocation_errors:
        lines.append(f"- `{issue}`")
    lines += [
        "",
        "## Firmware reconciliation provenance",
        "",
        "```json",
        json.dumps(reconciliation_summary(recon), indent=2, ensure_ascii=False),
        "```",
        "",
        "## Freeze gates before fabrication",
        "",
        "1. Freeze exact MCU package and board-level pinout for each node.",
        "2. Freeze electrical ranges and analog front ends for pH/TDS/EC/gas/pressure/etc.",
        "3. Freeze actuator driver topology, isolation, flyback/TVS/snubber requirements and current ratings.",
        "4. Freeze connector families, pin numbering, wire gauges and field voltage.",
        "5. Complete the real hierarchical schematic and run ERC.",
        "6. Route power, analog, digital and field domains with explicit constraints; then run DRC.",
        "7. Perform thermal, EMC, fault-injection and safety validation before prototype release.",
        "",
        "Historical firmware pin assignments are evidence only and are NOT copied into the canonical model.",
    ]
    return "\n".join(lines) + "\n"


def generate_readme(model: dict[str, Any]) -> str:
    return f"""# {model['project']['name']} — Generated Engineering Set\n\nGenerated from the canonical manifest.\n\n## Core files\n\n- `ERICA-HARDWARE-MODEL.json` — normalized source model\n- `ERICA-HARDWARE-MODEL.md` — architecture and resource report\n- `ERICA-FIRMWARE-NODES.json` — node-oriented firmware contract\n- `ERICA-SCADA-TAGS.json` — SCADA tag registry\n- `ERICA-BOM.csv` — preliminary BOM\n- `ERICA-SCHEMATIC-MANIFEST.csv` — intended KiCad sheet structure/connectivity\n- `ERICA-MOTHERBOARD.kicad_pcb` — unrouted KiCad PCB scaffold\n- `ERICA-VALIDATION.md` — validation and freeze gates\n\n## Architecture\n\n`ThinkPad -> engineering`  \n`Pixel/Termux -> remote service`  \n`Raspberry Pi/Alpine -> edge/SCADA/gateway`  \n`ERICA motherboard -> deterministic PLC-like control`\n\nPower: `{model['power']['architecture']}`\n\n## Critical limitation\n\nThe PCB is an architectural scaffold. It deliberately does NOT claim final\ncomponent values, final footprints, exact MCU pin numbers, completed nets,\ntrace widths, clearance, thermal performance, EMC compliance or safety\napproval.\n"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate canonical ERICA hardware/firmware/SCADA/KiCad artifacts")
    parser.add_argument("--manifest", type=Path, default=Path("ERICA_HARDWARE.json"))
    parser.add_argument("--out", type=Path, default=Path("ERICA_GENERATED"))
    parser.add_argument("--reconciliation", type=Path, default=None)
    parser.add_argument("--init", action="store_true", help="create the starter ERICA_HARDWARE.json")
    args = parser.parse_args()

    if args.init:
        if args.manifest.exists():
            die(f"Refusing to overwrite existing manifest: {args.manifest}")
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        save_json(args.manifest, DEFAULT_MANIFEST)
        print(f"Created starter manifest: {args.manifest}")
        return 0

    if not args.manifest.exists():
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        save_json(args.manifest, DEFAULT_MANIFEST)
        print(f"Manifest did not exist; starter created: {args.manifest}")

    model = load_manifest(args.manifest)
    structural_errors = validate_manifest(model)
    model, allocation_errors = allocate_resources(model)
    model["schema"] = f"ERICA-HARDWARE-MODEL/{SCHEMA_VERSION}"
    reconciliation = read_reconciliation(args.reconciliation)
    model["provenance"] = {
        "canonical_source": str(args.manifest),
        "historical_firmware_is_evidence_only": True,
        "historical_pin_assignments_copied": False,
        "firmware_reconciliation": reconciliation_summary(reconciliation),
    }

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    fw = derive_firmware_nodes(model)
    scada = derive_scada_tags(model)
    bom = derive_bom(model)
    sheets = sheet_manifest(model)

    save_json(out / "ERICA-HARDWARE-MODEL.json", model)
    save_json(out / "ERICA-FIRMWARE-NODES.json", fw)
    save_json(out / "ERICA-SCADA-TAGS.json", scada)
    write_csv(out / "ERICA-BOM.csv", bom, ["Reference", "Value", "Role", "Quantity", "DNP", "Status", "Source"])
    write_csv(out / "ERICA-SCHEMATIC-MANIFEST.csv", sheets, ["Sheet", "Description", "Domain"])
    (out / "ERICA-HARDWARE-MODEL.md").write_text(generate_report(model, structural_errors, allocation_errors, reconciliation), encoding="utf-8")
    (out / "ERICA-VALIDATION.md").write_text(generate_report(model, structural_errors, allocation_errors, reconciliation), encoding="utf-8")
    (out / "README.md").write_text(generate_readme(model), encoding="utf-8")
    generate_pcb(model, out / "ERICA-MOTHERBOARD.kicad_pcb")

    print("=" * 76)
    print("ERICA HARDWARE GENERATOR")
    print("=" * 76)
    print(f"Manifest:           {args.manifest}")
    print(f"Output:             {out}")
    print(f"Controllers:        {len(model.get('controllers', []))}")
    print(f"Signal instances:   {len(signal_instances(model))}")
    print(f"Connectors:         {len(model.get('connectors', []))}")
    print(f"Structural issues:  {len(structural_errors)}")
    print(f"Resource issues:    {len(allocation_errors)}")
    print(f"Firmware evidence:  {'YES' if reconciliation else 'NO'}")
    print("PCB status:         UNROUTED SCAFFOLD")
    print("=" * 76)

    if structural_errors or allocation_errors:
        print("RESULT: BLOCKED — review ERICA-VALIDATION.md")
        return 1
    print("RESULT: GENERATED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
