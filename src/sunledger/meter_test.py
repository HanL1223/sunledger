"""Battery capacity test from the owner's own smart meter file (NEM12): no battery API and no extra hardware.

The owner charges the battery full, then forces it to discharge to the grid after dark. With no solar, every kWh
exported came from the battery. The house also draws from the battery during the test, so export alone is a floor;
adding the house load seen just after the battery empties gives the estimate. Times are AEST, as NEM12 requires.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from statistics import median

AEST = timezone(timedelta(hours=10))
DARK_FROM, DARK_TO = 20, 4  # hours, AEST: dark in every NEM state all year
MIN_EXPORT_KW = 0.5  # below this it is noise, not a forced discharge
MIN_TEST_KWH = 1.0
EMPTY_IMPORT_KW = 0.05  # the house must be back on the grid after the test, or the battery was not empty
MEETS, SHORT = 0.95, 0.85  # provisional: the gap between them covers inverter losses and load error
SCALE = {"KWH": 1.0, "WH": 0.001, "MWH": 1000.0}


@dataclass(frozen=True)
class Result:
    start: datetime
    end: datetime
    exported_kwh: float
    house_kw: float
    estimated_kwh: float
    expected_kwh: float
    ratio: float
    verdict: str  # meets | short | unclear
    notes: tuple[str, ...]


def read_nem12(lines: Iterable[str]) -> tuple[int, dict[datetime, list[float]], set[date]]:
    """Return the interval minutes, {interval start: [import kWh, export kWh]} and the days with readings not marked actual."""
    data: dict[datetime, list[float]] = defaultdict(lambda: [0.0, 0.0])
    minutes, side, scale, not_actual, meters = 0, None, 1.0, set(), set()
    for row in csv.reader(lines):
        if not row:
            continue
        if row[0] == "200":
            meters.add(row[1])
            side = {"E": 0, "B": 1}.get(row[4][:1].upper())  # E = from the grid, B = to the grid
            scale = SCALE.get(row[7].strip().upper(), 0.0)
            if side is not None and scale:
                if minutes and minutes != int(row[8]):
                    raise ValueError("The file mixes interval lengths. Download one meter's data on its own.")
                minutes = int(row[8])
        elif row[0] == "300" and side is not None and scale:
            count = 1440 // minutes
            day = datetime.strptime(row[1], "%Y%m%d").replace(tzinfo=AEST)
            for i, value in enumerate(row[2 : 2 + count]):
                data[day + timedelta(minutes=i * minutes)][side] += float(value or 0) * scale
            if row[2 + count][:1].upper() != "A":
                not_actual.add(day.date())
    if not data:
        raise ValueError("No interval readings found. Ask for the detailed (NEM12) file.")
    if len(meters) > 1:
        raise ValueError("The file covers more than one meter. Download one at a time.")
    return minutes, dict(data), not_actual


def _is_dark(t: datetime) -> bool:
    return t.hour >= DARK_FROM or t.hour < DARK_TO


def assess(lines: Iterable[str], quoted_kwh: float, reserve_pct: float = 0) -> Result:
    """Find the largest night-time export and compare it with the quoted usable kWh, less any reserve kept."""
    minutes, data, not_actual = read_nem12(lines)
    step, hours = timedelta(minutes=minutes), minutes / 60

    def exported(t: datetime) -> float:
        return data[t][1] if t in data else 0.0

    runs: list[list[datetime]] = []
    for t in sorted(data):
        if _is_dark(t) and exported(t) / hours >= MIN_EXPORT_KW:
            if runs and runs[-1][-1] + step == t:
                runs[-1].append(t)
            else:
                runs.append([t])
    run = max(runs, key=lambda r: sum(map(exported, r)), default=[])
    if sum(map(exported, run)) < MIN_TEST_KWH:
        raise ValueError("No night-time battery discharge found. Run the test after 8 pm AEST, then download again.")

    first, last = run[0] - step, run[-1] + step  # part-intervals at each end
    began_early = not _is_dark(first) and exported(first) / hours >= MIN_EXPORT_KW
    total = sum(map(exported, run)) + sum(exported(t) for t in (first, last) if _is_dark(t))
    after = [last + step * i for i in range(1, 1 + 120 // minutes)]
    house = median([data[t][0] / hours for t in after if t in data] or [0.0])
    peak = max(map(exported, run)) / hours
    estimate = total + house * total / peak
    expected = quoted_kwh * (1 - reserve_pct / 100)

    notes = []
    if began_early:
        notes.append("The discharge began before 8 pm AEST, so part of it was not counted.")
    if house < EMPTY_IMPORT_KW:
        notes.append("The house did not go back to grid power afterwards, so the battery may not have been empty.")
    actual = not_actual.isdisjoint(t.date() for t in (*run, last, *after))
    if not actual:
        notes.append("Some readings that night are not marked as actual reads.")
    if actual and total / expected >= MEETS:
        verdict = "meets"  # the export alone shows it
    elif notes:
        verdict = "unclear"
    else:
        ratio = estimate / expected
        verdict = "meets" if ratio >= MEETS else "short" if ratio < SHORT else "unclear"
    return Result(run[0], last, total, house, estimate, expected, estimate / expected, verdict, tuple(notes))
