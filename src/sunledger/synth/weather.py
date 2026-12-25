"""Real daily sunlight at each demo location: NASA POWER satellite data, kWh/m2 on flat ground, to the nearest 0.15.

sunlight.csv was fetched once from power.larc.nasa.gov (ALLSKY_SFC_SW_DWN). It covers 1 Aug 2025 to 19 Nov 2026.
"""

from __future__ import annotations

import csv
import math
from datetime import date
from pathlib import Path

SUNLIGHT = Path(__file__).parent / "sunlight.csv"


def season(day: date, peak_doy: int) -> float:
    """Cosine weight in [-1, 1] peaking on `peak_doy`."""
    return math.cos(2 * math.pi * (day.timetuple().tm_yday - peak_doy) / 365.25)


def irradiance_by_postcode(start: date, end: date) -> dict[str, dict[date, float]]:
    """{postcode: {day: kWh/m2}}. A column covers every postcode in its heading. A missing day repeats the day before."""
    with SUNLIGHT.open(encoding="utf-8", newline="") as f:
        rows = {date.fromisoformat(r.pop("date")): r for r in csv.DictReader(f)}
    if start not in rows or end not in rows:
        raise ValueError(f"The demo's sunlight data covers {min(rows)} to {max(rows)} only.")
    result: dict[str, dict[date, float]] = {}
    for column in rows[start]:
        series, last = {}, 0.0
        for day, row in rows.items():
            last = float(row[column] or last)
            if start <= day <= end:
                series[day] = last
        result |= dict.fromkeys(column.split(), series)
    return result
