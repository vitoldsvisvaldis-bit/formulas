# CPBS Eco-Hub / Plant Life-Support Station
# Parametric FreeCAD 1.x concept model
# Standard modules only: FreeCAD + Part + Python stdlib
# Design status: CONCEPTUAL / UNVERIFIED

import os
import csv
import math
from collections import defaultdict

import FreeCAD as App
import Part

try:
    import FreeCADGui as Gui
except Exception:
    Gui = None

# -----------------------------------------------------------------------------
# AUTHORITATIVE DESIGN MODEL
# -----------------------------------------------------------------------------
DESIGN = {
    "name": "CPBS_ECOHUB_STATION",
    "width_mm": 2000.0,
    "length_mm": 3000.0,
    "height_mm": 2500.0,
    "tech_zone_y_mm": 1000.0,
    "bio_zone_y_mm": 2000.0,
    "frame_profile_mm": 40.0,
    "reserve_factor": 1.25,
    "cultivation_levels": 3,
    "grow_level_z_mm": [520.0, 1120.0, 1720.0],
    "grow_depth_mm": 1000.0,
    "grow_front_y_mm": 520.0,
    "grow_width_mm": 1700.0,
}

OUTPUT_DIR = os.environ.get("CPBS_OUTPUT_DIR", os.path.abspath(os.getcwd()))
os.makedirs(OUTPUT_DIR, exist_ok=True)

COMPONENT_RECORDS = []
COMPONENT_OBJECTS = {}
FLUID_GRAPH = []
POWER_GRAPH = []
DATA_GRAPH = []
CONTROL_GRAPH = []
SAFETY_GRAPH = []
SERVICE_VOLUMES = []
PIPE_LENGTH_MM = 0.0
POWER_LOADS = []
WARNINGS = []
ERRORS = []
ASSUMPTIONS = [
    "Conceptual CEA/CPBS architecture; component selection and sizing require final engineering review.",
    "40x40 mm modular frame profile is a geometric assumption, not structural certification.",
    "Reservoir, pump, HVAC, lighting, electrical and sensor ratings are conceptual placeholders.",
    "Pressure-system and CO2 hardware are represented conceptually and are not certified.",
    "Service-clearance results are heuristic spatial checks, not human-factors certification.",
]

COLORS = {
    "structure": (0.70, 0.72, 0.74),
    "water": (0.30, 0.60, 0.95),
    "nutrient": (0.30, 0.75, 0.35),
    "chemical": (0.92, 0.65, 0.20),
    "electrical": (0.18, 0.20, 0.24),
    "control": (0.25, 0.45, 0.75),
    "sensor": (0.95, 0.80, 0.15),
    "air": (0.60, 0.75, 0.90),
    "safety": (0.90, 0.25, 0.15),
    "service": (0.60, 0.60, 0.70),
    "reference": (0.45, 0.45, 0.45),
    "plant": (0.25, 0.65, 0.25),
    "light": (0.95, 0.95, 0.75),
}


def v(x, y, z):
    return App.Vector(float(x), float(y), float(z))


def register_component(obj, component_id, subsystem, function, criticality="NONCRITICAL",
                       failure_mode="N/A", failure_detection="N/A", isolation="N/A",
                       recovery="N/A", redundancy="NONE", maintenance="STANDARD",
                       **extra):
    if component_id in COMPONENT_OBJECTS:
        ERRORS.append(f"Duplicate ComponentID: {component_id}")
    COMPONENT_OBJECTS[component_id] = obj
    props = {
        "ComponentID": component_id,
        "Subsystem": subsystem,
        "Function": function,
        "Criticality": criticality,
        "Status": "CONCEPTUAL",
        "FailureMode": failure_mode,
        "FailureDetection": failure_detection,
        "IsolationMethod": isolation,
        "RecoveryStrategy": recovery,
        "Redundancy": redundancy,
        "MaintenanceClass": maintenance,
    }
    for key, value in props.items():
        try:
            obj.addProperty("App::PropertyString", key, "Engineering")
        except Exception:
            pass
        setattr(obj, key, str(value))
    for key, value in extra.items():
        try:
            if isinstance(value, (int, float)):
                obj.addProperty("App::PropertyFloat", key, "Engineering")
                setattr(obj, key, float(value))
            else:
                obj.addProperty("App::PropertyString", key, "Engineering")
                setattr(obj, key, str(value))
        except Exception:
            pass
    COMPONENT_RECORDS.append({
        "ComponentID": component_id,
        "Subsystem": subsystem,
        "Description": function,
        "Quantity": 1,
        "Criticality": criticality,
        "FailureMode": failure_mode,
        "Redundancy": redundancy,
        "MaintenanceClass": maintenance,
        "Status": "CONCEPTUAL",
        **{k: v_ for k, v_ in extra.items()},
    })
    return obj


def add_group(doc, name, label=None):
    obj = doc.addObject("App::DocumentObjectGroup", name)
    obj.Label = label or name
    return obj


def add_box(doc, group, name, p0, dx, dy, dz, color_key="reference", transparency=0,
            component_id=None, subsystem=None, function=None, **meta):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = component_id or name
    obj.Shape = Part.makeBox(dx, dy, dz, v(*p0))
    obj.ViewObject.ShapeColor = COLORS.get(color_key, COLORS["reference"])
    obj.ViewObject.Transparency = transparency
    group.addObject(obj)
    if component_id:
        register_component(obj, component_id, subsystem or name, function or name, **meta)
    return obj


def add_cylinder(doc, group, name, center_base, radius, height, color_key="reference",
                 component_id=None, subsystem=None, function=None, axis=None, **meta):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = component_id or name
    direction = axis if axis is not None else v(0, 0, 1)
    obj.Shape = Part.makeCylinder(radius, height, v(*center_base), direction)
    obj.ViewObject.ShapeColor = COLORS.get(color_key, COLORS["reference"])
    group.addObject(obj)
    if component_id:
        register_component(obj, component_id, subsystem or name, function or name, **meta)
    return obj


def add_compound(doc, group, name, shapes, color_key="reference", transparency=0,
                 component_id=None, subsystem=None, function=None, **meta):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = component_id or name
    obj.Shape = Part.makeCompound(shapes)
    obj.ViewObject.ShapeColor = COLORS.get(color_key, COLORS["reference"])
    obj.ViewObject.Transparency = transparency
    group.addObject(obj)
    if component_id:
        register_component(obj, component_id, subsystem or name, function or name, **meta)
    return obj


def add_pipe(doc, group, name, p1, p2, diameter=25.0, color_key="water", component_id=None,
             subsystem="FLUID_PROCESS", function="Pipe segment", **meta):
    global PIPE_LENGTH_MM
    a = v(*p1)
    b = v(*p2)
    d = b.sub(a)
    length = d.Length
    if length <= 0:
        WARNINGS.append(f"Zero-length pipe ignored: {name}")
        return None
    shape = Part.makeCylinder(diameter / 2.0, length, a, d)
    # visual joint spheres make the network readable without expensive sweeps
    mid_joint = Part.makeSphere(diameter / 2.0, b)
    obj = add_compound(doc, group, name, [shape, mid_joint], color_key=color_key,
                       component_id=component_id, subsystem=subsystem, function=function,
                       PipeSize_mm=diameter)
    PIPE_LENGTH_MM += length
    return obj


def add_pipe_path(doc, group, name, points, diameter=25.0, color_key="water", component_id=None,
                  subsystem="FLUID_PROCESS", function="Routed pipe", **meta):
    shapes = []
    total = 0.0
    for a_raw, b_raw in zip(points[:-1], points[1:]):
        a, b = v(*a_raw), v(*b_raw)
        d = b.sub(a)
        if d.Length <= 0:
            continue
        shapes.append(Part.makeCylinder(diameter / 2.0, d.Length, a, d))
        shapes.append(Part.makeSphere(diameter / 2.0, b))
        total += d.Length
    if not shapes:
        WARNINGS.append(f"Empty pipe path: {name}")
        return None
    global PIPE_LENGTH_MM
    PIPE_LENGTH_MM += total
    meta = dict(meta)
    meta["PipeLength_mm"] = total
    return add_compound(doc, group, name, shapes, color_key=color_key,
                        component_id=component_id, subsystem=subsystem, function=function, **meta)


def add_label(doc, group, text, position, size=45, color_key="reference"):
    try:
        obj = doc.addObject("App::Annotation", "ANN_" + str(abs(hash((text, position)))))
        obj.Label = text
        obj.LabelText = [str(text)]
        obj.Position = v(*position)
        try:
            obj.ViewObject.FontSize = size
            obj.ViewObject.TextColor = COLORS.get(color_key, COLORS["reference"])
        except Exception:
            pass
        group.addObject(obj)
        return obj
    except Exception:
        # Annotation support can vary in headless environments.
        return None


def add_service_volume(doc, group, name, p0, dx, dy, dz, for_id, clearance_class):
    obj = add_box(doc, group, name, p0, dx, dy, dz, color_key="service", transparency=88)
    for prop, value in (("ServiceFor", for_id), ("ClearanceClass", clearance_class)):
        try:
            obj.addProperty("App::PropertyString", prop, "Service")
            setattr(obj, prop, value)
        except Exception:
            pass
    SERVICE_VOLUMES.append({
        "obj": obj,
        "for_id": for_id,
        "class": clearance_class,
    })
    return obj


def add_graph_edge(graph, source, target, relation):
    graph.append((source, target, relation))


def safe_bound(shape):
    bb = shape.BoundBox
    return (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)


def build_reference(doc, groups):
    g = groups["00_REFERENCE"]
    # Outer envelope as transparent reference solids.
    add_box(doc, g, "Envelope", (0, 0, 0), DESIGN["width_mm"], DESIGN["length_mm"], DESIGN["height_mm"],
            "reference", 96)
    add_box(doc, g, "BioZoneRef", (0, 0, 0), 2000, 2000, 2450, "plant", 98)
    add_box(doc, g, "TechZoneRef", (0, 2000, 0), 2000, 1000, 2450, "reference", 98)
    add_label(doc, groups["16_LABELS"], "BIO ZONE 2000 x 2000", (80, 80, 2420), 55, "plant")
    add_label(doc, groups["16_LABELS"], "TECH / ECO-HUB 2000 x 1000", (80, 2050, 2420), 50, "reference")


def build_structure(doc, groups):
    g = groups["01_STRUCTURE"]
    W, L, H, P = DESIGN["width_mm"], DESIGN["length_mm"], DESIGN["height_mm"], DESIGN["frame_profile_mm"]
    profiles = [
        ((0, 0, 0), (P, P, H)),
        ((W-P, 0, 0), (P, P, H)),
        ((0, L-P, 0), (P, P, H)),
        ((W-P, L-P, 0), (P, P, H)),
        ((W/2-P/2, 0, 0), (P, P, H)),
        ((W/2-P/2, L-P, 0), (P, P, H)),
    ]
    for i, (p0, (dx,dy,dz)) in enumerate(profiles, 1):
        add_box(doc, g, f"FRAME_POST_{i:02d}", p0, dx, dy, dz, "structure",
                component_id=f"STR-P-{i:02d}", subsystem="STRUCTURE", function="Vertical frame post")
    beams = [
        ((20, 20, 0), (1960, P, P)), ((20, 20, 2460), (1960, P, P)),
        ((20, L-60, 0), (1960, P, P)), ((20, L-60, 2460), (1960, P, P)),
        ((20, 20, 500), (1960, P, P)), ((20, 20, 1100), (1960, P, P)),
        ((20, 20, 1700), (1960, P, P)), ((20, 20, 2300), (1960, P, P)),
    ]
    for i, (p0, (dx,dy,dz)) in enumerate(beams, 1):
        add_box(doc, g, f"FRAME_BEAM_{i:02d}", p0, dx, dy, dz, "structure",
                component_id=f"STR-B-{i:02d}", subsystem="STRUCTURE", function="Horizontal frame beam")
    # Bio/tech partition: side panels + top beam, leaving service door in center.
    add_box(doc, g, "PARTITION_LEFT", (0, 1980, 0), 700, P, 2450, "structure")
    add_box(doc, g, "PARTITION_RIGHT", (1300, 1980, 0), 700, P, 2450, "structure")
    add_box(doc, g, "PARTITION_TOP", (0, 1980, 2250), 2000, P, 200, "structure")
    add_label(doc, groups["16_LABELS"], "SERVICE DOOR 600 mm", (710, 1985, 1200), 38)


def build_cultivation(doc, groups):
    g = groups["02_CULTIVATION"]
    W = DESIGN["grow_width_mm"]
    x0 = (DESIGN["width_mm"] - W) / 2.0
    y0 = DESIGN["grow_front_y_mm"]
    depth = DESIGN["grow_depth_mm"]
    for idx, z in enumerate(DESIGN["grow_level_z_mm"], 1):
        tray_z = z
        add_box(doc, g, f"GROW_TRAY_{idx}", (x0, y0, tray_z), W, depth, 90, "plant",
                component_id=f"ZONE-{idx:02d}", subsystem="CULTIVATION", function=f"Cultivation level {idx}",
                criticality="CRITICAL", failure_mode="Cultivation flow or climate deviation",
                failure_detection="Environmental / hydraulic telemetry", isolation="Zone valve",
                recovery="Adjust flow / isolate zone", redundancy="Distributed zones", maintenance="REMOVABLE")
        # three plant modules per level
        for p in range(1, 4):
            px = x0 + 220 + (p-1)*520
            py = y0 + 180
            ps = [
                Part.makeCylinder(22, 120, v(px, py, tray_z+90)),
                Part.makeCone(22, 75, 170, v(px, py, tray_z+210)),
                Part.makeSphere(95, v(px, py, tray_z+320)),
            ]
            add_compound(doc, g, f"PLANT_{idx}_{p}", ps, "plant", 0,
                         component_id=f"PLANT-{idx:02d}-{p:02d}", subsystem="CULTIVATION", function="Plant canopy proxy",
                         criticality="NONCRITICAL", maintenance="REMOVABLE")
        # service/removal zone in front
        add_service_volume(doc, groups["14_SERVICE_CLEARANCES"], f"TRAY_SERVICE_{idx}",
                           (x0, 80, tray_z-40), W, 380, 430,
                           f"ZONE-{idx:02d}", "TRAY_REMOVAL")
        add_label(doc, groups["16_LABELS"], f"GROW ZONE {idx}", (x0+40, y0+40, tray_z+140), 30, "plant")
        add_graph_edge(DATA_GRAPH, f"ZONE-{idx:02d}", f"T-AIR-{1 if idx < 3 else 2:02d}", "environment observation")


def build_lighting(doc, groups):
    g = groups["03_LIGHTING"]
    x0 = 130.0
    length = 1740.0
    z_offsets = [420.0, 420.0, 420.0]
    for level, grow_z in enumerate(DESIGN["grow_level_z_mm"], 1):
        z = grow_z + 430.0
        for i in range(2):
            y = DESIGN["grow_front_y_mm"] + 100.0 + i*520.0
            add_box(doc, g, f"LIGHT_{level}_{i+1}", (x0, y, z), length, 70, 35, "light",
                    component_id=f"LGT-{(level-1)*2+i+1:02d}", subsystem="LIGHTING", function=f"LED fixture level {level}",
                    criticality="CRITICAL", failure_mode="Fixture outage", failure_detection="Power/current telemetry",
                    isolation="Circuit breaker", recovery="Reduce light load / replace fixture", redundancy="Parallel fixtures", maintenance="STANDARD",
                    Power_W=180.0, Voltage_V=230.0)
            # cable drop
            add_pipe(doc, g, f"LIGHT_CABLE_{level}_{i+1}", (x0+length/2, y, z),
                     (x0+length/2, y, 2320), 12, "electrical")
        add_label(doc, groups["16_LABELS"], f"LIGHT LEVEL {level}", (1450, DESIGN["grow_front_y_mm"]+100, z+50), 26, "light")


def build_water_process(doc, groups):
    g = groups["04_WATER_PROCESS"]
    # Main reservoir
    add_box(doc, g, "MAIN_RESERVOIR", (80, 2140, 160), 620, 620, 760, "water",
            component_id="RES-01", subsystem="WATER_PROCESS", function="Main process reservoir",
            criticality="CRITICAL", failure_mode="Leak / low level", failure_detection="Level + leak sensors",
            isolation="Outlet valve", recovery="Switch to buffer / makeup", redundancy="Buffer reservoir", maintenance="REFILL_ACCESS",
            Volume_L=250.0)
    # Buffer reservoir
    add_box(doc, g, "BUFFER_RESERVOIR", (760, 2140, 160), 470, 620, 650, "water",
            component_id="RES-02", subsystem="WATER_PROCESS", function="Reserve / buffer reservoir",
            criticality="CRITICAL", failure_mode="Leak / unavailable reserve", failure_detection="Level + leak sensor",
            isolation="Outlet valve", recovery="Use main reservoir only", redundancy="N+1 buffer concept", maintenance="REFILL_ACCESS",
            Volume_L=140.0)
    # Visible fills
    add_box(doc, g, "MAIN_FILL", (110, 2170, 610), 560, 560, 250, "air", 55)
    add_box(doc, g, "BUFFER_FILL", (790, 2170, 450), 410, 560, 170, "air", 55)
    # Pump skid
    for i, x in enumerate((1260, 1500), 1):
        add_cylinder(doc, g, f"PUMP_{i}", (x, 2180, 180), 85, 250, "water",
                     component_id=f"PMP-{i:02d}", subsystem="WATER_PROCESS", function="Primary circulation" if i == 1 else "Standby circulation",
                     criticality="CRITICAL", failure_mode="Pump failure", failure_detection="Flow / current anomaly",
                     isolation="Ball valve", recovery="Select alternate pump", redundancy="N+1" if i == 1 else "Standby",
                     maintenance="PUMP_SERVICE", Flow_L_min=45.0, Power_W=180.0, Voltage_V=230.0)
    # Treatment skid
    add_box(doc, g, "FILTER", (1640, 2140, 180), 180, 240, 500, "water",
            component_id="FIL-01", subsystem="WATER_PROCESS", function="Particulate filtration",
            criticality="CRITICAL", failure_mode="High pressure drop", failure_detection="Pressure differential",
            isolation="Bypass valve", recovery="Replace filter / use bypass", redundancy="Service bypass", maintenance="FILTER_REPLACEMENT")
    add_box(doc, g, "UV", (1640, 2410, 180), 180, 210, 360, "water",
            component_id="UV-01", subsystem="WATER_PROCESS", function="UV treatment provision",
            criticality="IMPORTANT", failure_mode="UV outage", failure_detection="Lamp status", isolation="Bypass",
            recovery="Replace lamp / bypass according to operating policy", redundancy="Bypass", maintenance="STANDARD", Power_W=120.0)
    # Valves/service panel
    for i, x in enumerate((1260, 1500, 1640), 1):
        add_cylinder(doc, g, f"VALVE_{i}", (x, 2520, 220), 28, 80, "water",
                     component_id=f"VLV-{i:02d}", subsystem="WATER_PROCESS", function="Process isolation valve",
                     maintenance="STANDARD")
    # Hydraulic routes
    fluid = [
        ("RO-01", "RES-01", "feed"),
        ("RES-01", "PMP-01", "suction"),
        ("RES-01", "PMP-02", "suction"),
        ("PMP-01", "FIL-01", "primary"),
        ("PMP-02", "FIL-01", "standby"),
        ("FIL-01", "UV-01", "treatment"),
        ("UV-01", "MIX-01", "treatment"),
        ("MIX-01", "MAN-SUP", "supply"),
        ("MAN-RET", "RES-01", "return"),
    ]
    for edge in fluid:
        add_graph_edge(FLUID_GRAPH, *edge)
    # Physical pipe network.
    add_pipe_path(doc, g, "RO_FEED", [(120, 2920, 900), (120, 2770, 900), (200, 2770, 900)], 22, "water", "RO-01")
    add_pipe_path(doc, g, "MAIN_SUCTION", [(390, 2460, 160), (1260, 2460, 160), (1260, 2260, 180)], 32, "water", "WTR-P-01")
    add_pipe_path(doc, g, "STANDBY_SUCTION", [(995, 2460, 160), (1500, 2460, 160), (1500, 2260, 180)], 32, "water", "WTR-P-02")
    add_pipe_path(doc, g, "PUMP_HEADER", [(1340, 2300, 430), (1560, 2300, 430), (1560, 2260, 680)], 25, "water", "WTR-SUP-01")
    add_pipe_path(doc, g, "TREATMENT", [(1730, 2290, 500), (1830, 2290, 500), (1830, 2510, 500)], 25, "water", "WTR-TREAT-01")
    add_pipe_path(doc, g, "RETURN", [(1740, 2590, 820), (1600, 2590, 820), (1600, 2880, 820), (390, 2880, 820)], 25, "water", "WTR-RETURN-01")
    # Service clearances
    add_service_volume(doc, groups["14_SERVICE_CLEARANCES"], "PUMP_SERVICE", (1200, 2000, 80), 700, 900, 700, "PMP-01", "PUMP_SERVICE")
    add_service_volume(doc, groups["14_SERVICE_CLEARANCES"], "RESERVOIR_SERVICE", (40, 2050, 80), 760, 900, 1000, "RES-01", "REFILL_ACCESS")


def build_nutrient_system(doc, groups):
    g = groups["05_NUTRIENT_SYSTEM"]
    ids = ["NUT-A", "NUT-B", "PH-DOWN", "PH-UP", "ADDITIVE"]
    labels = ["Nutrient A", "Nutrient B", "pH Down", "pH Up", "Additive"]
    for i, (cid, label) in enumerate(zip(ids, labels)):
        x = 80 + (i % 5) * 380
        y = 2830
        add_cylinder(doc, g, f"DOS_TANK_{i+1}", (x, y, 60), 105, 320, "chemical",
                     component_id=cid, subsystem="NUTRIENT_SYSTEM", function=label,
                     criticality="IMPORTANT", failure_mode="Dosing unavailable / tank empty", failure_detection="Level / dosing feedback",
                     isolation="Dosing isolation valve", recovery="Manual recipe / replacement", redundancy="Channel reserve", maintenance="REFILL_ACCESS",
                     Volume_L=12.0)
        add_cylinder(doc, g, f"DOS_PUMP_{i+1}", (x-35, y+95, 60), 32, 90, "nutrient" if i < 2 else "chemical",
                     component_id=f"DOS-{chr(65+i)}", subsystem="NUTRIENT_SYSTEM", function=f"{label} dosing pump",
                     criticality="IMPORTANT", failure_mode="Dosing pump failure", failure_detection="Dose command / level trend",
                     isolation="Dosing valve", recovery="Swap dosing channel", redundancy="Spare channel", maintenance="STANDARD",
                     Power_W=25.0)
        add_pipe_path(doc, g, f"DOS_LINE_{i+1}", [(x, y+95, 370), (x, 2600, 370), (1100, 2600, 370), (1100, 2490, 370)], 8, "chemical", f"DOS-L-{i+1}", "NUTRIENT_SYSTEM", "Dosing line")
        add_service_volume(doc, groups["14_SERVICE_CLEARANCES"], f"DOS_SERVICE_{i+1}",
                           (x-140, 2750, 40), 280, 220, 450, cid, "REFILL_ACCESS")
    add_box(doc, g, "MIXING_MANIFOLD", (1030, 2440, 330), 220, 220, 160, "nutrient",
            component_id="MIX-01", subsystem="NUTRIENT_SYSTEM", function="Nutrient mixing manifold",
            criticality="CRITICAL", failure_mode="Incorrect dosing / mixing", failure_detection="Recipe + pH/EC feedback",
            isolation="Isolation valves", recovery="Stop dosing and recirculate", redundancy="Recipe validation", maintenance="CALIBRATION")
    add_graph_edge(FLUID_GRAPH, "DOS-A", "MIX-01", "dose")
    add_graph_edge(FLUID_GRAPH, "DOS-B", "MIX-01", "dose")
    add_graph_edge(FLUID_GRAPH, "DOS-C", "MIX-01", "dose")
    add_graph_edge(FLUID_GRAPH, "DOS-D", "MIX-01", "dose")
    add_graph_edge(FLUID_GRAPH, "DOS-E", "MIX-01", "dose")


def build_irrigation(doc, groups):
    g = groups["06_IRRIGATION"]
    # Supply and return manifolds as elongated boxes.
    add_box(doc, g, "SUPPLY_MANIFOLD", (110, 1750, 430), 1780, 90, 90, "water",
            component_id="MAN-SUP", subsystem="IRRIGATION", function="Cultivation supply manifold",
            criticality="CRITICAL", failure_mode="Distribution loss", failure_detection="Branch flow telemetry",
            isolation="Zone valves", recovery="Isolate failed branch", redundancy="Zone distribution", maintenance="STANDARD")
    add_box(doc, g, "RETURN_MANIFOLD", (110, 1780, 350), 1780, 90, 90, "water",
            component_id="MAN-RET", subsystem="IRRIGATION", function="Cultivation return manifold",
            criticality="CRITICAL", failure_mode="Return restriction", failure_detection="Level / return flow",
            isolation="Zone valves", recovery="Drain / isolate zone", redundancy="Zone distribution", maintenance="STANDARD")
    for level, grow_z in enumerate(DESIGN["grow_level_z_mm"], 1):
        y_mid = DESIGN["grow_front_y_mm"] + DESIGN["grow_depth_mm"]/2.0
        supply_z = grow_z + 45
        return_z = grow_z - 10
        add_pipe_path(doc, g, f"SUPPLY_ZONE_{level}", [(1000, 1795, 475), (1000, y_mid, 475), (1000, y_mid, supply_z)],
                      22, "water", f"SUP-Z-{level:02d}", "IRRIGATION", f"Zone {level} supply")
        add_pipe_path(doc, g, f"RETURN_ZONE_{level}", [(1050, y_mid, return_z), (1050, 1825, return_z), (1050, 1825, 390)],
                      22, "water", f"RET-Z-{level:02d}", "IRRIGATION", f"Zone {level} return")
        add_cylinder(doc, g, f"ZONE_VALVE_{level}", (940, 1730, 410), 28, 80, "water",
                     component_id=f"ZV-{level:02d}", subsystem="IRRIGATION", function=f"Zone {level} isolation valve",
                     criticality="IMPORTANT", failure_mode="Valve stuck / branch isolation failure", failure_detection="Valve state feedback",
                     isolation="Zone isolation", recovery="Manual valve service", redundancy="Branch-level")
        add_graph_edge(FLUID_GRAPH, "MAN-SUP", f"ZONE-{level:02d}", "branch supply")
        add_graph_edge(FLUID_GRAPH, f"ZONE-{level:02d}", "MAN-RET", "branch return")
    # Drain and overflow to low point / containment.
    add_pipe_path(doc, g, "DRAIN_MAIN", [(300, 1780, 100), (300, 2050, 100), (300, 2950, 100), (1850, 2950, 100)],
                  32, "water", "DRAIN-01", "SAFETY", "Emergency / maintenance drain")
    add_pipe_path(doc, g, "OVERFLOW", [(550, 2740, 920), (550, 2950, 920), (1850, 2950, 920)],
                  25, "water", "OVERFLOW-01", "SAFETY", "Reservoir overflow")
    add_graph_edge(FLUID_GRAPH, "RES-01", "DRAIN-01", "emergency drain")
    add_graph_edge(FLUID_GRAPH, "RES-01", "OVERFLOW-01", "overflow")


def build_environment(doc, groups):
    g = groups["07_ENVIRONMENT"]
    # Ceiling AHU in tech zone.
    add_box(doc, g, "AHU", (1050, 2050, 1960), 800, 700, 300, "air",
            component_id="HVAC-01", subsystem="ENVIRONMENT", function="Air handling / conditioning module",
            criticality="CRITICAL", failure_mode="Air-conditioning failure", failure_detection="T/RH/airflow deviation",
            isolation="Electrical isolation", recovery="Degrade to ventilation", redundancy="Fan reserve", maintenance="SERVICE_ACCESS",
            Power_W=900.0)
    # Supply/return ducting into bio zone.
    add_box(doc, g, "SUPPLY_DUCT", (700, 1930, 2070), 600, 120, 140, "air", 15,
            component_id="DUCT-SUP", subsystem="ENVIRONMENT", function="Conditioned-air supply interface")
    add_box(doc, g, "RETURN_DUCT", (1320, 1930, 2070), 600, 120, 140, "air", 15,
            component_id="DUCT-RET", subsystem="ENVIRONMENT", function="Air return interface")
    for i, pos in enumerate(((260, 1660, 2050), (1720, 1660, 2050), (1000, 350, 2050)), 1):
        add_cylinder(doc, g, f"FAN_{i}", pos, 115, 90, "air", component_id=f"FAN-{i:02d}", subsystem="ENVIRONMENT",
                     function="Air circulation fan", criticality="CRITICAL", failure_mode="Fan stop", failure_detection="RPM / airflow",
                     isolation="Electrical isolation", recovery="Enable alternate fan", redundancy="Distributed N+1", maintenance="STANDARD",
                     Power_W=80.0, Voltage_V=230.0)
        add_label(doc, groups["16_LABELS"], f"AIRFLOW FAN {i}", (pos[0]-90, pos[1], pos[2]+110), 24, "air")
    # Intake/exhaust interfaces.
    add_box(doc, g, "FRESH_AIR_INTAKE", (50, 2140, 2020), 180, 180, 220, "air",
            component_id="AIR-IN-01", subsystem="ENVIRONMENT", function="Fresh air intake filter interface")
    add_box(doc, g, "EXHAUST", (1770, 2140, 2020), 180, 180, 220, "air",
            component_id="AIR-EX-01", subsystem="ENVIRONMENT", function="Controlled exhaust interface")
    add_box(doc, g, "HUMIDIFIER", (1180, 2100, 1500), 240, 240, 240, "air",
            component_id="HUM-01", subsystem="ENVIRONMENT", function="Humidity control provision",
            criticality="IMPORTANT", failure_mode="Humidification unavailable", failure_detection="RH deviation",
            isolation="Power isolation", recovery="Natural evaporation / alternate policy", redundancy="Manual fallback", maintenance="STANDARD",
            Power_W=350.0)
    add_box(doc, g, "DEHUMIDIFIER", (1450, 2100, 1500), 240, 240, 240, "air",
            component_id="DEHUM-01", subsystem="ENVIRONMENT", function="Dehumidification provision",
            criticality="IMPORTANT", failure_mode="Humidity accumulation", failure_detection="RH/dewpoint deviation",
            isolation="Power isolation", recovery="Increase exhaust", redundancy="Ventilation fallback", maintenance="STANDARD",
            Power_W=500.0)
    add_pipe_path(doc, g, "CONDENSATE", [(1570, 2120, 1500), (1570, 2050, 900), (1600, 2050, 120)],
                  20, "water", "COND-01", "ENVIRONMENT", "Condensate drain")


def build_co2(doc, groups):
    g = groups["08_CO2"]
    add_cylinder(doc, g, "CO2_STORAGE", (100, 2100, 1050), 125, 600, "chemical",
                 component_id="CO2-01", subsystem="CO2", function="CO2 storage representation",
                 criticality="IMPORTANT", failure_mode="Supply unavailable / leak", failure_detection="CO2 sensor + storage status",
                 isolation="Cylinder valve / solenoid", recovery="Disable dosing + emergency ventilation", redundancy="Reserve cylinder provision",
                 maintenance="CONTROLLED_HANDLING")
    add_box(doc, g, "CO2_REGULATOR", (240, 2180, 1080), 160, 120, 150, "chemical",
            component_id="REG-01", subsystem="CO2", function="Pressure regulation representation")
    add_box(doc, g, "CO2_SOLENOID", (430, 2185, 1080), 130, 110, 120, "safety",
            component_id="SOL-01", subsystem="CO2", function="Controlled CO2 shutoff", criticality="CRITICAL",
            failure_mode="Valve stuck open/closed", failure_detection="Command/flow/CO2 trend",
            isolation="Upstream cylinder valve", recovery="Close supply and ventilate", redundancy="Emergency shutoff")
    add_pipe_path(doc, g, "CO2_INJECTION", [(490, 2235, 1080), (490, 1900, 1080), (1000, 1900, 1080), (1000, 1100, 1080)],
                  12, "chemical", "INJ-01", "CO2", "CO2 injection line")
    add_graph_edge(CONTROL_GRAPH, "CO2-CTRL", "SOL-01", "validated dosing")
    add_graph_edge(CONTROL_GRAPH, "CO2-01", "CO2-CTRL", "measurement feedback")
    add_label(doc, groups["16_LABELS"], "CONCEPTUAL PRESSURE SYSTEM / NOT CERTIFIED", (60, 2100, 1750), 25, "safety")


def build_sensors(doc, groups):
    g = groups["09_SENSORS"]
    sensor_defs = [
        ("T-AIR-01", "Air temperature", (250, 650, 900), "air", "T", "°C"),
        ("T-AIR-02", "Air temperature", (1750, 650, 1500), "air", "T", "°C"),
        ("RH-AIR-01", "Relative humidity", (350, 1150, 1100), "air", "RH", "%"),
        ("RH-AIR-02", "Relative humidity", (1650, 1150, 1850), "air", "RH", "%"),
        ("CO2-SENSOR", "CO2 concentration", (1000, 900, 1700), "sensor", "CO2", "ppm"),
        ("P-AIR-01", "Air pressure", (1000, 1200, 2250), "sensor", "P", "Pa"),
        ("T-WTR-01", "Water temperature", (430, 2250, 650), "water", "T", "°C"),
        ("PH-01", "pH", (910, 2350, 700), "sensor", "pH", "pH"),
        ("EC-01", "EC", (1010, 2350, 700), "sensor", "EC", "mS/cm"),
        ("ORP-01", "ORP", (1110, 2350, 700), "sensor", "ORP", "mV"),
        ("LEVEL-01", "Main tank level", (370, 2450, 950), "sensor", "LEVEL", "%"),
        ("LEVEL-02", "Buffer tank level", (995, 2450, 800), "sensor", "LEVEL", "%"),
        ("FLOW-01", "Main process flow", (1570, 2300, 850), "sensor", "FLOW", "L/min"),
        ("PRESS-01", "Process pressure", (1650, 2570, 900), "sensor", "P", "bar"),
        ("LEAK-01", "Leak detection", (150, 2070, 70), "safety", "LEAK", "state"),
        ("LEAK-02", "Leak detection", (1050, 2070, 70), "safety", "LEAK", "state"),
        ("LEAK-03", "Leak detection", (1700, 2070, 70), "safety", "LEAK", "state"),
        ("PAR-01", "PAR/light level", (1000, 900, 2050), "sensor", "PAR", "umol/m2/s"),
        ("CANOPY-T-01", "Canopy temperature", (900, 750, 1150), "sensor", "T", "°C"),
        ("ROOT-T-01", "Root-zone temperature", (850, 1200, 600), "sensor", "T", "°C"),
        ("CAM-01", "Machine vision provision", (1000, 250, 2200), "sensor", "CAM", "frame"),
    ]
    for cid, function, pos, ckey, stype, unit in sensor_defs:
        add_cylinder(doc, g, "SENSOR_" + cid.replace("-", "_"), (pos[0], pos[1], pos[2]),
                     22 if stype != "CAM" else 35, 55 if stype != "CAM" else 80, ckey,
                     component_id=cid, subsystem="SENSORS", function=function,
                     criticality="CRITICAL" if cid in {"T-AIR-01","RH-AIR-01","CO2-SENSOR","LEVEL-01","FLOW-01","LEAK-01"} else "IMPORTANT",
                     failure_mode="Sensor failure / drift", failure_detection="Range / plausibility / redundancy check",
                     isolation="Signal isolation", recovery="Use redundant sensor / safe default", redundancy="DUAL" if cid.startswith(("T-AIR", "RH-AIR")) else "SPARE_POSITION",
                     maintenance="CALIBRATION", SensorType=stype, Unit=unit)
        add_graph_edge(DATA_GRAPH, cid, "VALIDATION", "measurement")
        add_graph_edge(DATA_GRAPH, "VALIDATION", "SYSTEM-STATE", "validated state")


def build_power(doc, groups):
    g = groups["10_POWER"]
    add_box(doc, g, "MAIN_DISCONNECT", (1180, 2760, 400), 150, 120, 360, "electrical",
            component_id="MAIN-01", subsystem="POWER", function="Main disconnect", criticality="CRITICAL",
            failure_mode="Power interruption", failure_detection="Voltage state", isolation="Main disconnect", recovery="Restore supply", redundancy="NONE")
    add_box(doc, g, "DISTRIBUTION", (1350, 2760, 400), 260, 120, 360, "electrical",
            component_id="DIST-01", subsystem="POWER", function="Protected distribution", criticality="CRITICAL",
            failure_mode="Breaker trip / feeder fault", failure_detection="Protection state", isolation="Circuit breaker", recovery="Reset after root-cause check", redundancy="SPARE FEEDER")
    add_box(doc, g, "UPS", (1650, 2760, 250), 260, 160, 480, "electrical",
            component_id="UPS-01", subsystem="POWER", function="Critical control UPS provision", criticality="CRITICAL",
            failure_mode="Battery depletion", failure_detection="UPS status", isolation="UPS bypass", recovery="Controlled load shedding", redundancy="Reserve energy provision", maintenance="STANDARD",
            Power_W=80.0)
    add_box(doc, g, "24V_PSU", (1610, 2580, 1050), 250, 120, 220, "electrical",
            component_id="PSU-24V", subsystem="POWER", function="24 VDC control power", criticality="CRITICAL",
            failure_mode="DC supply failure", failure_detection="DC voltage telemetry", isolation="DC branch isolation", recovery="UPS-backed alternate", redundancy="N+1 conceptual", maintenance="STANDARD")
    loads = [
        ("LGT-01", 180), ("LGT-02", 180), ("LGT-03", 180), ("LGT-04", 180), ("LGT-05", 180), ("LGT-06", 180),
        ("PMP-01", 180), ("PMP-02", 180), ("FAN-01", 80), ("FAN-02", 80), ("FAN-03", 80),
        ("HVAC-01", 900), ("HUM-01", 350), ("DEHUM-01", 500), ("UV-01", 120),
    ]
    for cid, power in loads:
        POWER_LOADS.append({"id": cid, "power_w": power, "critical": cid in {"PMP-01","PMP-02","FAN-01","FAN-02","FAN-03","HVAC-01"}})
        add_graph_edge(POWER_GRAPH, "DIST-01", cid, "protected feeder")
    add_graph_edge(POWER_GRAPH, "MAIN-01", "DIST-01", "incoming power")
    add_graph_edge(POWER_GRAPH, "DIST-01", "UPS-01", "critical branch")
    add_graph_edge(POWER_GRAPH, "UPS-01", "PSU-24V", "critical DC")
    add_label(doc, groups["16_LABELS"], "CRITICAL CONTROL POWER / UPS", (1550, 2850, 2050), 26, "electrical")


def build_control(doc, groups):
    g = groups["11_CONTROL"]
    cabinet = add_box(doc, g, "CONTROL_CABINET", (720, 2590, 1020), 360, 260, 1050, "electrical", 15,
                      component_id="CAB-01", subsystem="CONTROL", function="IP66/NEMA 4X conceptual control cabinet",
                      criticality="CRITICAL", failure_mode="Control cabinet failure", failure_detection="Watchdog / communications", isolation="Main + control disconnect",
                      recovery="Safe-state / local backup", redundancy="UPS + I/O reserve", maintenance="ELECTRICAL_ACCESS")
    modules = [
        ("PLC-01", "Deterministic controller", 1080),
        ("IO-01", "Industrial I/O", 930),
        ("RELAY-01", "Output / relay interface", 780),
        ("TB-01", "Terminal blocks", 630),
        ("GND-01", "Grounding bar", 480),
    ]
    for cid, function, z in modules:
        add_box(doc, g, cid, (750, 2640, z), 300, 190, 70, "control",
                component_id=cid, subsystem="CONTROL", function=function,
                criticality="CRITICAL" if cid == "PLC-01" else "IMPORTANT",
                failure_mode="Module failure", failure_detection="Self-test / watchdog", isolation="Circuit isolation",
                recovery="Fail-safe state / spare I/O", redundancy="SPARE" if cid != "PLC-01" else "HOT-STANDBY_PROVISION")
    add_box(doc, g, "HMI", (720, 2830, 1920), 360, 50, 300, "control", 5,
            component_id="HMI-01", subsystem="CONTROL", function="Local supervisory interface",
            criticality="IMPORTANT", failure_mode="HMI unavailable", failure_detection="Heartbeat", isolation="Network isolation",
            recovery="Local control remains autonomous", redundancy="None")
    add_graph_edge(CONTROL_GRAPH, "SYSTEM-STATE", "PLC-01", "deterministic control")
    add_graph_edge(CONTROL_GRAPH, "PLC-01", "SAFETY-01", "control output")
    add_graph_edge(CONTROL_GRAPH, "SAFETY-01", "ACTUATORS", "validated actuation")


def build_network(doc, groups):
    g = groups["12_NETWORK"]
    add_box(doc, g, "EDGE", (1150, 2590, 1250), 320, 260, 260, "control",
            component_id="EDGE-01", subsystem="NETWORK", function="Local edge computer / runtime",
            criticality="IMPORTANT", failure_mode="Edge runtime failure", failure_detection="Heartbeat / process supervision",
            isolation="Network ACL / local VLAN", recovery="Restart runtime / fallback control", redundancy="Local controller independent")
    add_box(doc, g, "SWITCH", (1500, 2590, 1250), 300, 260, 180, "electrical",
            component_id="SW-01", subsystem="NETWORK", function="Industrial Ethernet switch",
            criticality="IMPORTANT", failure_mode="Network failure", failure_detection="Link state", isolation="Port isolation",
            recovery="Local deterministic control continues", redundancy="Spare port")
    add_box(doc, g, "DMZ", (1810, 2590, 1250), 150, 260, 180, "electrical", 10,
            component_id="DMZ-01", subsystem="NETWORK", function="IT/OT boundary provision",
            criticality="IMPORTANT", failure_mode="External network compromise / outage", failure_detection="Network monitoring",
            isolation="Segmentation", recovery="Operate local-first", redundancy="NONE")
    add_graph_edge(DATA_GRAPH, "PLC-01", "EDGE-01", "telemetry")
    add_graph_edge(DATA_GRAPH, "EDGE-01", "HMI-01", "supervisory data")
    add_graph_edge(DATA_GRAPH, "EDGE-01", "AI-01", "analytics input")
    add_graph_edge(DATA_GRAPH, "AI-01", "VALIDATION", "recommendation / intent")


def build_safety(doc, groups):
    g = groups["13_SAFETY"]
    add_box(doc, g, "ESTOP", (1860, 2000, 950), 80, 120, 180, "safety",
            component_id="E-STOP", subsystem="SAFETY", function="Emergency stop provision", criticality="CRITICAL",
            failure_mode="E-stop unavailable", failure_detection="Circuit supervision", isolation="Hardwired safety circuit",
            recovery="Manual reset after safe-state verification", redundancy="Safety circuit reserve")
    add_box(doc, g, "SAFETY_INTERLOCK", (1100, 2500, 1700), 360, 70, 200, "safety",
            component_id="SAFETY-01", subsystem="SAFETY", function="Safety interlock layer", criticality="CRITICAL",
            failure_mode="Interlock failure", failure_detection="Diagnostic supervision", isolation="Hardwired / protected outputs",
            recovery="Safe-state", redundancy="Fail-safe architecture")
    add_box(doc, g, "CONTAINMENT", (60, 2010, 40), 1880, 930, 90, "safety", 75,
            component_id="CONT-01", subsystem="SAFETY", function="Secondary containment / low-point capture",
            criticality="CRITICAL", failure_mode="Leak not contained", failure_detection="LEAK sensors",
            isolation="Drain isolation", recovery="Pump down / service", redundancy="Distributed leak detection")
    add_label(doc, groups["16_LABELS"], "FAIL-SAFE / E-STOP", (1810, 2020, 900), 24, "safety")
    add_graph_edge(SAFETY_GRAPH, "LEAK-01", "SAFETY-01", "leak trip")
    add_graph_edge(SAFETY_GRAPH, "LEAK-02", "SAFETY-01", "leak trip")
    add_graph_edge(SAFETY_GRAPH, "LEAK-03", "SAFETY-01", "leak trip")
    add_graph_edge(SAFETY_GRAPH, "E-STOP", "SAFETY-01", "hardwired emergency stop")
    add_graph_edge(SAFETY_GRAPH, "SAFETY-01", "ACTUATORS", "safe-state gate")


def build_architecture(doc, groups):
    g = groups["15_ARCHITECTURE"]
    # 3D architecture panel near the rear upper space.
    nodes = [
        ("L0_PHYSICAL", "L0 Physical Process", 1300, 500, 2300),
        ("L1_SA", "L1 Sensors / Actuators", 1300, 500, 2100),
        ("L2_CTRL", "L2 Deterministic Control", 1300, 500, 1900),
        ("L3_EDGE", "L3 Edge Runtime", 1300, 500, 1700),
        ("L4_HMI", "L4 Supervisory / HMI", 1300, 500, 1500),
        ("L5_AI", "L5 AI / Analytics", 1300, 500, 1300),
        ("L6_EXT", "L6 Optional External", 1300, 500, 1100),
    ]
    # Put the panel on the visible upper-right of BIO zone.
    for i, (cid, label, x, y, z) in enumerate(nodes):
        add_box(doc, g, cid, (x, y, z), 520, 120, 100, "control", 10,
                component_id=cid, subsystem="ARCHITECTURE", function=label,
                criticality="ARCHITECTURE")
        if i < len(nodes)-1:
            add_pipe_path(doc, g, f"ARCH_LINK_{i}", [(x+260, y+60, z-5), (x+260, y+60, z-100)],
                          18, "air", f"ARCH-L-{i:02d}", "ARCHITECTURE", "Architecture relation")
    # Explicit AI -> intent -> validation -> deterministic chain.
    intent_y = 700
    add_box(doc, g, "AI_INTENT", (1150, intent_y, 850), 500, 120, 100, "control", 10,
            component_id="AI-01", subsystem="ARCHITECTURE", function="Analytics / recommendation / control intent",
            criticality="ADVISORY", failure_mode="AI unavailable / invalid output", failure_detection="Schema + policy validation",
            isolation="Policy boundary", recovery="Ignore intent / continue deterministic control", redundancy="Controller remains autonomous")
    add_box(doc, g, "POLICY_VALIDATE", (1150, intent_y, 650), 500, 120, 100, "safety", 10,
            component_id="POLICY-01", subsystem="ARCHITECTURE", function="Policy / intent validation boundary",
            criticality="CRITICAL", failure_mode="Invalid intent propagation", failure_detection="Validation failure",
            isolation="Drop command", recovery="Default safe policy", redundancy="Deterministic fallback")
    add_box(doc, g, "FAILURE_STATE", (1150, 800, 400), 500, 100, 80, "safety", 10,
            component_id="FSM-01", subsystem="ARCHITECTURE", function="Failure-first state machine",
            criticality="CRITICAL", failure_mode="State transition fault", failure_detection="State invariant checks",
            isolation="Safe state", recovery="Recover and verify", redundancy="Deterministic FSM")
    add_pipe_path(doc, g, "AI_TO_INTENT", [(1410, 562, 1300), (1410, 640, 950)], 20, "control", "ARCH-AI-01", "ARCHITECTURE", "AI advice path")
    add_pipe_path(doc, g, "INTENT_TO_POLICY", [(1400, 760, 850), (1400, 760, 750)], 20, "safety", "ARCH-AI-02", "ARCHITECTURE", "Validation boundary")
    add_pipe_path(doc, g, "POLICY_TO_FSM", [(1400, 760, 650), (1400, 760, 480)], 20, "safety", "ARCH-AI-03", "ARCHITECTURE", "Deterministic control path")
    add_label(doc, groups["16_LABELS"], "AI IS ADVISORY — NO DIRECT SAFETY-CRITICAL ACTUATION", (1030, 930, 1070), 28, "safety")
    add_label(doc, groups["16_LABELS"], "NORMAL → DEVIATION → VALIDATE → ISOLATE → DEGRADE → RECOVER → VERIFY", (760, 820, 320), 22, "safety")
    add_graph_edge(CONTROL_GRAPH, "AI-01", "POLICY-01", "control intent")
    add_graph_edge(CONTROL_GRAPH, "POLICY-01", "PLC-01", "validated control intent")
    add_graph_edge(CONTROL_GRAPH, "PLC-01", "SAFETY-01", "deterministic control")
    add_graph_edge(CONTROL_GRAPH, "SAFETY-01", "ACTUATORS", "safe actuation")


def build_labels_and_legend(doc, groups):
    g = groups["16_LABELS"]
    add_box(doc, g, "LEGEND", (20, 20, 2250), 540, 260, 180, "reference", 15)
    rows = [
        ("BLUE", "Water / process", "water"),
        ("GREEN", "Nutrients / plant", "nutrient"),
        ("DARK", "Electrical / network", "electrical"),
        ("YELLOW", "Sensors / measurement", "sensor"),
        ("RED", "Safety / interlock", "safety"),
        ("TRANSPARENT", "Service clearance", "service"),
    ]
    for i, (_, txt, key) in enumerate(rows):
        add_box(doc, g, f"LEG_{i}", (40, 45+i*32, 2260), 40, 20, 20, key)
        add_label(doc, g, txt, (90, 45+i*32, 2260), 20, key)
    add_label(doc, g, "CPBS ECO-HUB / PARAMETRIC ENGINEERING CONCEPT", (620, 40, 2380), 35, "reference")


def build_bom(doc, groups):
    g = groups["17_BOM"]
    sheet = doc.addObject("Spreadsheet::Sheet", "BOM")
    sheet.Label = "BOM / COMPONENT INVENTORY"
    g.addObject(sheet)
    columns = ["ComponentID", "Subsystem", "Description", "Quantity", "Criticality", "FailureMode", "Redundancy", "MaintenanceClass", "Status", "Power_W", "Volume_L", "Flow_L_min"]
    for c, name in enumerate(columns, 1):
        sheet.set(f"{chr(64+c)}1", name)
    row = 2
    for rec in COMPONENT_RECORDS:
        vals = [
            rec.get("ComponentID", ""), rec.get("Subsystem", ""), rec.get("Description", ""), rec.get("Quantity", 1),
            rec.get("Criticality", ""), rec.get("FailureMode", ""), rec.get("Redundancy", ""), rec.get("MaintenanceClass", ""), rec.get("Status", ""),
            rec.get("Power_W", ""), rec.get("Volume_L", ""), rec.get("Flow_L_min", ""),
        ]
        for c, value in enumerate(vals, 1):
            col = chr(64+c)
            sheet.set(f"{col}{row}", str(value))
        row += 1
    for col in range(1, len(columns)+1):
        letter = chr(64+col)
        try:
            sheet.setColumnWidth(letter, 120)
        except Exception:
            pass
    return sheet


def calculate_metrics():
    total_power = sum(x["power_w"] for x in POWER_LOADS)
    critical_power = sum(x["power_w"] for x in POWER_LOADS if x["critical"])
    return {
        "P_total_W": total_power,
        "P_critical_W": critical_power,
        "P_design_W": total_power * DESIGN["reserve_factor"],
        "P_critical_design_W": critical_power * DESIGN["reserve_factor"],
        "Pipe_length_m": PIPE_LENGTH_MM / 1000.0,
        "Component_count": len(COMPONENT_RECORDS),
        "Sensor_count": sum(1 for r in COMPONENT_RECORDS if r["Subsystem"] == "SENSORS"),
        "Critical_component_count": sum(1 for r in COMPONENT_RECORDS if r["Criticality"] == "CRITICAL"),
    }


def build_calculations(doc, groups):
    g = groups["18_CALCULATIONS"]
    m = calculate_metrics()
    rows = [
        ("Footprint_m2", DESIGN["width_mm"]*DESIGN["length_mm"]/1e6, "DERIVED", "2x3 m envelope"),
        ("Height_mm", DESIGN["height_mm"], "DESIGN_PARAMETER", "Primary envelope"),
        ("ReserveFactor", DESIGN["reserve_factor"], "DESIGN_PARAMETER", "Conceptual reserve factor"),
        ("P_total_W", m["P_total_W"], "ASSUMPTION", "Sum of conceptual connected loads"),
        ("P_critical_W", m["P_critical_W"], "ASSUMPTION", "Critical load subset"),
        ("P_design_W", m["P_design_W"], "DERIVED", "P_total x reserve factor"),
        ("P_critical_design_W", m["P_critical_design_W"], "DERIVED", "Critical load x reserve factor"),
        ("Pipe_length_m", m["Pipe_length_m"], "DERIVED", "Generated routed pipe centerline length"),
        ("Component_count", m["Component_count"], "DERIVED", "Registered engineering objects"),
        ("Sensor_count", m["Sensor_count"], "DERIVED", "Physical sensor objects"),
    ]
    sheet = doc.addObject("Spreadsheet::Sheet", "CALCULATIONS")
    sheet.Label = "CALCULATIONS / ENGINEERING METRICS"
    g.addObject(sheet)
    for c, name in enumerate(("Metric", "Value", "Status", "Basis"), 1):
        sheet.set(f"{chr(64+c)}1", name)
    for r, rowvals in enumerate(rows, 2):
        for c, value in enumerate(rowvals, 1):
            sheet.set(f"{chr(64+c)}{r}", str(value))
    return rows


def build_verification_group(doc, groups, report_lines):
    g = groups["99_VERIFICATION"]
    # Compact report board.
    add_box(doc, g, "VERIFY_BOARD", (1130, 2030, 20), 700, 800, 140, "reference", 12,
            component_id="VERIFY-01", subsystem="VERIFICATION", function="Automated verification report board")
    z = 55
    for line in report_lines[:14]:
        add_label(doc, g, line[:75], (1160, 2070, z), 18, "reference")
        z += 10


def verify_unique_ids():
    seen = set()
    for rec in COMPONENT_RECORDS:
        cid = rec["ComponentID"]
        if cid in seen:
            ERRORS.append(f"Duplicate ComponentID: {cid}")
        seen.add(cid)
    return len(ERRORS) == 0


def verify_subsystems(groups):
    required = [
        "00_REFERENCE","01_STRUCTURE","02_CULTIVATION","03_LIGHTING","04_WATER_PROCESS",
        "05_NUTRIENT_SYSTEM","06_IRRIGATION","07_ENVIRONMENT","08_CO2","09_SENSORS","10_POWER",
        "11_CONTROL","12_NETWORK","13_SAFETY","14_SERVICE_CLEARANCES","15_ARCHITECTURE",
        "16_LABELS","17_BOM","18_CALCULATIONS","99_VERIFICATION"
    ]
    for name in required:
        if name not in groups:
            ERRORS.append(f"Missing subsystem group: {name}")
    return len(ERRORS) == 0


def verify_envelope(doc):
    xmin, ymin, zmin = float("inf"), float("inf"), float("inf")
    xmax, ymax, zmax = float("-inf"), float("-inf"), float("-inf")
    checked = 0
    for obj in doc.Objects:
        if not hasattr(obj, "Shape") or obj.Shape.isNull():
            continue
        if obj.Name in {"Envelope", "BioZoneRef", "TechZoneRef", "VERIFY_BOARD"}:
            continue
        try:
            bb = obj.Shape.BoundBox
            xmin = min(xmin, bb.XMin); ymin = min(ymin, bb.YMin); zmin = min(zmin, bb.ZMin)
            xmax = max(xmax, bb.XMax); ymax = max(ymax, bb.YMax); zmax = max(zmax, bb.ZMax)
            checked += 1
        except Exception:
            continue
    tol = 0.5
    ok = (xmin >= -tol and ymin >= -tol and zmin >= -tol and
          xmax <= DESIGN["width_mm"]+tol and ymax <= DESIGN["length_mm"]+tol and zmax <= DESIGN["height_mm"]+tol)
    if not ok:
        ERRORS.append(f"Envelope violation actual bounds=({xmin:.1f},{ymin:.1f},{zmin:.1f})-({xmax:.1f},{ymax:.1f},{zmax:.1f})")
    return ok, (xmin,ymin,zmin,xmax,ymax,zmax), checked


def verify_topology():
    required_edges = {
        ("RES-01", "PMP-01"), ("RES-01", "PMP-02"), ("PMP-01", "FIL-01"), ("PMP-02", "FIL-01"),
        ("FIL-01", "UV-01"), ("UV-01", "MIX-01"), ("MIX-01", "MAN-SUP"), ("MAN-RET", "RES-01"),
    }
    existing = {(a,b) for a,b,_ in FLUID_GRAPH}
    missing = [e for e in required_edges if e not in existing]
    if missing:
        ERRORS.append("Missing fluid topology edges: " + ", ".join(f"{a}->{b}" for a,b in missing))
    for a,b in [("PMP-01","FIL-01"),("PMP-02","FIL-01")]:
        if (a,b) not in existing:
            WARNINGS.append(f"No pump path: {a}->{b}")
    return not missing


def verify_control():
    pairs = {(a,b) for a,b,_ in CONTROL_GRAPH}
    required = [("SYSTEM-STATE","PLC-01"),("PLC-01","SAFETY-01"),("SAFETY-01","ACTUATORS"),
                ("AI-01","POLICY-01"),("POLICY-01","PLC-01")]
    missing = [p for p in required if p not in pairs]
    if missing:
        ERRORS.append("Missing control edges: " + ", ".join(f"{a}->{b}" for a,b in missing))
    for a,b,_ in CONTROL_GRAPH:
        if a == "AI-01" and b == "ACTUATORS":
            ERRORS.append("AI direct actuator control detected")
    return not missing


def verify_power():
    pairs = {(a,b) for a,b,_ in POWER_GRAPH}
    ok = ("MAIN-01","DIST-01") in pairs and ("DIST-01","UPS-01") in pairs and ("UPS-01","PSU-24V") in pairs
    if not ok:
        ERRORS.append("Incomplete critical power chain")
    return ok


def verify_redundancy():
    ids = set(COMPONENT_OBJECTS)
    checks = {
        "N+1 pump": {"PMP-01","PMP-02"}.issubset(ids),
        "UPS": "UPS-01" in ids,
        "Leak sensors": {"LEAK-01","LEAK-02","LEAK-03"}.issubset(ids),
        "Dual air temperature": {"T-AIR-01","T-AIR-02"}.issubset(ids),
        "Dual RH": {"RH-AIR-01","RH-AIR-02"}.issubset(ids),
    }
    for label, ok in checks.items():
        if not ok:
            WARNINGS.append("Redundancy gap: " + label)
    return all(checks.values())


def verify_sensor_coverage():
    ids = set(COMPONENT_OBJECTS)
    required_groups = [
        {"T-AIR-01","T-AIR-02"}, {"RH-AIR-01","RH-AIR-02"}, {"CO2-SENSOR"},
        {"T-WTR-01"}, {"PH-01"}, {"EC-01"}, {"ORP-01"}, {"LEVEL-01"}, {"FLOW-01"},
        {"PRESS-01"}, {"LEAK-01"}, {"PAR-01"}
    ]
    ok = True
    for group in required_groups:
        if not (ids & group):
            WARNINGS.append("Unobserved critical domain: " + ",".join(sorted(group)))
            ok = False
    return ok


def verify_clearances(doc):
    # Heuristic: check clearance volumes against the specific served component only.
    collisions = []
    for item in SERVICE_VOLUMES:
        target = COMPONENT_OBJECTS.get(item["for_id"])
        svc = item["obj"]
        if target is None or not hasattr(target, "Shape") or svc.Shape.isNull():
            continue
        try:
            common = svc.Shape.common(target.Shape)
            if not common.isNull() and common.Volume > 1.0:
                collisions.append((item["for_id"], item["class"]))
        except Exception:
            pass
    for cid, cls in collisions:
        WARNINGS.append(f"Service clearance intersects served component: {cid} ({cls})")
    return len(collisions) == 0, collisions


def verify_object_integrity(doc):
    bad = []
    for obj in doc.Objects:
        if hasattr(obj, "Shape"):
            try:
                if not obj.Shape.isNull() and not obj.Shape.isValid():
                    bad.append(obj.Name)
            except Exception:
                pass
    if bad:
        ERRORS.append("Invalid shapes: " + ", ".join(bad[:20]))
    return not bad


def verification_report(doc, groups):
    report = []
    subsys_ok = verify_subsystems(groups)
    ids_ok = verify_unique_ids()
    env_ok, bounds, shape_count = verify_envelope(doc)
    topo_ok = verify_topology()
    power_ok = verify_power()
    ctrl_ok = verify_control()
    red_ok = verify_redundancy()
    sens_ok = verify_sensor_coverage()
    clear_ok, collisions = verify_clearances(doc)
    obj_ok = verify_object_integrity(doc)
    report += [
        f"Subsystem groups: {'PASS' if subsys_ok else 'ERROR'}",
        f"Unique ComponentID: {'PASS' if ids_ok else 'ERROR'}",
        f"Envelope: {'PASS' if env_ok else 'ERROR'}",
        f"Fluid topology: {'PASS' if topo_ok else 'ERROR'}",
        f"Power topology: {'PASS' if power_ok else 'ERROR'}",
        f"Control topology: {'PASS' if ctrl_ok else 'ERROR'}",
        f"Redundancy: {'PASS' if red_ok else 'WARN'}",
        f"Sensor coverage: {'PASS' if sens_ok else 'WARN'}",
        f"Service clearances: {'PASS' if clear_ok else 'WARN'}",
        f"Object integrity: {'PASS' if obj_ok else 'ERROR'}",
        f"Actual bounds: X={bounds[3]-bounds[0]:.1f} Y={bounds[4]-bounds[1]:.1f} Z={bounds[5]-bounds[2]:.1f} mm",
        f"Geometry objects checked: {shape_count}",
        f"Warnings: {len(WARNINGS)}",
        f"Errors: {len(ERRORS)}",
    ]
    return report


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_verification_outputs(report_lines, metrics):
    bom_path = os.path.join(OUTPUT_DIR, "CPBS_ECOHUB_BOM.csv")
    calc_path = os.path.join(OUTPUT_DIR, "CPBS_ECOHUB_CALCULATIONS.csv")
    report_path = os.path.join(OUTPUT_DIR, "CPBS_ECOHUB_VERIFICATION.txt")
    headers = ["ComponentID","Subsystem","Description","Quantity","Criticality","FailureMode","Redundancy","MaintenanceClass","Status","Power_W","Volume_L","Flow_L_min"]
    bom_rows = []
    for r in COMPONENT_RECORDS:
        bom_rows.append([r.get(h, "") for h in headers])
    write_csv(bom_path, headers, bom_rows)
    calc_rows = [(k, v, "DERIVED") for k,v in metrics.items()]
    write_csv(calc_path, ["Metric","Value","Status"], calc_rows)
    text = []
    text.append("CPBS ECO-HUB / PLANT LIFE-SUPPORT STATION VERIFICATION\n")
    text.append("DESIGN STATUS: CONCEPTUAL / UNVERIFIED\n")
    text.append("\n".join(report_lines))
    if WARNINGS:
        text.append("\nWARNINGS:")
        text.extend("- " + x for x in sorted(set(WARNINGS)))
    if ERRORS:
        text.append("\nERRORS:")
        text.extend("- " + x for x in sorted(set(ERRORS)))
    text.append("\nASSUMPTIONS:")
    text.extend("- " + x for x in ASSUMPTIONS)
    write_text(report_path, "\n".join(text) + "\n")
    return bom_path, calc_path, report_path


def print_report(report_lines, metrics, fcstd_path, output_paths):
    print("="*72)
    print("CPBS ECO-HUB / PLANT LIFE-SUPPORT STATION")
    print("BUILD COMPLETE")
    print("="*72)
    print(f"Envelope: X={DESIGN['width_mm']:.0f} Y={DESIGN['length_mm']:.0f} Z={DESIGN['height_mm']:.0f} mm")
    print(f"BIO zone:  Y=0..{DESIGN['bio_zone_y_mm']:.0f} mm")
    print(f"TECH zone: Y={DESIGN['bio_zone_y_mm']:.0f}..{DESIGN['length_mm']:.0f} mm")
    print("\nVERIFICATION")
    for line in report_lines:
        print("  " + line)
    print("\nMETRICS")
    for k, value in metrics.items():
        print(f"  {k}: {value}")
    print("\nWARNINGS")
    for x in sorted(set(WARNINGS)):
        print("  - " + x)
    print("\nERRORS")
    for x in sorted(set(ERRORS)):
        print("  - " + x)
    print("\nOUTPUTS")
    print("  FCStd: " + fcstd_path)
    for p in output_paths:
        print("  File:  " + p)
    print("="*72)


def main():
    global WARNINGS, ERRORS, COMPONENT_RECORDS, COMPONENT_OBJECTS
    WARNINGS = []
    ERRORS = []
    COMPONENT_RECORDS = []
    COMPONENT_OBJECTS = {}

    doc = App.newDocument(DESIGN["name"])
    App.setActiveDocument(doc.Name)
    groups = {}
    for name in [
        "00_REFERENCE","01_STRUCTURE","02_CULTIVATION","03_LIGHTING","04_WATER_PROCESS",
        "05_NUTRIENT_SYSTEM","06_IRRIGATION","07_ENVIRONMENT","08_CO2","09_SENSORS","10_POWER",
        "11_CONTROL","12_NETWORK","13_SAFETY","14_SERVICE_CLEARANCES","15_ARCHITECTURE",
        "16_LABELS","17_BOM","18_CALCULATIONS","99_VERIFICATION"
    ]:
        groups[name] = add_group(doc, name)

    build_reference(doc, groups)
    build_structure(doc, groups)
    build_cultivation(doc, groups)
    build_lighting(doc, groups)
    build_water_process(doc, groups)
    build_nutrient_system(doc, groups)
    build_irrigation(doc, groups)
    build_environment(doc, groups)
    build_co2(doc, groups)
    build_sensors(doc, groups)
    build_power(doc, groups)
    build_control(doc, groups)
    build_network(doc, groups)
    build_safety(doc, groups)
    build_architecture(doc, groups)
    build_labels_and_legend(doc, groups)
    build_bom(doc, groups)
    metrics = calculate_metrics()
    build_calculations(doc, groups)

    doc.recompute()
    report_lines = verification_report(doc, groups)
    build_verification_group(doc, groups, report_lines)
    doc.recompute()

    fcstd_path = os.path.join(OUTPUT_DIR, "CPBS_ECOHUB_STATION.FCStd")
    doc.saveAs(fcstd_path)

    output_paths = write_verification_outputs(report_lines, metrics)

    if Gui is not None and getattr(App, "GuiUp", False):
        try:
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()
        except Exception as exc:
            WARNINGS.append("GUI view-fit unavailable: " + str(exc))

    print_report(report_lines, metrics, fcstd_path, output_paths)
    return doc


if __name__ == "__main__":
    main()
