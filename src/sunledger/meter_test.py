"""Battery capacity tests from the owner's own smart meter file (NEM12): no battery API and no extra hardware.

Home test (`assess`): finds the night discharge in the file by its export.
Business test (`assess_site`): for sites that cannot export. The tester gives the start and end times.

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
from statistics import fmean, median, stdev

AEST = timezone(timedelta(hours=10))
DARK_FROM, DARK_TO = 20, 4  # hours, AEST: dark in every NEM state all year
MIN_EXPORT_KW = 0.5  # below this it is noise, not a forced discharge
MIN_TEST_KWH = 1.0
BASELINE = timedelta(hours=2)  # quiet time measured on each side of a business test
MAX_MARGIN = 0.10  # above this the site load moved too much to judge the battery
EMPTY_IMPORT_KW = 0.05  # the house must be back on the grid after the test, or the battery was not empty
AGREE = 0.05  # two nights within 5% count as a repeat
MEETS, SHORT = 0.95, 0.85  # provisional: the gap between them covers inverter losses and load error
ESTIMATED_READS = "Some readings that night are not marked as actual reads."
NOT_FULL = "The battery was not confirmed at 100% at the start, so a low result proves nothing."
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
    repeats: int  # other complete nights that agree with this one

    @property
    def complete(self) -> bool:
        return not self.notes


def read_nem12(lines: Iterable[str]) -> tuple[int, dict[datetime, list[float]], set[date]]:
    """Return the interval minutes, {interval start: [import, export] kWh} and the days not marked actual."""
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


@dataclass(frozen=True)
class _Night:
    start: datetime
    end: datetime
    exported_kwh: float
    house_kw: float
    estimated_kwh: float
    notes: tuple[str, ...]


def _nights(lines: Iterable[str]) -> list[_Night]:
    """Measure every night-time discharge in the file, largest export first."""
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

    nights = []
    for run in runs:
        if sum(map(exported, run)) < MIN_TEST_KWH:
            continue
        first, last = run[0] - step, run[-1] + step  # part-intervals at each end
        total = sum(map(exported, run)) + sum(exported(t) for t in (first, last) if _is_dark(t))
        after = [last + step * i for i in range(1, 1 + 120 // minutes)]
        house = median([data[t][0] / hours for t in after if t in data] or [0.0])
        estimate = total + house * total * hours / max(map(exported, run))
        notes = []
        if not _is_dark(first) and exported(first) / hours >= MIN_EXPORT_KW:
            notes.append("The discharge began before 8 pm AEST, so part of it was not counted.")
        if house < EMPTY_IMPORT_KW:
            notes.append("The house did not go back to grid power afterwards, so the battery may not have been empty.")
        if not not_actual.isdisjoint(t.date() for t in (*run, last, *after)):
            notes.append(ESTIMATED_READS)
        nights.append(_Night(run[0], last, total, house, estimate, tuple(notes)))
    return sorted(nights, key=lambda n: n.exported_kwh, reverse=True)


def assess(lines: Iterable[str], quoted_kwh: float, reserve_pct: float = 0, started_full: bool = False) -> Result:
    """Compare the largest night-time discharge with the quoted usable kWh, less any reserve kept."""
    nights = _nights(lines)
    if not nights:
        raise ValueError("No night-time battery discharge found. Run the test after 8 pm AEST, then download again.")
    best, *others = nights
    expected = quoted_kwh * (1 - reserve_pct / 100)
    ratio, notes = best.estimated_kwh / expected, list(best.notes)
    repeats = sum(not n.notes and abs(n.estimated_kwh / best.estimated_kwh - 1) <= AGREE for n in others)

    if ESTIMATED_READS not in notes and best.exported_kwh / expected >= MEETS:
        verdict = "meets"  # the export alone shows it, wherever the battery started
    else:
        if not started_full:
            notes.append(NOT_FULL)
        verdict = "unclear" if notes or SHORT <= ratio < MEETS else "meets" if ratio >= MEETS else "short"
    return Result(
        best.start, best.end, best.exported_kwh, best.house_kw, best.estimated_kwh, expected, ratio, verdict, tuple(notes), repeats
    )


@dataclass(frozen=True)
class SiteResult:
    start: datetime
    end: datetime
    load_kw: float
    estimated_kwh: float
    margin_kwh: float  # how far the estimate could move, from how much the site load moved
    expected_kwh: float
    ratio: float
    verdict: str  # meets | short | unclear
    notes: tuple[str, ...]
    repeats: int = 0

    @property
    def complete(self) -> bool:
        return not self.notes


def _net_kw(data: dict[datetime, list[float]], times: list[datetime], hours: float) -> list[float]:
    if any(t not in data for t in times):
        raise ValueError("The file has no readings for part of the test, or for the two hours on each side of it.")
    return [(data[t][0] - data[t][1]) / hours for t in times]


def assess_site(
    lines: Iterable[str], start: datetime, end: datetime, quoted_kwh: float, reserve_pct: float = 0, started_full: bool = False
) -> SiteResult:
    """Battery output = the site's usual load minus what the meter recorded while the battery discharged.

    The battery must be idle for two hours before and after, so the meter shows the usual load.
    """
    minutes, data, not_actual = read_nem12(lines)
    step, hours = timedelta(minutes=minutes), minutes / 60
    if end <= start:
        raise ValueError("The test must end after it starts.")
    first = start - timedelta(minutes=(start.hour * 60 + start.minute) % minutes)
    during = [first + step * i for i in range(-(-(end - first) // step))]
    stop, quiet = during[-1] + step, BASELINE // step
    before, after = [first - step * i for i in range(quiet, 0, -1)], [stop + step * i for i in range(quiet)]
    load_before, load_after = _net_kw(data, before, hours), _net_kw(data, after, hours)
    load, length = fmean(load_before + load_after), len(during) * hours
    drift = abs(fmean(load_before) - fmean(load_after)) / 2
    margin = length * max(drift, stdev(load_before + load_after))
    estimate = load * length - sum(_net_kw(data, during, hours)) * hours
    if estimate < MIN_TEST_KWH:
        raise ValueError("The meter shows no battery discharge between those times. Check the times are in AEST.")

    expected = quoted_kwh * (1 - reserve_pct / 100)
    ratio, notes = estimate / expected, []
    if not all(map(_is_dark, (*before, *during, *after))):
        notes.append("Part of the test was in daylight, so solar could change the result.")
    if margin / expected > MAX_MARGIN:
        notes.append("The site's load moved too much during the test to judge the battery.")
    if not not_actual.isdisjoint(t.date() for t in (*before, *during, *after)):
        notes.append(ESTIMATED_READS)
    low, high = (estimate - margin) / expected, (estimate + margin) / expected
    verdict = "unclear" if notes else "meets" if ratio >= MEETS and low >= SHORT else "short" if high < SHORT else "unclear"
    if verdict != "meets" and not started_full:
        verdict = "unclear"
        notes.append(NOT_FULL)
    return SiteResult(first, stop, load, estimate, margin, expected, ratio, verdict, tuple(notes))


def trace(lines: Iterable[str], start: datetime, end: datetime) -> list[tuple[int, float]]:
    """Net grid kW around the test as [minutes from start, kW]. It carries no date, so it says less about the home."""
    minutes, data, _ = read_nem12(lines)
    span = [t for t in sorted(data) if start - BASELINE <= t < end + BASELINE]
    return [(int((t - start).total_seconds() // 60), round((data[t][0] - data[t][1]) * 60 / minutes, 3)) for t in span]


@dataclass(frozen=True)
class Study:
    """Tally for the first field test. The pass marks are the go or stop rule in docs/BUSINESS_REVIEW.md."""

    homes: int
    usable: int
    short: int
    confirmed: int  # short on two or more nights

    HOMES, USABLE, SHORT_HOMES = 30, 25, 3

    @property
    def decision(self) -> str:
        if self.homes < self.HOMES:
            return f"keep testing: {self.HOMES - self.homes} homes to go"
        return "go on" if self.usable >= self.USABLE and self.short >= self.SHORT_HOMES else "stop or change the plan"


def tally(results: Iterable[Result | SiteResult | None]) -> Study:
    """Count results across homes. None is a home whose file could not be read."""
    rows = list(results)
    usable = [r for r in rows if r and (r.complete or r.verdict == "meets")]
    short = [r for r in usable if r.verdict == "short"]
    return Study(len(rows), len(usable), len(short), sum(r.repeats > 0 for r in short))
