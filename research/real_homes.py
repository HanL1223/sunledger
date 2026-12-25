"""Try the battery test on real homes: real half-hourly power use, with a pretend battery added on top.

Data: Ausgrid "Solar home electricity data", 300 homes in New South Wales, 2010-2013 (Creative Commons Attribution).
Download a year from ausgrid.com.au, unzip it, then run:
    uv run python research/real_homes.py "Solar home 2011-2012.csv"
"""

import csv
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from sunledger import meter_test

QUOTE, POWER_KW, NIGHTS, TRIES = 13.5, 5, 3, 4
FORMATS = ("%d/%m/%Y", "%d-%b-%y")


def day_of(text: str) -> date:
    for fmt in FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unknown date: {text}")


def load(path: str) -> dict:
    """{home: {channel: {day: 48 half-hour kWh}}}, leaving out days that were estimated."""
    homes: dict = defaultdict(lambda: defaultdict(dict))
    with open(path, encoding="latin1", newline="") as f:
        for row in list(csv.reader(f))[2:]:
            if not (len(row) > 53 and row[53].strip()):
                homes[row[0]][row[3]][day_of(row[4])] = [float(v or 0) for v in row[5:53]]
    return homes


def nem12(home: dict, first: date, battery_kwh: float, start_slot: int) -> list[str] | None:
    """The meter file this home would have had if a battery emptied each night."""
    days = [first + timedelta(days=n) for n in range(NIGHTS + 2)]
    if any(d not in home["GC"] or d not in home["GG"] for d in days):
        return None
    net = [use - sun for d in days for use, sun in zip(home["GC"][d], home["GG"][d], strict=True)]
    for night in range(NIGHTS):
        left, slot = battery_kwh, night * 48 + start_slot
        while left > 1e-9:
            step = min(left, POWER_KW / 2)
            net[slot] -= step
            left, slot = left - step, slot + 1
    rows = ["100,NEM12,,,"]
    for channel, sign in (("E1", 1), ("B1", -1)):
        rows.append(f"200,HOME,E1B1,1,{channel},,METER,KWH,30,")
        for n, d in enumerate(days):
            values = ",".join(f"{max(sign * v, 0):.3f}" for v in net[n * 48 : n * 48 + 48])
            rows.append(f"300,{d:%Y%m%d},{values},A,,,,")
    return [*rows, "900"]


def verdict(lines: list[str]) -> str:
    try:
        return meter_test.assess(lines, QUOTE, started_full=True).verdict
    except ValueError:  # the home used so much that no export was seen
        return "unclear"


def main(path: str) -> None:
    homes, rng = load(path), random.Random(1)
    days = sorted({d for h in homes.values() for d in h["GC"]})
    winter = [d for d in days if d.month in (4, 5, 6, 7, 8, 9) and not (d.month == 4 and d.day < 10)]  # no summer time
    print(f"{len(homes)} real homes, {NIGHTS} nights, a pretend {QUOTE} kWh battery\n")
    for start_slot, label in ((44, "10 pm"), (48, "midnight")):
        for true_share in (1.0, 0.9, 0.7):
            seen: Counter = Counter()
            for home in homes.values():
                for _ in range(TRIES):
                    lines = nem12(home, rng.choice(winter), QUOTE * true_share, start_slot)
                    if lines:
                        seen[verdict(lines)] += 1
            total = seen.total()
            shares = ", ".join(f"{v} {seen[v] / total:.1%}" for v in ("meets", "close", "short", "unclear"))
            print(f"start {label:<9} battery really holds {true_share:.0%}: {shares}  ({total} tests)")


if __name__ == "__main__":
    main(sys.argv[1])
