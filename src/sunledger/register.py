"""The test register: SunLedger's own dataset, built only from tests whose owner agreed.

Holds measured results, the shape of each test and what happened afterwards. It never holds a name, address, meter
number, test date or the meter file. Owners and sites are stored as scrambled codes, so repeat tests can be linked.
Withdrawing deletes every test of that site and keeps only its code, so it is not added again by mistake.
"""

from __future__ import annotations

import hmac
import json
import secrets
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from statistics import median

CONSENT_VERSION = "2026-12-25b"
MIN_OWNERS = 10  # smallest number of different owners in a group that may leave the register
OUTCOMES = ("none", "fixed", "replaced", "refunded", "refused", "open")
BANDS = ((10, "under 10 kWh"), (20, "10-20 kWh"), (50, "20-50 kWh"), (100, "50-100 kWh"))

DDL = """
create table if not exists records (
    receipt text primary key, test_code text unique not null, site_code text not null, owner_code text not null,
    consent_version text not null, in_dataset integer not null, site_type text not null, state text not null,
    brand text not null, model text not null, install_year integer not null, found_via text not null,
    quoted_kwh real not null, reserve_pct real not null, estimated_kwh real not null, margin_kwh real not null,
    ratio real not null, verdict text not null, complete integer not null, repeats integer not null,
    trace text not null, outcome text not null default 'open'
);
create table if not exists withdrawn (site_code text primary key);
"""


@dataclass(frozen=True)
class Entry:
    in_dataset: bool
    site_type: str
    state: str
    brand: str
    model: str
    install_year: int
    found_via: str
    quoted_kwh: float
    reserve_pct: float
    estimated_kwh: float
    margin_kwh: float
    ratio: float
    verdict: str
    complete: bool
    repeats: int
    trace: list[tuple[int, float]]


def connect(path: Path) -> sqlite3.Connection:
    """Open the register. Its key file sits beside it, so protect the whole folder."""
    path.parent.mkdir(parents=True, exist_ok=True)
    key_file, is_new = path.with_suffix(".key"), not path.exists()
    if is_new and not key_file.exists():
        key_file.touch(mode=0o600)
        key_file.write_text(secrets.token_hex(32))
    if not key_file.exists():
        raise ValueError(f"The register's key file is missing: {key_file}")
    key = key_file.read_text().strip().encode()
    if not key:
        raise ValueError(f"The key file is empty: {key_file}")
    con = sqlite3.connect(path)
    path.chmod(0o600)
    con.execute("pragma secure_delete = on")  # deleted records are wiped from the file, not only unlinked
    mark = int(_code(key, "register")[:7], 16)
    if con.execute("pragma user_version").fetchone()[0] not in (0, mark):
        raise ValueError("Wrong key for this register")
    con.execute(f"pragma user_version = {mark}")
    con.executescript(DDL)
    con.create_function("code", -1, lambda *parts: _code(key, *parts), deterministic=True)
    return con


def _code(key: bytes, *parts: str) -> str:
    """A scrambled code. Without the key, nobody can work out the label behind it."""
    return hmac.new(key, "|".join(" ".join(p.split()).lower() for p in parts).encode(), "sha256").hexdigest()[:16]


def add(con: sqlite3.Connection, e: Entry, owner: str, site: str, tested_at: str) -> str:
    """Store one consented test and return the receipt the owner uses to withdraw."""
    if not owner.strip() or not site.strip():
        raise ValueError("owner and home are needed")
    owner_code, site_code, test_code = con.execute(
        "select code('owner', :o), code('site', :o, :s), code('test', :o, :s, :t)", {"o": owner, "s": site, "t": tested_at}
    ).fetchone()
    if con.execute("select 1 from withdrawn where site_code = ?", [site_code]).fetchone():
        raise ValueError("the owner withdrew this site, so it cannot be added again")
    if con.execute("select 1 from records where test_code = ?", [test_code]).fetchone():
        raise ValueError("already in the register")
    receipt = f"SLT-{secrets.token_hex(4).upper()}"
    codes = {"receipt": receipt, "test_code": test_code, "site_code": site_code, "owner_code": owner_code}
    row = {**vars(e), "trace": json.dumps(e.trace), "consent_version": CONSENT_VERSION, **codes}
    with con:
        con.execute(f"insert into records ({', '.join(row)}) values ({', '.join('?' * len(row))})", list(row.values()))
    return receipt


def withdraw(con: sqlite3.Connection, receipt: str) -> int:
    """Delete every test of the receipt's site. Returns how many were deleted."""
    found = con.execute("select site_code from records where receipt = ?", [receipt]).fetchone()
    if not found:
        return 0
    with con:
        con.execute("insert into withdrawn values (?)", found)
        return con.execute("delete from records where site_code = ?", found).rowcount


def set_outcome(con: sqlite3.Connection, receipt: str, outcome: str) -> bool:
    """Record what happened after the test. No one can collect this without the owner."""
    if outcome not in OUTCOMES:
        raise ValueError(f"Outcome must be one of: {', '.join(OUTCOMES)}")
    with con:
        return con.execute("update records set outcome = ? where receipt = ?", [outcome, receipt]).rowcount == 1


def _band(kwh: float) -> str:
    return next((name for limit, name in BANDS if kwh < limit), "100 kWh and over")


def dataset(con: sqlite3.Connection) -> tuple[list[dict], int]:
    """Totals that are safe to share, and how many sites are held back. Counts each site once, by its latest test."""
    groups: dict[tuple[str, str, str], list[tuple[str, float, str, str]]] = {}
    query = """
        select site_type, brand, quoted_kwh, owner_code, ratio, verdict, found_via from records r
        where in_dataset and complete and rowid = (
            select max(rowid) from records where site_code = r.site_code and in_dataset and complete
        )"""
    for site_type, brand, kwh, *rest in con.execute(query):
        groups.setdefault((site_type, brand.strip().title(), _band(kwh)), []).append(tuple(rest))
    safe = {k: v for k, v in sorted(groups.items()) if len({owner for owner, *_ in v}) >= MIN_OWNERS}
    rows = [
        {
            "site_type": key[0],
            "brand": key[1],
            "size": key[2],
            "sites": len(sites),
            "short_pct": round(100 * sum(verdict == "short" for _, _, verdict, _ in sites) / len(sites)),
            "median_pct_of_quote": round(100 * median(ratio for _, ratio, _, _ in sites)),
            "had_complaint_pct": round(100 * sum(via == "complaint" for *_, via in sites) / len(sites)),
        }
        for key, sites in safe.items()
    ]
    return rows, sum(len(v) for k, v in groups.items() if k not in safe)
