# ERICA Industrial Controller — Generated Engineering Set

Generated from the canonical manifest.

## Core files

- `ERICA-HARDWARE-MODEL.json` — normalized source model
- `ERICA-HARDWARE-MODEL.md` — architecture and resource report
- `ERICA-FIRMWARE-NODES.json` — node-oriented firmware contract
- `ERICA-SCADA-TAGS.json` — SCADA tag registry
- `ERICA-BOM.csv` — preliminary BOM
- `ERICA-SCHEMATIC-MANIFEST.csv` — intended KiCad sheet structure/connectivity
- `ERICA-MOTHERBOARD.kicad_pcb` — unrouted KiCad PCB scaffold
- `ERICA-VALIDATION.md` — validation and freeze gates

## Architecture

`ThinkPad -> engineering`  
`Pixel/Termux -> remote service`  
`Raspberry Pi/Alpine -> edge/SCADA/gateway`  
`ERICA motherboard -> deterministic PLC-like control`

Power: `230VAC -> certified isolated 24VDC -> 12V -> 5V -> 3V3`

## Critical limitation

The PCB is an architectural scaffold. It deliberately does NOT claim final
component values, final footprints, exact MCU pin numbers, completed nets,
trace widths, clearance, thermal performance, EMC compliance or safety
approval.
