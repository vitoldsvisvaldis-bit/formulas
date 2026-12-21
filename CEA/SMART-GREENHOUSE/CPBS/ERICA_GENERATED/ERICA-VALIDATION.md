# ERICA Industrial Controller — Canonical Hardware Model

- Schema: `0.3`
- Revision: `0.1`
- Status: **RESOURCE ARCHITECTURE / PRE-ROUTE**

## System roles

- ThinkPad T14s / NixOS: engineering workstation
- Pixel / Termux: remote-access and service terminal
- Raspberry Pi 4 / Alpine: edge/server/SCADA/gateway and board discovery
- ERICA motherboard: PLC-like deterministic control + distributed local MCU I/O

## Power architecture: `230VAC -> certified isolated 24VDC -> 12V -> 5V -> 3V3`

Mains is intentionally outside the generated PCB. The board accepts the downstream isolated DC rail.

## Controllers

| Node | MCU | Role | Bus role | Address |
|---|---|---|---|---|
| MASTER | ATmega4809 | deterministic_controller | i2c_master | MASTER |
| ENV01 | ATmega328P | environment_node | i2c_slave | 0x10 |
| WATER01 | ATmega328P | water_quality_node | i2c_slave | 0x11 |
| IO01 | ATmega328P | digital_io_node | i2c_slave | 0x12 |
| ACT01 | ATmega328P | actuator_node | i2c_slave | 0x13 |
| LIGHT01 | ATmega328P | lighting_node | i2c_slave | 0x14 |

## Resource demand

| Resource | Instances |
|---|---:|
| adc | 8 |
| gpio | 4 |
| gpio_expander | 90 |
| pwm | 18 |
| uart | 2 |

| Node | Signal instances |
|---|---:|
| ACT01 | 30 |
| ENV01 | 6 |
| IO01 | 48 |
| LIGHT01 | 24 |
| MASTER | 2 |
| WATER01 | 12 |

## Validation

- Manifest issues: **0**
- Resource capacity issues: **0**

## Firmware reconciliation provenance

```json
{
  "present": true,
  "firmware_candidates": 8,
  "current_candidates": null,
  "legacy_or_alternate": null,
  "unknown": null,
  "pin_assignments": 168,
  "conflicts": 32,
  "used_as": "provenance_only",
  "historical_pins_copied": false
}
```

## Freeze gates before fabrication

1. Freeze exact MCU package and board-level pinout for each node.
2. Freeze electrical ranges and analog front ends for pH/TDS/EC/gas/pressure/etc.
3. Freeze actuator driver topology, isolation, flyback/TVS/snubber requirements and current ratings.
4. Freeze connector families, pin numbering, wire gauges and field voltage.
5. Complete the real hierarchical schematic and run ERC.
6. Route power, analog, digital and field domains with explicit constraints; then run DRC.
7. Perform thermal, EMC, fault-injection and safety validation before prototype release.

Historical firmware pin assignments are evidence only and are NOT copied into the canonical model.
