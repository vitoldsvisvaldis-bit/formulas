# -*- coding: utf-8 -*-
# ============================================================================
# AGTECH HUT MASTER — FREECAD PYTHON MACRO
# ============================================================================
# Purpose:
#   System-level concept model of a rural autonomous AgTech / CPS complex.
#
# Core facility:
#   - 40-ft ISO shipping container used as indoor city farm + propagation/
#     seed/selection laboratory.
#   - Roof + perimeter solar canopy.
#   - External water-treatment station.
#   - External air-preparation station.
#   - Electrical / transformer / battery / distribution station.
#   - Edge/data-center module.
#   - 3 x ~1 m3 process tanks: Solution A, Solution B, Filtered Water.
#   - Two initial greenhouses, each 6 x 3 x 3 m.
#   - Detailed aeroponic grow racks, LED lighting, manifolds, pumps and pipes.
#   - Central control / instrumentation architecture.
#   - Expansion pads so the site can grow beyond two greenhouses.
#
# IMPORTANT:
#   This is a concept / architectural engineering model, NOT a stamped
#   construction, electrical or sanitary design. Dimensions and capacities
#   should be verified by a qualified engineer before fabrication/building.
#
# FreeCAD usage:
#   Macro -> Macros -> Create -> paste this file -> Run
#   Tested for standard FreeCAD Python API patterns used in 0.21 / 1.x.
#
# No external files are required.
# ============================================================================

import math
import FreeCAD as App
import Part

try:
    Gui
except NameError:
    Gui = None


# ============================================================================
# MASTER PARAMETERS
# ============================================================================

P = {
    # Site
    "SITE_W": 34_000.0,
    "SITE_D": 24_000.0,
    "GROUND_T": 200.0,

    # 40-ft ISO container (nominal external envelope)
    "CONTAINER_L": 12_192.0,
    "CONTAINER_W": 2_438.0,
    "CONTAINER_H": 2_896.0,
    "CONTAINER_Z": 250.0,

    # Internal lab clearance / floor
    "FLOOR_T": 80.0,

    # Greenhouses
    "GH_L": 6_000.0,
    "GH_W": 3_000.0,
    "GH_H": 3_000.0,
    "GH_WALL_T": 45.0,
    "GH_ROOF_T": 35.0,
    "GH_Z": 250.0,

    # Greenhouse internal grow system
    "RACK_L": 5_100.0,
    "RACK_D": 700.0,
    "RACK_H": 2_250.0,
    "RACK_LEVELS": 4,
    "RACK_COUNT_PER_GH": 4,
    "MIST_NOZZLES_PER_LEVEL": 10,

    # LED strips
    "LED_L": 4_800.0,
    "LED_W": 25.0,
    "LED_H": 15.0,

    # Process tanks ~1 m3 IBC concept
    "TANK_SIZE": 1_000.0,
    "TANK_H": 1_200.0,

    # Service skid envelopes
    "WATER_SKID_L": 3_000.0,
    "WATER_SKID_D": 1_800.0,
    "WATER_SKID_H": 2_250.0,
    "AIR_SKID_L": 2_700.0,
    "AIR_SKID_D": 1_600.0,
    "AIR_SKID_H": 2_100.0,
    "POWER_SKID_L": 3_200.0,
    "POWER_SKID_D": 2_100.0,
    "POWER_SKID_H": 2_400.0,
    "DATA_SKID_L": 3_000.0,
    "DATA_SKID_D": 2_400.0,
    "DATA_SKID_H": 2_600.0,

    # PV
    "PV_L": 2_000.0,
    "PV_W": 1_000.0,
    "PV_GAP": 30.0,
    "PV_TILT_DEG": 0.0,
    "PV_ROOF_CLEARANCE": 1_000.0,
    "PV_CANOPY_HIGH_Z": 4_800.0,
    "PV_CANOPY_OUT": 1_500.0,

    # Pipe sizes (conceptual visual diameters)
    "WATER_PIPE_D": 65.0,
    "NUTRIENT_PIPE_D": 40.0,
    "AIR_PIPE_D": 50.0,

    # Expansion
    "EXPANSION_PAD_L": 6_000.0,
    "EXPANSION_PAD_W": 3_000.0,
}


# ============================================================================
# DOCUMENT / GROUPS
# ============================================================================

DOC_NAME = "AgTechHutMaster"

try:
    App.closeDocument(DOC_NAME)
except Exception:
    pass

DOC = App.newDocument(DOC_NAME)


def group(name, label):
    g = DOC.addObject("App::DocumentObjectGroup", name)
    g.Label = label
    return g


G_SITE = group("00_SITE", "00 — HUT / SITE")
G_CONTAINER = group("01_CONTAINER", "01 — 40FT INDOOR FARM + LAB")
G_GREENHOUSES = group("02_GREENHOUSES", "02 — GREENHOUSES")
G_AEROPONICS = group("03_AEROPONICS", "03 — AEROPONICS / IRRIGATION")
G_LED = group("04_LED", "04 — LED LIGHTING")
G_WATER = group("05_WATER", "05 — WATER TREATMENT + 3 TANKS")
G_AIR = group("06_AIR", "06 — AIR PREPARATION")
G_POWER = group("07_POWER", "07 — POWER / TRANSFORMER / BATTERY")
G_DATA = group("08_DATA", "08 — SERVER / EDGE COMPUTE")
G_SOLAR = group("09_SOLAR", "09 — SOLAR PV ROOF + CANOPIES")
G_CONTROL = group("10_CONTROL", "10 — CONTROL / CPS")
G_NETWORKS = group("11_NETWORKS", "11 — UTILITY NETWORKS")
G_EXPANSION = group("12_EXPANSION", "12 — FUTURE GREENHOUSE EXPANSION")
G_SPEC = group("13_ENGINEERING", "13 — ENGINEERING MANIFEST")


# ============================================================================
# COLORS
# ============================================================================

C = {
    "ground": (0.32, 0.38, 0.28),
    "water": (0.20, 0.45, 0.68),
    "container": (0.18, 0.20, 0.23),
    "container2": (0.27, 0.29, 0.32),
    "glass": (0.62, 0.82, 0.88),
    "frame": (0.35, 0.38, 0.42),
    "plant": (0.18, 0.48, 0.20),
    "leaf": (0.25, 0.62, 0.28),
    "nutrient_a": (0.72, 0.56, 0.18),
    "nutrient_b": (0.45, 0.25, 0.70),
    "filtered": (0.25, 0.55, 0.78),
    "steel": (0.55, 0.57, 0.60),
    "dark": (0.12, 0.13, 0.15),
    "white": (0.82, 0.84, 0.86),
    "led": (0.72, 0.30, 0.76),
    "battery": (0.28, 0.48, 0.30),
    "transformer": (0.55, 0.50, 0.42),
    "server": (0.10, 0.13, 0.17),
    "pipe_water": (0.15, 0.45, 0.75),
    "pipe_air": (0.78, 0.80, 0.82),
    "pipe_nutrient": (0.68, 0.43, 0.12),
    "safety": (0.75, 0.18, 0.10),
    "cable": (0.10, 0.10, 0.11),
}


def set_color(obj, rgb, transparency=None):
    obj.ViewObject.ShapeColor = rgb
    if transparency is not None:
        obj.ViewObject.Transparency = int(transparency)


def add_feature(name, shape, parent, label=None, rgb=None, transparency=None):
    obj = DOC.addObject("PartDesign::Feature", name)
    obj.Label = label or name
    obj.Shape = shape
    parent.addObject(obj)
    if rgb is not None:
        set_color(obj, rgb, transparency)
    return obj


def box(name, x, y, z, sx, sy, sz, parent, label=None, rgb=None, transparency=None):
    return add_feature(
        name,
        Part.makeBox(sx, sy, sz, App.Vector(x, y, z)),
        parent,
        label,
        rgb,
        transparency,
    )


def cyl(name, x, y, z, radius, height, parent, label=None, rgb=None, direction=None):
    if direction is None:
        direction = App.Vector(0, 0, 1)
    return add_feature(
        name,
        Part.makeCylinder(radius, height, App.Vector(x, y, z), direction),
        parent,
        label,
        rgb,
    )


def pipe_between(name, p1, p2, dia, parent, rgb=None, label=None):
    p1 = App.Vector(*p1)
    p2 = App.Vector(*p2)
    vec = p2.sub(p1)
    length = vec.Length
    if length <= 0:
        return None
    shape = Part.makeCylinder(dia / 2.0, length, p1, vec)
    return add_feature(name, shape, parent, label or name, rgb or C["steel"])


def rounded_box(w, d, h, r):
    # robust rounded solid built from overlapping boxes + cylinders
    core1 = Part.makeBox(w - 2*r, d, h, App.Vector(-w/2+r, -d/2, 0))
    core2 = Part.makeBox(w, d - 2*r, h, App.Vector(-w/2, -d/2+r, 0))
    shape = core1.fuse(core2)
    for x in (-w/2+r, w/2-r):
        for y in (-d/2+r, d/2-r):
            shape = shape.fuse(Part.makeCylinder(r, h, App.Vector(x, y, 0)))
    return shape


def capsule(length, diameter, height, x, y, z):
    r = diameter / 2.0
    center = Part.makeBox(
        max(length - 2*r, 0.1), diameter, height,
        App.Vector(x - length/2 + r, y-r, z)
    )
    c1 = Part.makeCylinder(r, height, App.Vector(x-length/2+r, y, z))
    c2 = Part.makeCylinder(r, height, App.Vector(x+length/2-r, y, z))
    return center.fuse(c1).fuse(c2)


def label_object(text, x, y, z, size=70, parent=G_SITE):
    # 3D text is intentionally optional because font paths vary across OSes.
    obj = DOC.addObject("App::FeaturePython", "Label_" + text.replace(" ", "_"))
    obj.Label = text
    obj.addProperty("App::PropertyString", "Text", "Presentation")
    obj.Text = text
    obj.addProperty("App::PropertyLength", "X", "Presentation")
    obj.X = x
    obj.addProperty("App::PropertyLength", "Y", "Presentation")
    obj.Y = y
    obj.addProperty("App::PropertyLength", "Z", "Presentation")
    obj.Z = z
    obj.addProperty("App::PropertyLength", "Size", "Presentation")
    obj.Size = size
    parent.addObject(obj)
    return obj


# ============================================================================
# SITE / RURAL HUT CONTEXT
# ============================================================================

site = box(
    "SiteGround", -P["SITE_W"]/2, -P["SITE_D"]/2, 0,
    P["SITE_W"], P["SITE_D"], P["GROUND_T"],
    G_SITE, "SITE — rural hut development pad", C["ground"]
)

# Simple lake representation
lake = rounded_box(8_000, 6_000, 50, 1_200)
lake.translate(App.Vector(11_000, 5_500, P["GROUND_T"] + 10))
lake_obj = add_feature("Lake", lake, G_SITE, "SITE — lake / water body", C["water"], 15)

# Simple access road
road = box(
    "AccessRoad",
    -P["SITE_W"]/2,
    -11_000,
    P["GROUND_T"],
    P["SITE_W"],
    2_500,
    70,
    G_SITE,
    "SITE — service access",
    (0.20, 0.20, 0.20)
)

# Trees / forest context intentionally omitted: clean industrial site layout.


# ============================================================================
# CORE 40-FT CONTAINER
# ============================================================================

CL = P["CONTAINER_L"]
CW = P["CONTAINER_W"]
CH = P["CONTAINER_H"]
CZ = P["CONTAINER_Z"]

# container body
container_shell = rounded_box(CL, CW, CH, 120)
container_shell.translate(App.Vector(0, 0, CZ))
container = add_feature(
    "FortyFootContainer",
    container_shell,
    G_CONTAINER,
    "40FT CONTAINER — CITY FARM / PROPAGATION LAB",
    C["container"],
    5
)

# floor platform
floor = box(
    "LabFloor",
    -CL/2+100, -CW/2+100, CZ+100,
    CL-200, CW-200, P["FLOOR_T"],
    G_CONTAINER, "LAB — sanitary raised floor", C["container2"]
)

# visually open one long side using an internal panel wall representation rather
# than boolean cuts; this keeps the macro stable and the internals visible.
# Internal zoning partitions
zone_x = [-4_900, -1_800, 1_300, 4_250]
for i, x in enumerate(zone_x):
    box(
        f"ZonePartition{i+1}", x, -CW/2+120, CZ+220,
        45, CW-240, CH-320,
        G_CONTAINER, f"LAB ZONE PARTITION {i+1}", C["frame"], 55
    )

# Internal lab zones / workbenches
lab_zones = [
    (-5_500, "PROPAGATION LAB — CUTTINGS"),
    (-2_400, "SEED BANK / GERMINATION"),
    (700, "SELECTION / PHENOTYPING"),
    (3_800, "SANITATION / PACKOUT"),
]
for idx, (x, title) in enumerate(lab_zones, start=1):
    box(
        f"Bench{idx}", x, -700, CZ+450,
        2_200, 650, 850,
        G_CONTAINER, title, C["steel"]
    )
    # overhead rack
    box(
        f"BenchShelf{idx}", x+150, -650, CZ+1_550,
        1_900, 550, 60,
        G_CONTAINER, title + " — overhead shelf", C["frame"]
    )

# Propagation racks (inside container)
for rack in range(3):
    x = -5_200 + rack*2_100
    for level in range(4):
        z = CZ + 500 + level*470
        box(
            f"PropagationShelf_{rack+1}_{level+1}",
            x, -900, z,
            1_700, 550, 55,
            G_CONTAINER,
            f"PROPAGATION RACK {rack+1} / LEVEL {level+1}",
            C["steel"]
        )
        # LED bar under each level
        box(
            f"PropagationLED_{rack+1}_{level+1}",
            x+120, -860, z-70,
            1_450, 40, 35,
            G_LED,
            f"LAB LED {rack+1}.{level+1}",
            C["led"]
        )

# Seed cabinet / selection inspection block
seedcab = box(
    "SeedCabinet",
    2_100, 400, CZ+320,
    1_150, 480, 1_800,
    G_CONTAINER, "LAB — seed material cabinet", C["container2"]
)

selection = box(
    "SelectionBench",
    3_450, -650, CZ+450,
    1_400, 700, 850,
    G_CONTAINER, "LAB — selection / phenotyping bench", C["steel"]
)

# Internal local controller cabinet
controller_box = box(
    "LocalControllerCabinet",
    5_050, 250, CZ+300,
    850, 900, 1_900,
    G_CONTROL, "CONTROL — container local PLC / safety I-O", C["dark"]
)

# Interior lighting / circulation strip
box(
    "LabMainLED",
    -CL/2+500, -40, CZ+2_450,
    CL-1_000, 160, 35,
    G_LED, "LAB — main LED service strip", C["led"]
)


# ============================================================================
# GREENHOUSE BUILDER
# ============================================================================

def build_greenhouse(number, cx, cy, label_prefix):
    GH_L = P["GH_L"]
    GH_W = P["GH_W"]
    GH_H = P["GH_H"]
    z0 = P["GH_Z"]

    x0 = cx - GH_L/2
    y0 = cy - GH_W/2

    # Floor slab
    box(
        f"GH{number}_Floor", x0, y0, z0,
        GH_L, GH_W, 100,
        G_GREENHOUSES,
        f"{label_prefix} — floor slab",
        (0.45, 0.45, 0.43)
    )

    # Uprights
    frame_z = z0 + 100
    for x in (x0, x0+GH_L/2, x0+GH_L):
        for y in (y0, y0+GH_W):
            box(
                f"GH{number}_U_{round(x)}_{round(y)}",
                x-35, y-35, frame_z,
                70, 70, GH_H,
                G_GREENHOUSES,
                f"{label_prefix} — structural post",
                C["frame"]
            )

    # Side glazing
    box(
        f"GH{number}_GlassSideA", x0, y0, frame_z,
        GH_L, P["GH_WALL_T"], GH_H,
        G_GREENHOUSES,
        f"{label_prefix} — transparent wall A",
        C["glass"], 78
    )
    box(
        f"GH{number}_GlassSideB", x0, y0+GH_W-P["GH_WALL_T"], frame_z,
        GH_L, P["GH_WALL_T"], GH_H,
        G_GREENHOUSES,
        f"{label_prefix} — transparent wall B",
        C["glass"], 78
    )
    box(
        f"GH{number}_GlassEndA", x0, y0, frame_z,
        P["GH_WALL_T"], GH_W, GH_H,
        G_GREENHOUSES,
        f"{label_prefix} — end wall A",
        C["glass"], 78
    )
    box(
        f"GH{number}_GlassEndB", x0+GH_L-P["GH_WALL_T"], y0, frame_z,
        P["GH_WALL_T"], GH_W, GH_H,
        G_GREENHOUSES,
        f"{label_prefix} — end wall B",
        C["glass"], 78
    )

    # Gable-like roof beams
    roof_z = frame_z + GH_H
    for x in [x0, x0+GH_L/2, x0+GH_L]:
        box(
            f"GH{number}_RoofBeam_{round(x)}",
            x-35, y0-35, roof_z,
            70, GH_W+70, 70,
            G_GREENHOUSES,
            f"{label_prefix} — roof beam",
            C["frame"]
        )

    # Roof glazing planes
    roof = box(
        f"GH{number}_Roof", x0, y0, roof_z,
        GH_L, GH_W, P["GH_ROOF_T"],
        G_GREENHOUSES,
        f"{label_prefix} — roof glazing",
        C["glass"], 82
    )

    # Central service manifold / skid
    pump_x = x0 + GH_L/2 - 350
    pump_y = y0 + 120
    pump_z = z0 + 120
    box(
        f"GH{number}_PumpSkid", pump_x, pump_y, pump_z,
        700, 650, 550,
        G_AEROPONICS,
        f"{label_prefix} — aeroponic pump skid",
        C["steel"]
    )
    cyl(
        f"GH{number}_PumpMotor", pump_x+350, pump_y+325, pump_z+550,
        130, 220, G_AEROPONICS,
        f"{label_prefix} — high-pressure pump motor",
        C["dark"]
    )

    # Main growing racks along greenhouse length.
    rack_y_positions = [
        y0 + 300,
        y0 + 1_060,
        y0 + 1_940,
        y0 + 2_700 - P["RACK_D"],
    ]

    level_pitch = P["RACK_H"] / (P["RACK_LEVELS"]-1)

    for r_index, ry in enumerate(rack_y_positions, start=1):
        rack_x = x0 + 450
        rack_base_z = z0 + 180

        # Posts
        for rx in [rack_x, rack_x + P["RACK_L"]]:
            for rz_side in [0, P["RACK_D"]]:
                box(
                    f"GH{number}_RackPost_{r_index}_{rx}_{rz_side}",
                    rx-25, ry+rz_side-25, rack_base_z,
                    50, 50, P["RACK_H"],
                    G_AEROPONICS,
                    f"{label_prefix} — rack {r_index} post",
                    C["frame"]
                )

        for level in range(P["RACK_LEVELS"]):
            zz = rack_base_z + level*level_pitch
            box(
                f"GH{number}_RackShelf_{r_index}_{level+1}",
                rack_x, ry, zz,
                P["RACK_L"], P["RACK_D"], 45,
                G_AEROPONICS,
                f"{label_prefix} — rack {r_index}, level {level+1}",
                C["white"]
            )

            # Aeroponic mist chamber / plant site line under shelf
            pipe_between(
                f"GH{number}_Header_{r_index}_{level+1}",
                (rack_x+100, ry+P["RACK_D"]/2, zz+45),
                (rack_x+P["RACK_L"]-100, ry+P["RACK_D"]/2, zz+45),
                P["NUTRIENT_PIPE_D"],
                G_AEROPONICS,
                C["pipe_nutrient"],
                f"{label_prefix} — nutrient header"
            )

            # 10 conceptual nozzle / plant sites
            for n in range(P["MIST_NOZZLES_PER_LEVEL"]):
                nx = rack_x + 180 + n*(P["RACK_L"]-360)/(P["MIST_NOZZLES_PER_LEVEL"]-1)
                nozzle = cyl(
                    f"GH{number}_Nozzle_{r_index}_{level+1}_{n+1}",
                    nx, ry+P["RACK_D"]/2, zz+45,
                    18, 50,
                    G_AEROPONICS,
                    f"{label_prefix} — atomizing nozzle",
                    C["nutrient_a"]
                )

            # LED bar above each crop level
            led_z = zz + 190
            box(
                f"GH{number}_LED_{r_index}_{level+1}",
                rack_x+150, ry+40, led_z,
                P["LED_L"], P["LED_W"], P["LED_H"],
                G_LED,
                f"{label_prefix} — LED grow bar {r_index}.{level+1}",
                C["led"]
            )

        # Plants: repeated simplified leaf masses at top-side positions.
        for n in range(8):
            px = rack_x + 300 + n*(P["RACK_L"]-600)/7
            py = ry + P["RACK_D"]/2
            pz = rack_base_z + P["RACK_H"] + 70
            stem = cyl(
                f"GH{number}_PlantStem_{r_index}_{n+1}",
                px, py, pz,
                18, 160, G_AEROPONICS,
                f"{label_prefix} — crop stem",
                C["plant"]
            )
            # small leaf blocks around stem
            for leaf_i, dx in enumerate((-55, 0, 55), start=1):
                box(
                    f"GH{number}_Leaf_{r_index}_{n+1}_{leaf_i}",
                    px+dx-35, py-80, pz+55 + leaf_i*18,
                    70, 160, 25,
                    G_AEROPONICS,
                    f"{label_prefix} — crop canopy",
                    C["leaf"]
                )

    # Header vertical riser
    pipe_between(
        f"GH{number}_MainRiser",
        (pump_x+350, pump_y+325, z0+650),
        (pump_x+350, pump_y+325, roof_z),
        P["NUTRIENT_PIPE_D"]+10,
        G_AEROPONICS,
        C["pipe_nutrient"],
        f"{label_prefix} — vertical nutrient riser"
    )

    # Air distribution duct / fan
    fan_x = x0 + GH_L - 550
    fan_y = y0 + GH_W/2
    cyl(
        f"GH{number}_AirFan", fan_x, fan_y, z0+GH_H-650,
        230, 300, G_AIR,
        f"{label_prefix} — circulation fan",
        C["dark"]
    )

    # Return drain to lower manifold
    pipe_between(
        f"GH{number}_DrainMain",
        (x0+GH_L/2, y0+GH_W/2, z0+140),
        (x0+GH_L/2, y0+GH_W+300, z0+140),
        P["WATER_PIPE_D"],
        G_AEROPONICS,
        C["pipe_water"],
        f"{label_prefix} — nutrient return/drain"
    )

    return {
        "x0": x0, "y0": y0, "z0": z0,
        "roof_z": roof_z,
        "center": (cx, cy),
        "pump": (pump_x+350, pump_y+325, z0+650),
    }


# Place two greenhouses beyond the east-side water/air utility corridor.
GH1 = build_greenhouse(1, 12_500, -2_200, "GREENHOUSE 01")
GH2 = build_greenhouse(2, 12_500,  2_200, "GREENHOUSE 02")


# ============================================================================
# WATER TREATMENT STATION + 3 x 1m3 TANKS
# ============================================================================

water_x = 7_600
water_y = 1_450
water_z = P["GROUND_T"] + 100

water_shell = rounded_box(
    P["WATER_SKID_L"], P["WATER_SKID_D"], P["WATER_SKID_H"], 120
)
water_shell.translate(App.Vector(water_x, water_y, water_z))
add_feature(
    "WaterTreatmentSkid",
    water_shell,
    G_WATER,
    "WATER — treatment station",
    C["container2"],
    12
)

# Filter columns
for i, (dx, label) in enumerate([
    (500, "SEDIMENT FILTER"),
    (1_000, "CARBON FILTER"),
    (1_500, "MEMBRANE / RO"),
], start=1):
    cyl(
        f"WaterFilter{i}", water_x+dx, water_y+350, water_z+250,
        150, 1_200, G_WATER, label, C["steel"]
    )

# UV / final polishing block
box(
    "UVPolisher", water_x+2_050, water_y+200, water_z+450,
    500, 500, 650,
    G_WATER, "WATER — UV / final polishing", C["dark"]
)

# Three 1m3 IBC concept tanks near the water station and greenhouse production zone.
mix_node = (10_300, 4_350, water_z+1_200)
tank_positions = [
    (9_300, 4_400, "TANK 01 — SOLUTION A", C["nutrient_a"]),
    (10_650, 4_400, "TANK 02 — SOLUTION B", C["nutrient_b"]),
    (12_000, 4_400, "TANK 03 — FILTERED WATER", C["filtered"]),
]

for i, (tx, ty, label, rgb) in enumerate(tank_positions, start=1):
    # IBC cage
    cage = box(
        f"Tank{i}Cage", tx, ty, water_z,
        P["TANK_SIZE"], P["TANK_SIZE"], P["TANK_H"],
        G_WATER, label + " — cage", C["frame"], 35
    )
    tank = box(
        f"Tank{i}Body", tx+80, ty+80, water_z+80,
        P["TANK_SIZE"]-160, P["TANK_SIZE"]-160, P["TANK_H"]-160,
        G_WATER, label, rgb, 25
    )
    cyl(
        f"Tank{i}Outlet", tx+P["TANK_SIZE"]/2, ty+P["TANK_SIZE"]/2, water_z+20,
        55, 100, G_WATER, label + " — outlet", C["steel"]
    )

# Tank outlets feed the nearby mixing / dosing skid.
for i, (tx, ty, label, rgb) in enumerate(tank_positions, start=1):
    pipe_between(
        f"Tank{i}ToMixer",
        (tx + P["TANK_SIZE"]/2, ty + P["TANK_SIZE"]/2, water_z + 120),
        mix_node,
        P["NUTRIENT_PIPE_D"],
        G_NETWORKS,
        C["pipe_nutrient"],
        f"WATER — {label} to dosing manifold"
    )

# Raw-water intake from the nearby lake / source zone to treatment.
pipe_between(
    "RawWaterIntake",
    (8_000, 2_500, water_z + 120),
    (water_x + 1_200, water_y + 900, water_z + 450),
    P["WATER_PIPE_D"],
    G_NETWORKS,
    C["pipe_water"],
    "WATER — raw water intake to treatment"
)

# Nutrient mixing station
box(
    "NutrientMixingStation", 9_500, 3_950, water_z+150,
    1_600, 900, 1_200,
    G_WATER, "WATER — nutrient mixing / dosing", C["dark"]
)
for i, x in enumerate([9_800, 10_200, 10_600], start=1):
    cyl(
        f"DosingPump{i}", x, 4_400, water_z+1_350,
        75, 180, G_WATER, f"DOSING PUMP {i}", C["steel"]
    )

# Water pipes to greenhouses
pipe_between(
    "WaterMainToGH1",
    mix_node,
    (GH1["pump"][0], GH1["pump"][1], GH1["pump"][2]),
    P["WATER_PIPE_D"], G_NETWORKS, C["pipe_water"], "WATER — main feed GH1"
)
pipe_between(
    "WaterMainToGH2",
    mix_node,
    (GH2["pump"][0], GH2["pump"][1], GH2["pump"][2]),
    P["WATER_PIPE_D"], G_NETWORKS, C["pipe_water"], "WATER — main feed GH2"
)


# ============================================================================
# AIR PREPARATION STATION
# ============================================================================

air_x = 7_600
air_y = -1_650
air_z = P["GROUND_T"] + 100

air_shell = rounded_box(
    P["AIR_SKID_L"], P["AIR_SKID_D"], P["AIR_SKID_H"], 100
)
air_shell.translate(App.Vector(air_x, air_y, air_z))
add_feature(
    "AirPreparationSkid",
    air_shell,
    G_AIR,
    "AIR — preparation station",
    C["container2"],
    10
)

# compressor + receiver
box(
    "AirCompressor",
    air_x+250, air_y+200, air_z+200,
    850, 900, 750,
    G_AIR, "AIR — compressor", C["steel"]
)
cyl(
    "AirReceiver",
    air_x+1_950, air_y+800, air_z+250,
    420, 1_250,
    G_AIR, "AIR — receiver vessel (concept)", C["steel"],
    direction=App.Vector(1, 0, 0)
)
for i, label in enumerate([
    "AIR — particulate filter",
    "AIR — coalescing filter",
    "AIR — dryer",
    "AIR — regulator"
], start=1):
    box(
        f"AirTreatment{i}",
        air_x+1_000, air_y+150+i*280, air_z+1_000,
        550, 280, 350,
        G_AIR, label, C["white"]
    )

# Main compressed-air line to both greenhouses
air_node = (air_x+1_300, air_y, air_z+1_300)
pipe_between(
    "AirMainGH1", air_node,
    (GH1["center"][0], GH1["center"][1], GH1["roof_z"]-400),
    P["AIR_PIPE_D"], G_NETWORKS, C["pipe_air"], "AIR — greenhouse 01 supply"
)
pipe_between(
    "AirMainGH2", air_node,
    (GH2["center"][0], GH2["center"][1], GH2["roof_z"]-400),
    P["AIR_PIPE_D"], G_NETWORKS, C["pipe_air"], "AIR — greenhouse 02 supply"
)


# ============================================================================
# POWER / TRANSFORMER / BATTERIES / DISTRIBUTION
# ============================================================================

power_x = -9_500
power_y = 1_150
power_z = P["GROUND_T"] + 100

power_shell = rounded_box(
    P["POWER_SKID_L"], P["POWER_SKID_D"], P["POWER_SKID_H"], 120
)
power_shell.translate(App.Vector(power_x, power_y, power_z))
add_feature(
    "PowerSkid",
    power_shell,
    G_POWER,
    "POWER — transformer / battery / electrical room",
    C["container2"],
    8
)

# transformer
box(
    "Transformer",
    power_x+200, power_y+250, power_z+250,
    1_000, 1_200, 1_500,
    G_POWER, "POWER — distribution transformer", C["transformer"]
)

# battery cabinets
for i in range(4):
    bx = power_x+1_450+i*390
    b = box(
        f"BatteryCabinet{i+1}",
        bx, power_y+300, power_z+200,
        320, 1_500, 1_800,
        G_POWER, f"BATTERY CABINET {i+1} — LiFePO4 concept", C["battery"]
    )

# Main electrical switchboard / MCC
switchboard = box(
    "MainSwitchboard",
    power_x+200, power_y+1_650, power_z+350,
    2_600, 400, 1_650,
    G_POWER, "POWER — main LV switchboard / MCC", C["dark"]
)

# breaker / meter modules
for i in range(8):
    box(
        f"Breaker{i+1}",
        power_x+350+i*280, power_y+1_630, power_z+650,
        180, 60, 350,
        G_POWER, f"POWER — outgoing feeder {i+1}", C["steel"]
    )

# Power distribution to core and greenhouses
main_bus = (power_x+1_600, power_y+1_000, power_z+1_900)
pipe_between(
    "PowerMainContainer",
    main_bus,
    (5_500, 0, CZ+2_200),
    90, G_NETWORKS, C["cable"], "POWER — container feeder"
)
pipe_between(
    "PowerMainGH1",
    main_bus,
    (GH1["center"][0], GH1["center"][1], GH1["roof_z"]-200),
    75, G_NETWORKS, C["cable"], "POWER — greenhouse 01 feeder"
)
pipe_between(
    "PowerMainGH2",
    main_bus,
    (GH2["center"][0], GH2["center"][1], GH2["roof_z"]-200),
    75, G_NETWORKS, C["cable"], "POWER — greenhouse 02 feeder"
)


# ============================================================================
# DATA CENTER / SERVER / EDGE NODE
# ============================================================================

data_x = -9_500
data_y = -1_500
data_z = P["GROUND_T"] + 100

data_shell = rounded_box(
    P["DATA_SKID_L"], P["DATA_SKID_D"], P["DATA_SKID_H"], 100
)
data_shell.translate(App.Vector(data_x, data_y, data_z))
add_feature(
    "DataCenterModule",
    data_shell,
    G_DATA,
    "DATA CENTER — local edge / historian / orchestration",
    C["container"],
    10
)

# Server racks
for r in range(4):
    rack = box(
        f"ServerRack{r+1}",
        data_x+250+r*650, data_y+350, data_z+200,
        500, 1_450, 2_050,
        G_DATA, f"SERVER RACK {r+1}", C["server"]
    )
    # U-space style details / LEDs
    for u in range(8):
        box(
            f"ServerLED_{r+1}_{u+1}",
            data_x+360+r*650, data_y+300, data_z+450+u*170,
            20, 60, 25,
            G_DATA, f"SERVER STATUS {r+1}.{u+1}", C["led"]
        )

# Network/security cabinet
box(
    "NetworkCabinet",
    data_x+2_700, data_y+400, data_z+250,
    250, 1_300, 1_900,
    G_DATA, "NETWORK — firewall / switch / router", C["dark"]
)

# Local HMI / operator desk
box(
    "OperatorDesk",
    data_x+400, data_y+1_850, data_z+250,
    1_800, 550, 850,
    G_DATA, "OPS — local control desk", C["steel"]
)
box(
    "OperatorDisplay",
    data_x+700, data_y+2_050, data_z+1_100,
    900, 80, 550,
    G_DATA, "OPS — HMI / SCADA display", C["dark"]
)


# ============================================================================
# CENTRAL CONTROL / CPS ARCHITECTURE
# ============================================================================

# central control node between container and utilities
control_x, control_y, control_z = -750, 2_050, P["GROUND_T"] + 300
box(
    "CPSControlCabinet",
    control_x, control_y, control_z,
    1_500, 650, 1_900,
    G_CONTROL, "CONTROL — CPS master / PLC safety / I-O", C["dark"]
)

# local control stack modules
for i, label in enumerate([
    "PLC / safety controller",
    "Edge compute",
    "Protocol gateway",
    "UPS / control power",
    "Remote I/O"
], start=1):
    box(
        f"ControlModule{i}",
        control_x+180, control_y+100, control_z+150+i*300,
        1_140, 350, 180,
        G_CONTROL, "CONTROL — " + label, C["steel"]
    )

# control network ring concept
control_nodes = [
    (control_x+750, control_y+300, control_z+1_200),
    (5_500, 0, CZ+2_100),
    (data_x+1_500, data_y+1_150, data_z+1_700),
    (water_x+1_200, water_y+900, water_z+1_700),
    (air_x+1_200, air_y+800, air_z+1_500),
    (power_x+1_600, power_y+1_100, power_z+1_800),
]
for i in range(len(control_nodes)):
    p1 = control_nodes[i]
    p2 = control_nodes[(i+1) % len(control_nodes)]
    pipe_between(
        f"ControlRing{i+1}", p1, p2, 45, G_NETWORKS,
        C["cable"], "CONTROL — industrial Ethernet / fiber backbone"
    )


# ============================================================================
# SOLAR PV — RAISED + HORIZONTAL STRUCTURE
# ============================================================================

# Panels are deliberately lifted above the roof on a steel subframe.
# PV tilt is set to 0 degrees: roof and perimeter arrays are horizontal.

def add_pv_panel(name, x, y, z, length, width, tilt_deg, parent, label,
                 axis="X"):
    # Build panel around its local origin so rotation happens around its center.
    panel = Part.makeBox(
        length, width, 35,
        App.Vector(-length/2, -width/2, -17.5)
    )
    obj = add_feature(name, panel, parent, label, (0.06, 0.12, 0.24))

    if axis == "X":
        rotation = App.Rotation(App.Vector(1, 0, 0), tilt_deg)
    else:
        rotation = App.Rotation(App.Vector(0, 1, 0), tilt_deg)

    obj.Placement = App.Placement(
        App.Vector(x, y, z),
        rotation
    )
    return obj


def add_steel_beam(name, p1, p2, dia=60.0):
    pipe_between(name, p1, p2, dia, G_SOLAR, C["frame"],
                 "SOLAR — structural rail")


roof_z = CZ + CH + P["PV_ROOF_CLEARANCE"]
pv_count = 0

# --------------------------------------------------------------------------
# RAISED ROOF ARRAY
# --------------------------------------------------------------------------
# 6 x 2 modules.  The array is centered on the 40-ft container roof.

roof_centers_x = []
for ix in range(6):
    x = -CL/2 + 1_050 + ix * 1_980
    roof_centers_x.append(x)

roof_centers_y = [-520.0, 520.0]

for ix, x in enumerate(roof_centers_x, start=1):
    for iy, y in enumerate(roof_centers_y, start=1):
        add_pv_panel(
            f"RoofPV_{ix}_{iy}",
            x, y, roof_z,
            P["PV_L"] - 80,
            P["PV_W"] - 80,
            P["PV_TILT_DEG"],
            G_SOLAR,
            "SOLAR — raised roof PV horizontal",
            axis="X"
        )
        pv_count += 1

# Roof mounting columns + rails.
for i, x in enumerate([-CL/2 + 350, 0, CL/2 - 350], start=1):
    for j, y in enumerate([-CW/2 + 160, CW/2 - 160], start=1):
        box(
            f"RoofPVPost_{i}_{j}",
            x - 40, y - 40, CZ + CH,
            80, 80, P["PV_ROOF_CLEARANCE"] - 50,
            G_SOLAR,
            "SOLAR — raised roof support",
            C["frame"]
        )

add_steel_beam(
    "RoofPVRailNorth",
    (-CL/2+300, -CW/2+160, roof_z-30),
    ( CL/2-300, -CW/2+160, roof_z-30),
    55
)
add_steel_beam(
    "RoofPVRailSouth",
    (-CL/2+300, CW/2-160, roof_z-30),
    ( CL/2-300, CW/2-160, roof_z-30),
    55
)

# --------------------------------------------------------------------------
# PERIMETER PV CANOPIES
# --------------------------------------------------------------------------
# Long-side canopies are raised and horizontal.
# Each side receives one row of 6 panels.

canopy_high = P["PV_CANOPY_HIGH_Z"]
canopy_out = P["PV_CANOPY_OUT"]

# South canopy: outer edge is lower toward negative Y.
south_y = -(CW/2 + canopy_out/2)
for ix in range(6):
    x = -CL/2 + 1_050 + ix * 1_980
    add_pv_panel(
        f"CanopyPV_S_{ix+1}",
        x, south_y, canopy_high,
        P["PV_L"] - 80,
        P["PV_W"] - 80,
        P["PV_TILT_DEG"],
        G_SOLAR,
        "SOLAR — south canopy horizontal PV",
        axis="X"
    )
    pv_count += 1

# North canopy: mirrored slope.
north_y = CW/2 + canopy_out/2
for ix in range(6):
    x = -CL/2 + 1_050 + ix * 1_980
    add_pv_panel(
        f"CanopyPV_N_{ix+1}",
        x, north_y, canopy_high,
        P["PV_L"] - 80,
        P["PV_W"] - 80,
        -P["PV_TILT_DEG"],
        G_SOLAR,
        "SOLAR — north canopy horizontal PV",
        axis="X"
    )
    pv_count += 1

# End canopies: use one horizontal panel per end.
end_y = 0.0
west_x = -(CL/2 + canopy_out/2)
east_x = CL/2 + canopy_out/2

add_pv_panel(
    "CanopyPV_W_1",
    west_x, end_y, canopy_high,
    P["PV_W"] - 80,
    P["PV_L"] - 80,
    -P["PV_TILT_DEG"],
    G_SOLAR,
    "SOLAR — west end canopy horizontal PV",
    axis="Y"
)
pv_count += 1

add_pv_panel(
    "CanopyPV_E_1",
    east_x, end_y, canopy_high,
    P["PV_W"] - 80,
    P["PV_L"] - 80,
    P["PV_TILT_DEG"],
    G_SOLAR,
    "SOLAR — east end canopy horizontal PV",
    axis="Y"
)
pv_count += 1

# --------------------------------------------------------------------------
# CANOPY STRUCTURE
# --------------------------------------------------------------------------
# Outer posts are tall enough to create a usable covered service / walkway.
# The beams visualize a sloped steel support frame.

post_xy = []
for x in [-(CL/2 + canopy_out), -CL/2 + 1_000, 0,
          CL/2 - 1_000, CL/2 + canopy_out]:
    for y in [-(CW/2 + canopy_out), CW/2 + canopy_out]:
        post_xy.append((x, y))

for i, (x, y) in enumerate(post_xy, start=1):
    box(
        f"PVCanopyPost{i}",
        x - 50, y - 50, CZ,
        100, 100, canopy_high - 250 - CZ,
        G_SOLAR,
        f"SOLAR — canopy post {i}",
        C["frame"]
    )

# High-side rails adjacent to the container.
add_steel_beam(
    "CanopyRailSouthHigh",
    (-CL/2, -CW/2, canopy_high + 90),
    ( CL/2, -CW/2, canopy_high + 90),
    70
)
add_steel_beam(
    "CanopyRailNorthHigh",
    (-CL/2, CW/2, canopy_high + 90),
    ( CL/2, CW/2, canopy_high + 90),
    70
)

# Horizontal outside rails: same elevation as the high rail.
lower_z = canopy_high

add_steel_beam(
    "CanopyRailSouthLow",
    (-CL/2, -(CW/2 + canopy_out), lower_z),
    ( CL/2, -(CW/2 + canopy_out), lower_z),
    70
)
add_steel_beam(
    "CanopyRailNorthLow",
    (-CL/2, CW/2 + canopy_out, lower_z),
    ( CL/2, CW/2 + canopy_out, lower_z),
    70
)

# Short end rails under the end-canopy panels.
add_steel_beam(
    "CanopyRailWest",
    (west_x, -P["PV_L"]/2, lower_z),
    (west_x,  P["PV_L"]/2, lower_z),
    70
)
add_steel_beam(
    "CanopyRailEast",
    (east_x, -P["PV_L"]/2, lower_z),
    (east_x,  P["PV_L"]/2, lower_z),
    70
)

print(f"Solar geometry: raised roof +{P['PV_ROOF_CLEARANCE']:.0f} mm, tilt {P['PV_TILT_DEG']:.1f} deg")
print(f"Canopy elevation: {canopy_high:.0f} mm, outer edge: {lower_z:.0f} mm")


# ============================================================================
# UTILITY CROSS-CONNECTIONS
# ============================================================================

# Water return from both greenhouses toward treatment / recovery.
return_node = (9_250, 4_150, water_z+100)
pipe_between(
    "GH1Return", (GH1["x0"]+P["GH_L"]/2, GH1["y0"]+P["GH_W"]+450, GH1["z0"]+120),
    return_node, P["WATER_PIPE_D"], G_NETWORKS, C["pipe_water"],
    "WATER — GH01 return / recovery"
)
pipe_between(
    "GH2Return", (GH2["x0"]+P["GH_L"]/2, GH2["y0"]+P["GH_W"]+450, GH2["z0"]+120),
    return_node, P["WATER_PIPE_D"], G_NETWORKS, C["pipe_water"],
    "WATER — GH02 return / recovery"
)

# Container utility corridors: water + air on east side; power/data on west side.
pipe_between(
    "ContainerWaterService",
    (0, CW/2+100, CZ+800),
    (water_x+1_500, water_y+1_000, water_z+1_300),
    55, G_NETWORKS, C["pipe_water"], "SERVICES — container water connection"
)
pipe_between(
    "ContainerAirService",
    (CL/2+100, -250, CZ+1_200),
    (air_x+1_250, air_y+750, air_z+1_450),
    45, G_NETWORKS, C["pipe_air"], "SERVICES — container air connection"
)


# ============================================================================
# FUTURE GREENHOUSE EXPANSION PADS
# ============================================================================

# Two additional pads are deliberately modeled so the current 2-greenhouse
# complex is visibly scalable.
for i, (cx, cy) in enumerate([(19_000, -2_200), (19_000, 2_200)], start=1):
    x0 = cx - P["EXPANSION_PAD_L"]/2
    y0 = cy - P["EXPANSION_PAD_W"]/2
    pad = box(
        f"ExpansionPad{i}",
        x0, y0, P["GROUND_T"]+20,
        P["EXPANSION_PAD_L"], P["EXPANSION_PAD_W"], 80,
        G_EXPANSION,
        f"EXPANSION PAD {i} — future 6x3m greenhouse",
        (0.48, 0.48, 0.45),
        35
    )
    # Four utility stub markers
    for s, (sx, sy) in enumerate([
        (x0+300, y0+300),
        (x0+P["EXPANSION_PAD_L"]-300, y0+300),
        (x0+300, y0+P["EXPANSION_PAD_W"]-300),
        (x0+P["EXPANSION_PAD_L"]-300, y0+P["EXPANSION_PAD_W"]-300),
    ], start=1):
        cyl(
            f"ExpansionStub{i}_{s}", sx, sy, P["GROUND_T"]+100,
            50, 250, G_EXPANSION,
            f"EXPANSION {i} — utility stub {s}", C["safety"]
        )


# ============================================================================
# CONTROL / SENSOR VISUALIZATION
# ============================================================================

# Sensor nodes around each greenhouse and central utilities.
sensor_points = [
    (GH1["center"][0]-2_000, GH1["center"][1], GH1["z0"]+2_350, "GH01 climate"),
    (GH1["center"][0]+2_000, GH1["center"][1], GH1["z0"]+2_350, "GH01 pressure"),
    (GH2["center"][0]-2_000, GH2["center"][1], GH2["z0"]+2_350, "GH02 climate"),
    (GH2["center"][0]+2_000, GH2["center"][1], GH2["z0"]+2_350, "GH02 pressure"),
    (water_x+800, water_y+1_100, water_z+1_900, "water quality"),
    (air_x+1_600, air_y+500, air_z+1_900, "air quality"),
]

for i, (x, y, z, name) in enumerate(sensor_points, start=1):
    cyl(
        f"SensorNode{i}", x, y, z,
        35, 70, G_CONTROL,
        f"SENSOR — {name}", C["safety"]
    )


# ============================================================================
# ENGINEERING MANIFEST
# ============================================================================

spec = DOC.addObject("App::FeaturePython", "EngineeringManifest")
spec.Label = "ENGINEERING MANIFEST — AGTECH HUT MASTER"

properties = [
    ("Project", "App::PropertyString", "Identity", "Rural Autonomous AgTech / CPS Complex"),
    ("CoreModule", "App::PropertyString", "Identity", "40-ft ISO container — indoor city farm / laboratory"),
    ("Greenhouse01", "App::PropertyString", "Production", "6 x 3 x 3 m — aeroponic + LED"),
    ("Greenhouse02", "App::PropertyString", "Production", "6 x 3 x 3 m — aeroponic + LED"),
    ("Tank01", "App::PropertyString", "Water", "~1 m3 — nutrient Solution A"),
    ("Tank02", "App::PropertyString", "Water", "~1 m3 — nutrient Solution B"),
    ("Tank03", "App::PropertyString", "Water", "~1 m3 — filtered water"),
    ("ControlPrinciple", "App::PropertyString", "Architecture", "Deterministic control owns safety-critical actuation"),
    ("IntelligencePrinciple", "App::PropertyString", "Architecture", "AI is advisory / supervisory; safety interlocks remain deterministic"),
    ("DataPrinciple", "App::PropertyString", "Architecture", "Local-first edge compute / historian / observability"),
    ("Expansion", "App::PropertyString", "Scalability", "Two active greenhouses + reserved future utility pads"),
    ("ModelStatus", "App::PropertyString", "Identity", "Concept-level systems model — verify before fabrication"),
]

for prop, typ, cat, value in properties:
    spec.addProperty(typ, prop, cat)
    setattr(spec, prop, value)

for key, value in P.items():
    if isinstance(value, (int, float)):
        prop_name = "P_" + key
        spec.addProperty("App::PropertyLength", prop_name, "Master Parameters")
        setattr(spec, prop_name, float(value))

spec.addProperty("App::PropertyInteger", "PVPanelCount", "Energy")
spec.PVPanelCount = pv_count

spec.addProperty("App::PropertyInteger", "GreenhouseCountActive", "Production")
spec.GreenhouseCountActive = 2

spec.addProperty("App::PropertyInteger", "ProcessTankCount", "Water")
spec.ProcessTankCount = 3

G_SPEC.addObject(spec)


# ============================================================================
# VISIBILITY / VIEW
# ============================================================================

# Give transparent elements enough transparency to see systems behind them.
for obj in G_GREENHOUSES.Group:
    if "Glass" in obj.Name or obj.Name.endswith("_Roof"):
        obj.ViewObject.Transparency = 82

for obj in G_CONTAINER.Group:
    if "FortyFootContainer" in obj.Name:
        obj.ViewObject.Transparency = 28

if Gui:
    try:
        Gui.activeDocument().activeView().viewAxonometric()
    except Exception:
        pass
    try:
        Gui.activeDocument().activeView().fitAll()
    except Exception:
        pass


# ============================================================================
# FINAL REPORT
# ============================================================================

DOC.recompute()

print("")
print("=" * 78)
print(" AGTECH HUT MASTER — GENERATED")
print("=" * 78)
print(" Core: 40-ft container = indoor city farm + propagation / seed / selection lab")
print(" Greenhouses: 2 x 6 x 3 x 3 m")
print(" Aeroponics: multi-level racks + nutrient headers + atomizing nozzles")
print(" LED: integrated crop-light bars in greenhouses + propagation lab")
print(" Water: treatment station + 3 x ~1m3 tanks (A / B / filtered)")
print(" Air: compressor + receiver + filtration + dryer + distribution")
print(" Power: transformer + LiFePO4 cabinet bank + LV switchboard")
print(" Data: local server / edge-compute room")
print(f" Solar: {pv_count} conceptual PV modules on roof / canopy")
print(" Control: CPS master / PLC safety / remote I-O / industrial network")
print(" Expansion: reserved pads for additional greenhouse modules")
print("")
print(" Layout: WATER + AIR -> east side -> tanks / dosing -> greenhouse production zone")
print(" Layout: POWER + DATA -> west end of container")
print(" Layout: container = central HOT / propagation / seed / selection lab")
print("Architecture principle:")
print("  PHYSICAL PROCESS -> SENSORS -> STATE -> CONTROL -> ACTUATION")
print("  AI / analytics may advise; deterministic safety/control remains authoritative.")
print("")
print("Edit P{} at the top and rerun to resize the master model.".format(""))
print("=" * 78)

