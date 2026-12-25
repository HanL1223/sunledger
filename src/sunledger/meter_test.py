"""Battery capacity test from the customer's own smart meter file (NEM12): no battery API and no extra hardware.

The battery is held idle for an hour, run until it stops, then held idle for another, starting at midnight on three
nights. What it supplied is the site's usual load minus what the meter recorded. Homes that can export are found in
the file by their export; for other sites the tester gives the times. The design was chosen on real half-hourly data
from 300 homes (research/real_homes.py). Times are AEST, as NEM12 requires.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from statistics import fmean, median, stdev

AEST = timezone(timedelta(hours=10))
DARK_FROM, DARK_TO = 20, 4  # hours, AEST: dark in every NEM state all year
MIN_EXPORT_KW = 0.5  # below this it is noise, not a forced discharge
MIN_TEST_KWH = 1.0
IDLE = timedelta(hours=1)  # quiet time measured on each side of the test
MAX_MARGIN = 0.10  # above this the site's load moved too much to judge the battery
MAX_RATIO = 1.10  # well over the quote means something else changed
AGREE = 0.05  # nights within 5% of the middle one agree
MEETS, SHORT = 0.95, 0.85  # provisional: clean results in between are "close", as some energy is lost as heat
SCALE = {"KWH": 1.0, "WH": 0.001, "MWH": 1000.0}

NOTE_LIGHT = "Part of the test was in daylight, so solar could change the result."
NOTE_READS = "Some readings that night are missing or are not actual reads."
NOTE_LOAD = "Power use moved too much around the test to judge the battery."
NOTE_OVER = "The result is well over the quote, so something else must have changed during the test."
NOTE_NIGHTS = "This needs at least two nights that agree."
NOTE_MAYBE = "It looks under 85% of the quote, but power use moved too much to be sure."
NOTE_FULL = "Nobody confirmed the battery was at 100% at the start, so a low result cannot be trusted."


class MixedIntervals(Exception):
    pass


@dataclass(frozen=True)
class Night:
    start: datetime
    end: datetime
    exported_kwh: float
    load_kw: float
    estimated_kwh: float
    margin_kwh: float  # how far the estimate could move, from how much the load moved while the battery was idle
    notes: tuple[str, ...]


@dataclass(frozen=True)
class Result:
    night: Night
    expected_kwh: float
    ratio: float
    verdict: str  # meets | close | short | unclear
    notes: tuple[str, ...]
    repeats: int  # other clean nights that agree with this one

    @property
    def complete(self) -> bool:
        return self.verdict != "unclear"


def read_nem12(lines: Iterable[str], main_only: bool = False) -> tuple[int, dict[datetime, list[float]], set[date]]:
    """Return the interval minutes, {interval start: [import, export] kWh} and the days that cannot be relied on."""
    days: dict[tuple[int, str, str, date], tuple[list[float], bool]] = {}  # a corrected copy of a day replaces the first
    minutes, side, channel, serial, scale, meters = 0, None, "", "", 0.0, set()
    for row in csv.reader(lines):
        if not row:
            continue
        try:
            if row[0] == "200":
                meters.add(row[1])
                channel, serial, scale = row[4].strip().upper(), row[6].strip(), SCALE.get(row[7].strip().upper(), 0.0)
                side = {"E": 0, "B": 1}.get(channel[:1]) if scale else None  # E = from the grid, B = to the grid
                if main_only and side == 0 and channel[1:] != "1":
                    side = None  # a home's second channel is usually off-peak hot water, which the battery cannot feed
                if side is not None:
                    if minutes and minutes != int(row[8]):
                        raise MixedIntervals
                    minutes = int(row[8])
            elif row[0] == "300" and side is not None:
                values, quality = row[2 : 2 + 1440 // minutes], row[2 + 1440 // minutes]
                day = date.fromisoformat(row[1])
                usable = quality[:1].upper() == "A" and all(v.strip() for v in values)
                days[side, channel, serial, day] = [float(v or 0) * scale for v in values], usable
        except MixedIntervals:
            raise ValueError("The file mixes interval lengths. Ask for only the dates around the test.") from None
        except (IndexError, ValueError, ZeroDivisionError):
            raise ValueError("A row in the file is damaged or cut short. Download it again.") from None
    if not days:
        raise ValueError("No interval readings found. Ask for the detailed (NEM12) file.")
    if not any(key[0] == 0 for key in days):  # without it, energy used in the building would look like a weak battery
        raise ValueError("The file has no main grid-use readings (E1). Ask for every channel.")
    if len(meters) > 1:
        raise ValueError("The file covers more than one meter. Download one at a time.")

    data: dict[datetime, list[float]] = defaultdict(lambda: [0.0, 0.0])
    channels, seen, unreliable = {key[:2] for key in days}, defaultdict(set), set()
    for (into, name, _, day), (values, usable) in days.items():
        seen[day].add((into, name))
        if not usable:
            unreliable.add(day)
        start = datetime.combine(day, time(), AEST)
        for i, kwh in enumerate(values):
            data[start + timedelta(minutes=i * minutes)][into] += kwh
    return minutes, dict(data), unreliable | {day for day, found in seen.items() if found != channels}


def _is_dark(t: datetime) -> bool:
    return t.hour >= DARK_FROM or t.hour < DARK_TO


class _Meter:
    def __init__(self, lines: Iterable[str], main_only: bool) -> None:
        minutes, self.data, self.not_actual = read_nem12(lines, main_only)
        self.minutes, self.step, self.hours = minutes, timedelta(minutes=minutes), minutes / 60

    def exported(self, t: datetime) -> float:
        return self.data[t][1] if t in self.data else 0.0

    def net_kw(self, t: datetime) -> float:
        return (self.data[t][0] - self.data[t][1]) / self.hours

    def night(self, start: datetime, end: datetime) -> Night:
        if end <= start:
            raise ValueError("The test must end after it starts.")
        first = start - timedelta(minutes=(start.hour * 60 + start.minute) % self.minutes)
        during = [first + self.step * i for i in range(-(-(end - first) // self.step))]
        stop, quiet = during[-1] + self.step, IDLE // self.step
        before = [first - self.step * i for i in range(quiet, 0, -1)]
        after = [stop + self.step * i for i in range(quiet)]
        every = (*before, *during, *after)
        exported = sum(map(self.exported, during))
        if any(t not in self.data for t in every):
            return Night(first, stop, exported, 0.0, exported, 0.0, (NOTE_READS,))

        kw_before, kw_after = [self.net_kw(t) for t in before], [self.net_kw(t) for t in after]
        load, length = fmean(kw_before + kw_after), len(during) * self.hours
        margin = length * max(abs(fmean(kw_before) - fmean(kw_after)) / 2, stdev(kw_before + kw_after))
        estimate = load * length - sum(map(self.net_kw, during)) * self.hours
        notes = []
        if not all(map(_is_dark, every)):
            notes.append(NOTE_LIGHT)
        if not self.not_actual.isdisjoint(t.date() for t in every):
            notes.append(NOTE_READS)
        return Night(first, stop, exported, load, estimate, margin, tuple(notes))

    def find_exports(self) -> list[tuple[datetime, datetime]]:
        """Start and end of every night-time discharge to the grid."""
        runs: list[list[datetime]] = []
        for t in sorted(self.data):
            if _is_dark(t) and self.exported(t) / self.hours >= MIN_EXPORT_KW:
                if runs and runs[-1][-1] + self.step == t:
                    runs[-1].append(t)
                else:
                    runs.append([t])
        windows = []
        for run in runs:
            if sum(map(self.exported, run)) >= MIN_TEST_KWH:
                first, last = run[0] - self.step, run[-1] + self.step  # part-intervals at each end
                windows.append((first if self.exported(first) > 0 else run[0], last + self.step if self.exported(last) > 0 else last))
        return windows


def assess(
    lines: Iterable[str],
    quoted_kwh: float,
    reserve_pct: float = 0,
    started_full: bool = False,
    windows: list[tuple[datetime, datetime]] | None = None,
) -> Result:
    """Compare the middle of the nights that agree with the quoted usable kWh, less any reserve kept.

    With no windows this is the home test, and the nights are found by their export.
    """
    if not (quoted_kwh > 0 and 0 <= reserve_pct < 100):
        raise ValueError("Enter a quote above 0 and a reserve from 0 to under 100.")
    meter = _Meter(lines, main_only=not windows)
    nights = [meter.night(*w) for w in windows or meter.find_exports()]
    nights = [n for n in nights if n.estimated_kwh >= MIN_TEST_KWH]
    if not nights:
        raise ValueError(
            "The meter shows no battery discharge between those times. Check the times are in AEST."
            if windows
            else "No night-time battery discharge found. Start the test at midnight AEST, then download again."
        )
    expected = quoted_kwh * (1 - reserve_pct / 100)

    def clean(n: Night) -> bool:
        return not n.notes and n.margin_kwh / expected <= MAX_MARGIN

    good = [n for n in nights if clean(n)]
    middle = median(n.estimated_kwh for n in good) if good else 0.0
    agree = [n for n in good if abs(n.estimated_kwh - middle) <= AGREE * middle]
    if len(agree) >= 2 and len(agree) * 2 > len(good):
        night = replace(agree[0], estimated_kwh=fmean(n.estimated_kwh for n in agree), margin_kwh=fmean(n.margin_kwh for n in agree))
        notes, repeats = [], len(agree) - 1
    else:
        night = max(good or nights, key=lambda n: n.estimated_kwh)
        notes, repeats = [*night.notes, NOTE_NIGHTS], 0
        if night.margin_kwh / expected > MAX_MARGIN:
            notes.insert(0, NOTE_LOAD)

    ratio, high = night.estimated_kwh / expected, (night.estimated_kwh + night.margin_kwh) / expected
    if ratio > MAX_RATIO:
        notes.append(NOTE_OVER)
    if not notes and ratio >= MEETS:
        return Result(night, expected, ratio, "meets", (), repeats)
    if not started_full:
        notes.append(NOTE_FULL)
    if not notes and ratio < SHORT <= high:
        notes.append(NOTE_MAYBE)
    verdict = "unclear" if notes else "short" if ratio < SHORT else "close"
    return Result(night, expected, ratio, verdict, tuple(notes), repeats)


def trace(lines: Iterable[str], night: Night, home: bool) -> list[tuple[int, float]]:
    """Net grid kW around the test as [minutes from start, kW]. It carries no date, so it says less about the site."""
    m = _Meter(lines, main_only=home)
    span = [t for t in sorted(m.data) if night.start - IDLE <= t < night.end + IDLE]
    return [(int((t - night.start).total_seconds() // 60), round(m.net_kw(t), 3)) for t in span]


@dataclass(frozen=True)
class Study:
    """Tally for the first home tests. The rule is in docs/BUSINESS_REVIEW.md."""

    homes: int
    usable: int
    short: int

    HOMES, USABLE = 30, 22

    @property
    def decision(self) -> str:
        if self.homes < self.HOMES:
            return f"keep testing: {self.HOMES - self.homes} homes to go"
        return "the home test works" if self.usable >= self.USABLE else "drop the home test"


def tally(results: Iterable[Result | None]) -> Study:
    """Count results across homes. None is a home whose file could not be read."""
    rows = list(results)
    return Study(len(rows), sum(bool(r and r.complete) for r in rows), sum(bool(r and r.verdict == "short") for r in rows))
