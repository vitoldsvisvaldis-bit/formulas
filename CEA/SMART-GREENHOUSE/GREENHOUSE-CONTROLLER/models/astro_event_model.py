# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Astro event model for angular conjunctions, visibility filtering, and rarity scoring."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional

@dataclass
class OrbitalBody:
    name: str
    semi_major_axis_au: float
    orbital_period_days: float
    mean_longitude_deg: float = 0.0

@dataclass
class ObservationEvent:
    body_a: OrbitalBody
    body_b: OrbitalBody
    time: datetime
    angular_separation_deg: float
    solar_elongation_a_deg: float
    solar_elongation_b_deg: float
    elevation_deg: Optional[float]
    classification: str
    effect_score: float


def normalize_angle(deg: float) -> float:
    result = deg % 360.0
    return result if result >= 0 else result + 360.0


def orbital_longitude(body: OrbitalBody, time: datetime, epoch: datetime) -> float:
    days = (time - epoch).total_seconds() / 86400.0
    mean_motion = 360.0 / body.orbital_period_days
    return normalize_angle(body.mean_longitude_deg + mean_motion * days)


def angular_separation(lon1: float, lon2: float) -> float:
    diff = abs(lon1 - lon2)
    return min(diff, 360.0 - diff)


def classify_event(angle: float, elongation: float, elevation: Optional[float]) -> str:
    if angle <= 0.5 and elongation >= 20 and (elevation is None or elevation > 5):
        return "extreme"
    if angle <= 1.5 and elongation >= 15 and (elevation is None or elevation > 2):
        return "tight"
    if angle <= 3.0:
        return "close"
    return "ordinary"


def compute_effect_score(angle: float, elongation: float, classification: str) -> float:
    base = max(0.01, 10.0 - angle)
    elong_factor = 1.0 if elongation >= 40 else 0.7 if elongation >= 20 else 0.4
    cls_weight = {
        "extreme": 4.0,
        "tight": 2.5,
        "close": 1.5,
        "ordinary": 1.0,
    }[classification]
    return round(base * elong_factor * cls_weight, 3)


def is_visible(angle: float, elongation: float, elevation: Optional[float]) -> bool:
    if angle > 5.0:
        return False
    if elongation < 10.0:
        return False
    if elevation is not None and elevation < 0.0:
        return False
    return True


def find_conjunctions(
    body_a: OrbitalBody,
    body_b: OrbitalBody,
    start: datetime,
    end: datetime,
    step: timedelta,
    epoch: Optional[datetime] = None,
) -> List[ObservationEvent]:
    if epoch is None:
        epoch = datetime(2000, 1, 1)

    events: List[ObservationEvent] = []
    best: Optional[ObservationEvent] = None

    time = start
    while time <= end:
        lon_a = orbital_longitude(body_a, time, epoch)
        lon_b = orbital_longitude(body_b, time, epoch)
        angle = angular_separation(lon_a, lon_b)
        elong_a = angular_separation(lon_a, 0.0)
        elong_b = angular_separation(lon_b, 0.0)
        elongation = min(elong_a, elong_b)

        classification = classify_event(angle, elongation, None)
        effect_score = compute_effect_score(angle, elongation, classification)
        event = ObservationEvent(
            body_a=body_a,
            body_b=body_b,
            time=time,
            angular_separation_deg=angle,
            solar_elongation_a_deg=elong_a,
            solar_elongation_b_deg=elong_b,
            elevation_deg=None,
            classification=classification,
            effect_score=effect_score,
        )

        if best is None or angle < best.angular_separation_deg:
            best = event

        if is_visible(angle, elongation, None):
            events.append(event)

        time += step

    if best is not None and not any(ev.time == best.time for ev in events):
        if best.classification != "ordinary" or is_visible(best.angular_separation_deg, min(best.solar_elongation_a_deg, best.solar_elongation_b_deg), None):
            events.append(best)

    return sorted(events, key=lambda ev: (ev.time, ev.angular_separation_deg))


def rarity_label(effect_score: float) -> str:
    if effect_score >= 25:
        return "very rare"
    if effect_score >= 15:
        return "rare"
    if effect_score >= 8:
        return "notable"
    return "common"


def default_planets() -> List[OrbitalBody]:
    return [
        OrbitalBody(name="Mercury", semi_major_axis_au=0.387, orbital_period_days=88.0, mean_longitude_deg=252.0),
        OrbitalBody(name="Venus", semi_major_axis_au=0.723, orbital_period_days=225.0, mean_longitude_deg=181.0),
        OrbitalBody(name="Earth", semi_major_axis_au=1.000, orbital_period_days=365.25, mean_longitude_deg=100.0),
        OrbitalBody(name="Mars", semi_major_axis_au=1.524, orbital_period_days=687.0, mean_longitude_deg=355.0),
        OrbitalBody(name="Jupiter", semi_major_axis_au=5.203, orbital_period_days=4333.0, mean_longitude_deg=34.0),
        OrbitalBody(name="Saturn", semi_major_axis_au=9.537, orbital_period_days=10759.0, mean_longitude_deg=50.0),
    ]


def example_usage() -> None:
    start = datetime(2025, 1, 1)
    end = datetime(2030, 1, 1)
    step = timedelta(days=5)
    venus = OrbitalBody(name="Venus", semi_major_axis_au=0.723, orbital_period_days=225.0, mean_longitude_deg=181.0)
    jupiter = OrbitalBody(name="Jupiter", semi_major_axis_au=5.203, orbital_period_days=4333.0, mean_longitude_deg=34.0)

    events = find_conjunctions(venus, jupiter, start, end, step)
    for ev in events:
        label = rarity_label(ev.effect_score)
        print(f"{ev.time.date()} {ev.body_a.name}/{ev.body_b.name}: sep={ev.angular_separation_deg:.2f}°, elong={min(ev.solar_elongation_a_deg, ev.solar_elongation_b_deg):.1f}°, class={ev.classification}, score={ev.effect_score}, rarity={label}")


if __name__ == "__main__":
    example_usage()
