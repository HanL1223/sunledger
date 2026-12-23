"""The test register: SunLedger's own dataset, built only from tests whose owner agreed.

Holds measured results, the shape of the test and what happened afterwards. It never holds a name, address, meter
number, test date or the meter file. Withdrawing deletes the record and keeps only a hash, so it cannot be added again.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from statistics import median

CONSENT_VERSION = "2026-12-24"
MIN_GROUP = 10  # smallest group that may leave the register
OUTCOMES = ("none", "fixed", "replaced", "refunded", "refused", "open")
BANDS = ((10, "under 10 kWh"), (20, "10-20 kWh"), (50, "20-50 kWh"), (100, "50-100 kWh"))

DDL = """
create table if not exists records (
    receipt text primary key, file_hash text unique not null, consent_version text not null, in_dataset integer not null,
    site_type text not null, state text not null, brand text not null, model text not null, install_year integer not null,
    found_via text not null, quoted_kwh real not null, reserve_pct real not null, method text not null,
    estimated_kwh real not null, ratio real not null, verdict text not null, complete integer not null,
    repeats integer not null, trace text not null, outcome text not null default 'open'
);
create table if not exists withdrawn (file_hash text primary key);
"""


@dataclass(frozen=True)
class Entry:
    file_hash: str
    in_dataset: bool
    site_type: str
    state: str
    brand: str
    model: str
    install_year: int
    found_via: str
    quoted_kwh: float
    reserve_pct: float
    method: str
    estimated_kwh: float
    ratio: float
    verdict: str
    complete: bool
    repeats: int
    trace: list[tuple[int, float]]


def file_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript(DDL)
    return con


def add(con: sqlite3.Connection, e: Entry) -> str:
    """Store one consented test and return the receipt the owner uses to withdraw."""
    if con.execute("select 1 from withdrawn where file_hash = ?", [e.file_hash]).fetchone():
        raise ValueError("the owner withdrew this test, so it cannot be added again")
    if con.execute("select 1 from records where file_hash = ?", [e.file_hash]).fetchone():
        raise ValueError("already in the register")
    receipt = f"SLT-{secrets.token_hex(4).upper()}"
    row = {**vars(e), "trace": json.dumps(e.trace), "receipt": receipt, "consent_version": CONSENT_VERSION}
    with con:
        con.execute(f"insert into records ({', '.join(row)}) values ({', '.join('?' * len(row))})", list(row.values()))
    return receipt


def withdraw(con: sqlite3.Connection, receipt: str) -> bool:
    with con:
        con.execute("insert into withdrawn select file_hash from records where receipt = ?", [receipt])
        return con.execute("delete from records where receipt = ?", [receipt]).rowcount == 1


def set_outcome(con: sqlite3.Connection, receipt: str, outcome: str) -> bool:
    """Record what happened after the test. No one can collect this without the owner."""
    if outcome not in OUTCOMES:
        raise ValueError(f"Outcome must be one of: {', '.join(OUTCOMES)}")
    with con:
        return con.execute("update records set outcome = ? where receipt = ?", [outcome, receipt]).rowcount == 1


def _band(kwh: float) -> str:
    return next((name for limit, name in BANDS if kwh < limit), "100 kWh and over")


def dataset(con: sqlite3.Connection) -> tuple[list[dict], int]:
    """Shareable totals by site type, brand and size, and how many tests are held back in groups that are too small."""
    groups: dict[tuple[str, str, str], list[tuple[float, str]]] = {}
    query = "select site_type, brand, quoted_kwh, ratio, verdict from records where in_dataset and complete"
    for site_type, brand, kwh, ratio, verdict in con.execute(query):
        groups.setdefault((site_type, brand.strip().title(), _band(kwh)), []).append((ratio, verdict))
    rows = [
        {
            "site_type": key[0],
            "brand": key[1],
            "size": key[2],
            "tests": len(tests),
            "short_pct": round(100 * sum(v == "short" for _, v in tests) / len(tests)),
            "median_pct_of_quote": round(100 * median(r for r, _ in tests)),
        }
        for key, tests in sorted(groups.items())
        if len(tests) >= MIN_GROUP
    ]
    return rows, sum(len(t) for t in groups.values() if len(t) < MIN_GROUP)
