#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ERICAOS — real hierarchical KiCad schematic generator

Targets KiCad 10 by generating a valid legacy Eeschema hierarchy (.sch) plus
project cache library. KiCad can open legacy .sch files and save/convert them
to modern .kicad_sch files.

Architecture:
  ROOT
   ├─ POWER
   ├─ MASTER
   ├─ DISTRIBUTED NODES
   ├─ SENSORS
   ├─ DIGITAL I/O
   ├─ ACTUATORS
   ├─ LIGHTING
   ├─ CONNECTORS
   └─ SERVICE

This is a schematic-first engineering baseline. It intentionally does NOT
copy the old IntegratedController/CropSteering pin assignments into the new
hardware. Those historical pins remain evidence for later reconciliation.

No third-party Python packages are required.
"""
from __future__ import annotations

import argparse
import json
import re
import uuid
from pathlib import Path

VERSION = "0.3"
CACHE = "ERICA_ROOT-cache.lib"

SHEETS = [
    ("POWER", "ERICA_01_POWER.sch", "POWER — 24V / 12V / 5V / 3V3", [
        ("VIN_24V", "input"), ("+12V", "output"), ("+5V", "output"),
        ("+3V3", "output"), ("GND", "bidirectional")]),
    ("MASTER", "ERICA_02_MASTER.sch", "MASTER — ATmega4809 / Gateway / Control", [
        ("+5V", "input"), ("+3V3", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("PI_TX", "output"), ("PI_RX", "input"), ("RS485_A", "bidirectional"),
        ("RS485_B", "bidirectional"), ("MASTER_RESET", "input"),
        ("DBG_TX", "output"), ("DBG_RX", "input")]),
    ("NODES", "ERICA_03_NODES.sch", "DISTRIBUTED MCU NODES / LOCAL I2C", [
        ("+5V", "input"), ("+3V3", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("NODE_INT", "bidirectional")]),
    ("SENSORS", "ERICA_04_SENSORS.sch", "SENSORS / ANALOG / ENVIRONMENT", [
        ("+5V", "input"), ("+3V3", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("ONEWIRE_DQ", "bidirectional"), ("DI_LEVEL", "input"),
        ("AI_PH", "input"), ("AI_TDS", "input"), ("AI_EC", "input"),
        ("AI_GAS", "input")]),
    ("DIGITAL_IO", "ERICA_05_DIGITAL_IO.sch", "DIGITAL INPUTS / BUTTONS / CONTACTS", [
        ("+5V", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("NODE_INT", "bidirectional")]),
    ("ACTUATORS", "ERICA_06_ACTUATORS.sch", "ACTUATORS / PUMP / VALVES / RELAYS", [
        ("+24V_FIELD", "input"), ("+5V", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("PUMP_PWM_01", "input"), ("PUMP_PWM_02", "input"),
        ("VALVE_01", "input"), ("VALVE_02", "input"), ("VALVE_03", "input"),
        ("VALVE_04", "input"), ("RELAY_01", "input"), ("RELAY_02", "input"),
        ("THYRISTOR_PWM", "input")]),
    ("LIGHTING", "ERICA_07_LIGHTING.sch", "LIGHTING / PWM", [
        ("+24V_FIELD", "input"), ("+5V", "input"), ("GND", "bidirectional"),
        ("I2C_SDA", "bidirectional"), ("I2C_SCL", "bidirectional"),
        ("LIGHT_PWM_01", "input"), ("LIGHT_PWM_02", "input"),
        ("LIGHT_PWM_03", "input"), ("LIGHT_PWM_04", "input"),
        ("LIGHT_PWM_05", "input"), ("LIGHT_PWM_06", "input"),
        ("LIGHT_PWM_07", "input")]),
    ("CONNECTORS", "ERICA_08_CONNECTORS.sch", "FIELD / SERVICE / EXPANSION CONNECTORS", [
        ("+24V_FIELD", "input"), ("+5V", "input"), ("+3V3", "input"),
        ("GND", "bidirectional"), ("I2C_SDA", "bidirectional"),
        ("I2C_SCL", "bidirectional"), ("RS485_A", "bidirectional"),
        ("RS485_B", "bidirectional"), ("PI_TX", "output"), ("PI_RX", "input")]),
    ("SERVICE", "ERICA_09_SERVICE.sch", "DEBUG / PROGRAMMING / TEST POINTS", [
        ("+5V", "input"), ("+3V3", "input"), ("GND", "bidirectional"),
        ("DBG_TX", "input"), ("DBG_RX", "output"),
        ("MASTER_RESET", "output"), ("I2C_SDA", "bidirectional"),
        ("I2C_SCL", "bidirectional")]),
]

NODES = [
    ("MASTER", "ATmega4809", "MASTER", "—"),
    ("ENV01", "ATmega328P", "ENVIRONMENT", "0x10"),
    ("WATER01", "ATmega328P", "WATER / CHEMISTRY", "0x11"),
    ("IO01", "ATmega328P", "DIGITAL I/O", "0x12"),
    ("ACT01", "ATmega328P", "ACTUATORS", "0x13"),
    ("LIGHT01", "ATmega328P", "LIGHTING", "0x14"),
]


def ident() -> str:
    return uuid.uuid4().hex[:8].upper()


def esc(text: str) -> str:
    return str(text).replace('"', "'")


def safe(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]+", "_", text).strip("_")


def legacy_header(title: str, page: int, pages: int) -> list[str]:
    return [
        "EESchema Schematic File Version 4",
        "LIBS:ERICA_ROOT-cache",
        "EELAYER 29 0",
        "EELAYER END",
        "$Descr A3 16535 11693",
        "encoding utf-8",
        f"Sheet {page} {pages}",
        f'Title "{esc(title)}"',
        'Date "2026-09-26"',
        'Rev "0.1"',
        'Comp "Golden Greens Crop / ERICAOS"',
        'Comment1 "Canonical engineering baseline"',
        'Comment2 "One enclosure / one motherboard / distributed local MCU"',
        'Comment3 "Historical firmware pins are evidence only"',
        'Comment4 "Verify MPN / package / protection / ratings before fabrication"',
        "$EndDescr",
    ]


def dtype(direction: str) -> str:
    return {"input": "I", "output": "O", "bidirectional": "B"}.get(direction, "B")


def hshape(direction: str) -> str:
    return {"input": "Input", "output": "Output", "bidirectional": "BiDi"}.get(direction, "BiDi")


def sheet_block(name: str, filename: str, x: int, y: int, w: int, h: int,
                pins: list[tuple[str, str]]) -> list[str]:
    lines = [
        "$Sheet",
        f"S {x} {y} {w} {h}",
        f"U {ident()}",
        f'F0 "{esc(name)}" 50',
        f'F1 "{esc(filename)}" 50',
    ]
    # Exact legacy syntax: F2 "name" <I/O> <side> <x> <y> <size>
    for i, (pin, direction) in enumerate(pins):
        py = y + 300 + i * 220
        side = "R"
        lines.append(f'F{i+2} "{esc(pin)}" {dtype(direction)} {side} {x+w} {py} 50')
    lines.append("$EndSheet")
    return lines


def note(x: int, y: int, text: str, size: int = 70) -> list[str]:
    # KiCad legacy V4: Text Notes x y orientation dimension Italic|~ penWidth
    return [f"Text Notes {x} {y} 0    {size}   ~ 0", text]


def text_label(x: int, y: int, text: str, orientation: int = 0) -> list[str]:
    # KiCad legacy V4: Text Label x y orientation dimension Italic|~ penWidth
    return [f"Text Label {x} {y} {orientation}    50   ~ 0", text]


def hlabel(x: int, y: int, text: str, direction: str = "bidirectional") -> list[str]:
    # KiCad legacy V4: Text HLabel x y orientation dimension shape Italic|~ penWidth
    return [f"Text HLabel {x} {y} 0    50   {hshape(direction)} ~ 0", text]


def glabel(x: int, y: int, text: str, direction: str = "bidirectional") -> list[str]:
    # KiCad legacy V4: Text GLabel x y orientation dimension shape Italic|~ penWidth
    return [f"Text GLabel {x} {y} 0    50   {hshape(direction)} ~ 0", text]


def wire(x1: int, y1: int, x2: int, y2: int) -> list[str]:
    return ["Wire Wire Line", f"\t{x1} {y1} {x2} {y2}"]


def comp(lib: str, value: str, ref: str, x: int, y: int, footprint: str = "") -> list[str]:
    return [
        "$Comp",
        f"L {lib} {ref}",
        f"U 1 1 {ident()}",
        f"P {x} {y}",
        f'F 0 "{esc(ref)}" H {x+100} {y+100} 50  0000 C CNN',
        f'F 1 "{esc(value)}" H {x+100} {y-100} 50  0000 C CNN',
        f'F 2 "{esc(footprint)}" H {x} {y} 50  0001 C CNN',
        f'F 3 "" H {x} {y} 50  0001 C CNN',
        f"\t1    {x} {y}",
        "\t1    0    0    -1",
        "$EndComp",
    ]


def cache_symbol(name: str, ref: str, pin_defs: list[tuple[str, int, int, int, str]]) -> str:
    lines = [
        f"DEF {name} {ref} 0 40 Y Y 1 F N",
        f'F0 "{ref}" 0 300 50 H V C CNN',
        f'F1 "{name}" 0 -300 50 H V C CNN',
        'F2 "" 0 -450 50 H I C CNN',
        'F3 "" 0 0 50 H I C CNN',
        "DRAW",
        "S -500 500 500 -500 0 1 12 f",
    ]
    for pname, num, px, py, orient in pin_defs:
        lines.append(f"X {pname} {num} {px} {py} 150 {orient} 40 40 1 1 P")
    lines += ["ENDDRAW", "ENDDEF", "#"]
    return "\n".join(lines)


def make_cache() -> str:
    parts = ["EESchema-LIBRARY Version 2.4", "#encoding utf-8", "#"]
    parts.append(cache_symbol("ERICA_ATmega4809", "U", [
        ("VCC", 1, -650, 300, "R"), ("GND", 2, -650, -300, "R"),
        ("SDA", 3, -650, 50, "R"), ("SCL", 4, -650, -100, "R"),
        ("UART_TX", 5, 650, 250, "L"), ("UART_RX", 6, 650, 50, "L"),
        ("RS485_A", 7, 650, -150, "L"), ("RS485_B", 8, 650, -350, "L"),
        ("RESET", 9, 0, 650, "D"), ("DEBUG", 10, 0, -650, "U"),
    ]))
    parts.append(cache_symbol("ERICA_ATmega328P", "U", [
        ("VCC", 1, -650, 300, "R"), ("GND", 2, -650, -300, "R"),
        ("SDA", 3, -650, 50, "R"), ("SCL", 4, -650, -100, "R"),
        ("IOA", 5, 650, 250, "L"), ("IOB", 6, 650, 50, "L"),
        ("IOC", 7, 650, -150, "L"), ("IOD", 8, 650, -350, "L"),
    ]))
    parts.append(cache_symbol("ERICA_GPIO", "U", [
        ("VDD", 1, -650, 250, "R"), ("GND", 2, -650, -250, "R"),
        ("SDA", 3, 650, 150, "L"), ("SCL", 4, 650, -50, "L"),
        ("INT", 5, 650, -250, "L"),
    ]))
    parts.append(cache_symbol("ERICA_ADC", "U", [
        ("VDD", 1, -650, 250, "R"), ("GND", 2, -650, -250, "R"),
        ("SDA", 3, 650, 200, "L"), ("SCL", 4, 650, 0, "L"),
        ("AIN0", 5, 650, -200, "L"),
    ]))
    parts.append(cache_symbol("ERICA_RS485", "U", [
        ("VCC", 1, -650, 250, "R"), ("GND", 2, -650, -250, "R"),
        ("TX", 3, -650, 50, "R"), ("RX", 4, -650, -100, "R"),
        ("A", 5, 650, 100, "L"), ("B", 6, 650, -150, "L"),
    ]))
    parts.append(cache_symbol("ERICA_DRIVER", "Q", [
        ("IN", 1, -650, 0, "R"), ("FIELD+", 2, 650, 250, "L"),
        ("FIELD-", 3, 650, -250, "L"),
    ]))
    parts.append(cache_symbol("ERICA_HEADER", "J", [
        ("1", 1, -650, 250, "R"), ("2", 2, -650, 50, "R"),
        ("3", 3, -650, -150, "R"), ("4", 4, -650, -350, "R"),
    ]))
    parts.append(cache_symbol("ERICA_POWER", "J", [
        ("VIN", 1, -650, 100, "R"), ("GND", 2, -650, -100, "R"),
    ]))
    parts.append(cache_symbol("ERICA_FUSE", "F", [("1", 1, -650, 0, "R"), ("2", 2, 650, 0, "L")]))
    parts.append(cache_symbol("ERICA_TVS", "D", [("A", 1, -500, 0, "R"), ("K", 2, 500, 0, "L")]))
    parts.append(cache_symbol("ERICA_REG", "U", [
        ("VIN", 1, -650, 250, "R"), ("GND", 2, -650, -250, "R"),
        ("EN", 3, -650, 0, "R"), ("VOUT", 4, 650, 0, "L"),
    ]))
    parts.append(cache_symbol("ERICA_SENSOR", "J", [
        ("SIG", 1, -650, 0, "R"), ("VCC", 2, -650, 250, "R"),
        ("GND", 3, -650, -250, "R"),
    ]))
    parts.append(cache_symbol("ERICA_TEST", "TP", [("TP", 1, -450, 0, "R")]))
    parts.append("#End Library")
    return "\n".join(parts) + "\n"


def root(total: int) -> str:
    lines = legacy_header("ERICAOS — ROOT HIERARCHICAL SYSTEM", 1, total)
    lines += note(900, 850, "ERICAOS INDUSTRIAL CONTROLLER — CANONICAL ELECTRICAL ARCHITECTURE", 90)
    lines += note(900, 1050, "ONE ENCLOSURE / ONE MOTHERBOARD / MASTER + LOCAL MCU NODES", 70)
    lines += note(900, 1250, "UPSTREAM: CERTIFIED ISOLATED AC/DC -> 24V FIELD INPUT; 230VAC NOT ROUTED ON THIS PCB", 65)
    positions = [
        (900, 1900, 2800, 1400), (4400, 1900, 2800, 1400),
        (7900, 1900, 2800, 1400), (11400, 1900, 3300, 1400),
        (900, 4300, 3100, 1600), (4500, 4300, 3200, 1800),
        (8200, 4300, 3200, 1800), (11800, 4300, 2900, 1800),
        (4500, 7000, 3200, 1500),
    ]
    for spec, pos in zip(SHEETS, positions):
        lines += sheet_block(spec[0], spec[1], *pos, spec[3])
    # deliberate global rails/buses only
    globals_ = [
        (950, 9300, "+24V_FIELD", "bidirectional"),
        (3000, 9300, "+5V", "output"),
        (5000, 9300, "+3V3", "output"),
        (7000, 9300, "GND", "bidirectional"),
        (9000, 9300, "I2C_SDA", "bidirectional"),
        (11000, 9300, "I2C_SCL", "bidirectional"),
        (13000, 9300, "RS485_A", "bidirectional"),
        (14500, 9300, "RS485_B", "bidirectional"),
    ]
    for x, y, name, direction in globals_:
        lines += glabel(x, y, name, direction)
    lines += note(950, 10100, "Child-sheet connections use hierarchical sheet pins + matching HLabels. Rails/buses above are deliberate global contracts.", 60)
    lines += note(950, 10300, "Historical firmware pin maps are NOT imported as physical pins by this generator.", 60)
    lines += ["$EndSCHEMATC"]
    return "\n".join(lines) + "\n"


def child_common(spec_index: int, page: int, content: list[str]) -> str:
    spec = SHEETS[spec_index]
    lines = legacy_header(spec[2], page, len(SHEETS) + 1)
    lines += content
    lines += note(700, 10800, "Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.", 55)
    lines += ["$EndSCHEMATC"]
    return "\n".join(lines) + "\n"


def power() -> str:
    lines: list[str] = []
    lines += note(700, 800, "POWER TREE: 24V FIELD -> 12V -> 5V -> 3V3", 80)
    lines += comp("ERICA:POWER", "24V FIELD INPUT", "J1", 1800, 2500)
    lines += comp("ERICA:FUSE", "24V PROTECTION", "F1", 3400, 2500)
    lines += comp("ERICA:TVS", "24V TVS", "D1", 4700, 2500)
    lines += comp("ERICA:REG", "24V -> 12V", "U1", 6500, 2500)
    lines += comp("ERICA:REG", "12V -> 5V", "U2", 8500, 2500)
    lines += comp("ERICA:REG", "5V -> 3V3", "U3", 10500, 2500)
    for a, b in [(2450, 3250), (4050, 4550), (5200, 6350), (7200, 8350), (9200, 10350)]:
        lines += wire(a, 2500, b, 2500)
    for x, txt in [(2700, "+24V_FIELD"), (5600, "+24V_PROTECTED"), (7600, "+12V"), (9600, "+5V"), (11100, "+3V3")]:
        lines += text_label(x, 2500, txt)
    for i, (pin, direction) in enumerate(SHEETS[0][3]):
        yy = 4700 + i * 300
        lines += wire(2300, yy, 4200, yy)
        lines += hlabel(1100, yy, pin, direction)
        lines += text_label(2400, yy, pin)
    lines += note(700, 7300, "230VAC intentionally outside this PCB. The board starts at isolated 24VDC.", 65)
    return child_common(0, 2, lines)


def master() -> str:
    lines: list[str] = []
    lines += note(700, 800, "MASTER CONTROL: ATmega4809 / deterministic control / gateway / watchdog", 80)
    lines += comp("ERICA:ATmega4809", "ATmega4809 MASTER", "U1", 6500, 4300)
    lines += comp("ERICA:HEADER", "UPDI / DEBUG", "J1", 9800, 2600)
    lines += comp("ERICA:HEADER", "RASPBERRY PI UART", "J2", 9800, 4000)
    lines += comp("ERICA:RS485", "RS485 FIELD", "U2", 9800, 5600)
    nets = [
        ("+5V", 2100), ("+3V3", 2350), ("GND", 2600),
        ("I2C_SDA", 3050), ("I2C_SCL", 3300), ("PI_TX", 4100),
        ("PI_RX", 4350), ("RS485_A", 5600), ("RS485_B", 5850),
        ("MASTER_RESET", 6500), ("DBG_TX", 7000), ("DBG_RX", 7250)]
    directions = dict(SHEETS[1][3])
    for name, yy in nets:
        lines += wire(2500, yy, 5600, yy)
        lines += text_label(2650, yy, name)
        lines += hlabel(1050, yy, name, directions.get(name, "bidirectional"))
    lines += note(700, 8300, "MASTER responsibilities: deterministic cycle, watchdog, interlocks, node supervision, local fallback.", 62)
    return child_common(1, 3, lines)


def nodes() -> str:
    lines: list[str] = []
    lines += note(700, 800, "LOCAL MCU NODE FABRIC — one motherboard, multiple independent deterministic nodes", 80)
    positions = [(2800, 2500), (5600, 2500), (8400, 2500), (11200, 2500), (4200, 5300), (8000, 5300)]
    ref = 1
    for node_id, mcu, role, address in NODES[1:]:
        x, y = positions[ref-1]
        lines += comp("ERICA:ATmega328P", f"{node_id} / {role}", f"U{ref}", x, y)
        lines += note(x-700, y+700, f"I2C address: {address}   |   watchdog: required", 55)
        ref += 1
    directions = dict(SHEETS[2][3])
    for i, (name, direction) in enumerate(SHEETS[2][3]):
        yy = 7800 + i * 280
        lines += wire(1900, yy, 14200, yy)
        lines += hlabel(1050, yy, name, direction)
        lines += text_label(2100, yy, name)
    lines += note(700, 10500, "Exact MCU package/pin assignment is frozen only after electrical resource allocation; legacy firmware pins are evidence, not authority.", 55)
    return child_common(2, 4, lines)


def sensors() -> str:
    lines: list[str] = []
    lines += note(700, 800, "SENSOR DOMAIN — environment + water chemistry + discrete level", 80)
    items = [
        ("J1", "DHT22 #1", 2400, 2200), ("J2", "DHT22 #2", 2400, 3300),
        ("J3", "DS18B20 BUS", 2400, 4400), ("J4", "LEVEL CONTACT", 2400, 5500),
        ("J5", "pH AFE", 6500, 2200), ("J6", "TDS AFE", 6500, 3300),
        ("J7", "EC AFE", 6500, 4400), ("J8", "GAS AFE", 6500, 5500),
        ("U1", "ADS1115 #1", 10100, 3000), ("U2", "ADS1115 #2", 12400, 3000)]
    for ref, value, x, y in items:
        lib = "ERICA:SENSOR" if ref.startswith("J") else "ERICA:ADC"
        lines += comp(lib, value, ref, x, y)
    directions = dict(SHEETS[3][3])
    for i, (name, direction) in enumerate(SHEETS[3][3]):
        yy = 7600 + i * 260
        lines += wire(1900, yy, 14500, yy)
        lines += hlabel(1050, yy, name, direction)
        lines += text_label(2100, yy, name)
    lines += note(700, 10500, "pH/TDS/EC/GAS require range/protection/filtering/calibration review before routing.", 60)
    return child_common(3, 5, lines)


def digital_io() -> str:
    lines: list[str] = []
    lines += note(700, 800, "HIGH-COUNT DIGITAL INPUTS — buttons / limit switches / door contacts", 80)
    lines += comp("ERICA:ATmega328P", "IO01", "U1", 4500, 3300)
    lines += comp("ERICA:GPIO", "MCP23017 #1", "U2", 8500, 2700)
    lines += comp("ERICA:GPIO", "MCP23017 #2", "U3", 8500, 4500)
    for idx in range(1, 25):
        x = 1800 + ((idx-1) % 6) * 2300
        y = 6200 + ((idx-1) // 6) * 700
        lines += comp("ERICA:HEADER", f"BUTTON/CONTACT {idx:02d}", f"J{idx}", x, y)
        lines += text_label(x+600, y, f"DI_{idx:02d}")
    directions = dict(SHEETS[4][3])
    for i, (name, direction) in enumerate(SHEETS[4][3]):
        yy = 9000 + i * 260
        lines += wire(1800, yy, 14500, yy)
        lines += hlabel(1050, yy, name, direction)
        lines += text_label(2050, yy, name)
    return child_common(4, 6, lines)


def actuators() -> str:
    lines: list[str] = []
    lines += note(700, 800, "ACTUATOR DOMAIN — pumps / valves / relays / thyristor driver interfaces", 80)
    lines += comp("ERICA:ATmega328P", "ACT01", "U1", 3300, 2800)
    lines += comp("ERICA:DRIVER", "PUMP DRIVER #1", "Q1", 6500, 2100)
    lines += comp("ERICA:DRIVER", "PUMP DRIVER #2", "Q2", 6500, 3200)
    lines += comp("ERICA:GPIO", "VALVE BANK", "U2", 9300, 2500)
    lines += comp("ERICA:GPIO", "RELAY BANK", "U3", 9300, 4300)
    lines += comp("ERICA:DRIVER", "THYRISTOR / SSR", "Q3", 12300, 3400)
    outputs = [
        "PUMP_PWM_01", "PUMP_PWM_02", "VALVE_01", "VALVE_02", "VALVE_03", "VALVE_04",
        "RELAY_01", "RELAY_02", "THYRISTOR_PWM"]
    for i, name in enumerate(outputs):
        yy = 6800 + i * 300
        lines += wire(1900, yy, 14500, yy)
        lines += hlabel(1050, yy, name, "input")
        lines += text_label(2100, yy, name)
    lines += note(700, 10300, "Driver stage must be dimensioned for field current/voltage and transients; flyback/snubber/isolation as applicable.", 58)
    return child_common(5, 7, lines)


def lighting() -> str:
    lines: list[str] = []
    lines += note(700, 800, "LIGHTING DOMAIN — multiple PWM channels", 80)
    lines += comp("ERICA:ATmega328P", "LIGHT01", "U1", 3500, 3200)
    for i in range(7):
        x = 6900 + (i % 3) * 2500
        y = 2200 + (i // 3) * 1700
        lines += comp("ERICA:DRIVER", f"LIGHT DRIVER {i+1:02d}", f"Q{i+1}", x, y)
        yy = 7200 + i * 320
        name = f"LIGHT_PWM_{i+1:02d}"
        lines += wire(1900, yy, 14500, yy)
        lines += hlabel(1050, yy, name, "input")
        lines += text_label(2100, yy, name)
    return child_common(6, 8, lines)


def connectors() -> str:
    lines: list[str] = []
    lines += note(700, 800, "FIELD / SERVICE / EXPANSION CONNECTORS — put field connectors on PCB edges", 80)
    conns = [
        ("J1", "24V POWER", 2300, 2200), ("J2", "RS485", 5600, 2200),
        ("J3", "I2C SERVICE", 8900, 2200), ("J4", "PI UART", 12200, 2200),
        ("J5", "ENV", 2300, 4800), ("J6", "WATER", 5600, 4800),
        ("J7", "DIGITAL INPUTS", 9000, 4800), ("J8", "ACTUATORS", 12400, 4800)]
    for ref, value, x, y in conns:
        lines += comp("ERICA:HEADER", value, ref, x, y)
    dirs = dict(SHEETS[7][3])
    for i, (name, direction) in enumerate(SHEETS[7][3]):
        yy = 7800 + i * 280
        lines += wire(1900, yy, 14500, yy)
        lines += hlabel(1050, yy, name, direction)
        lines += text_label(2100, yy, name)
    return child_common(7, 9, lines)


def service() -> str:
    lines: list[str] = []
    lines += note(700, 800, "SERVICE — UPDI / DEBUG / I2C / TEST POINTS", 80)
    lines += comp("ERICA:HEADER", "UPDI 1x3", "J1", 2700, 2300)
    lines += comp("ERICA:HEADER", "UART DEBUG", "J2", 5600, 2300)
    lines += comp("ERICA:HEADER", "I2C SERVICE", "J3", 8500, 2300)
    lines += comp("ERICA:TEST", "+24V TP", "TP1", 11200, 2000)
    lines += comp("ERICA:TEST", "+5V TP", "TP2", 11200, 2800)
    lines += comp("ERICA:TEST", "+3V3 TP", "TP3", 11200, 3600)
    lines += comp("ERICA:TEST", "GND TP", "TP4", 11200, 4400)
    dirs = dict(SHEETS[8][3])
    for i, (name, direction) in enumerate(SHEETS[8][3]):
        yy = 6700 + i * 300
        lines += wire(1900, yy, 14500, yy)
        lines += hlabel(1050, yy, name, direction)
        lines += text_label(2100, yy, name)
    return child_common(8, 10, lines)


BUILDERS = [power, master, nodes, sensors, digital_io, actuators, lighting, connectors, service]


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ERICA real hierarchical KiCad legacy schematic")
    parser.add_argument("--out", type=Path, default=Path("ERICA_SCHEMATIC"))
    parser.add_argument("--reconciliation", type=Path, default=None,
                        help="optional firmware_reconciliation.json; evidence/provenance only")
    args = parser.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    recon = None
    if args.reconciliation and args.reconciliation.exists():
        try:
            recon = json.loads(args.reconciliation.read_text(encoding="utf-8"))
        except Exception:
            recon = {"error": "unreadable JSON"}

    total = len(SHEETS) + 1
    (out / CACHE).write_text(make_cache(), encoding="utf-8")
    (out / "ERICA_ROOT.sch").write_text(root(total), encoding="utf-8")
    for builder, spec in zip(BUILDERS, SHEETS):
        (out / spec[1]).write_text(builder(), encoding="utf-8")

    model = {
        "schema": "ERICA-HIER-SCHEMATIC/0.3",
        "project": {"id": "ERICAOS-CTRL", "revision": "0.1"},
        "architecture": "single enclosure / single motherboard / master + local MCU nodes",
        "power": "230VAC external certified isolated AC/DC -> 24V -> 12V -> 5V -> 3V3",
        "nodes": [{"id": n, "mcu": mcu, "role": role, "i2c_address": addr} for n, mcu, role, addr in NODES],
        "sheets": [{"name": s[0], "file": s[1], "title": s[2], "pins": [{"name": p, "direction": d} for p, d in s[3]]} for s in SHEETS],
        "firmware_reconciliation": {
            "provided": bool(recon),
            "used_to_assign_physical_pins": False,
            "summary": recon.get("summary", {}) if isinstance(recon, dict) and "error" not in recon else recon,
        },
    }
    (out / "ERICA-CANONICAL-SCHEMATIC-MODEL.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    bom = [
        ["U1", "ATmega4809", "MASTER MCU", 1],
        ["U2-U6", "ATmega328P", "LOCAL MCU NODES", 5],
        ["U7-U8", "MCP23017", "GPIO EXPANSION", 2],
        ["U9-U10", "ADS1115", "PRECISION ADC", 2],
        ["U11", "RS485 transceiver", "FIELD BUS", 1],
        ["F1", "24V protection", "POWER", 1],
        ["D1", "24V TVS", "POWER PROTECTION", 1],
        ["J*", "Field/service headers", "I/O", "TBD"],
    ]
    with (out / "ERICA-BOM-PRELIMINARY.csv").open("w", encoding="utf-8", newline="") as f:
        f.write("Reference,Value,Role,Quantity\n")
        for row in bom:
            f.write(",".join(map(str, row)) + "\n")

    (out / "ERICA-VALIDATION.md").write_text(
        "# ERICA schematic validation\n\n"
        "- Hierarchical root + 9 child sheets: GENERATED\n"
        "- Legacy sheet-pin syntax: corrected\n"
        "- Legacy HLabel/GLabel/Notes syntax: corrected\n"
        "- Historical firmware physical pins adopted: NO\n"
        "- Exact MPN/package/pinout: MUST BE FROZEN\n"
        "- KiCad ERC: MUST RUN AFTER OPENING/SAVING\n"
        "- PCB routing/DRC: NOT PART OF THIS GENERATOR\n",
        encoding="utf-8"
    )
    (out / "README.md").write_text(
        "# ERICA Hierarchical Schematic\n\n"
        "Open `ERICA_ROOT.sch` in KiCad 10. Save/convert it to modern KiCad schematic format.\n\n"
        "Root -> POWER, MASTER, NODES, SENSORS, DIGITAL_IO, ACTUATORS, LIGHTING, CONNECTORS, SERVICE.\n\n"
        "The old firmware reconciliation is provenance only. No historical MCU pin was automatically selected.\n",
        encoding="utf-8"
    )

    print("=" * 72)
    print("ERICA HIERARCHICAL SCHEMATIC GENERATOR")
    print("=" * 72)
    print(f"Output directory : {out}")
    print("Root schematic   : ERICA_ROOT.sch")
    print(f"Child sheets     : {len(SHEETS)}")
    print(f"Cache library    : {CACHE}")
    print("Architecture     : ATmega4809 master + 5 local MCU nodes")
    print("Bus              : local I2C + RS485 field + Pi UART")
    print("Power            : 24V -> 12V -> 5V -> 3V3")
    print("Status           : REAL HIERARCHICAL SCHEMATIC BASELINE")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

