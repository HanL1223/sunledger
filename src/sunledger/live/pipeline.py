"""Live mode: connect an owner's account, pull one real site into the same raw tables, run dbt, export.
Everything lands under data/live (git-ignored), so real data never reaches the tracked demo/."""

from __future__ import annotations

import json
import tomllib
import webbrowser
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from sunledger import certificates
from sunledger.adapters import ApiRequest, Connection, SourceAdapter
from sunledger.catalog import SOURCE_ACCESS
from sunledger.config import Settings
from sunledger.live.oauth import PROVIDERS, OAuthSession, new_state
from sunledger.live.sources import DEFAULT_PACE_S, live_adapter
from sunledger.live.weather import fetch_poa
from sunledger.warehouse.db import connect as db_connect
from sunledger.warehouse.dbt import run_models
from sunledger.warehouse.ingest import DDL, _load_json_table

LIVE_DDL = DDL.replace("create or replace table", "create table if not exists")  # keep archived captures
DISCOVERY = {"enphase": "/api/v4/systems", "tesla": "/api/1/products", "sma": "/monitoring/v1/plants"}


def connect(cfg: Settings, source: str) -> None:
    """Owner consent: open the provider's sign-in, then swap the returned code for tokens."""
    if source not in PROVIDERS:
        raise SystemExit(f"'{source}' has no owner OAuth flow: see docs/REAL_DATA.md")
    session, state = OAuthSession(PROVIDERS[source], cfg.tokens_dir), new_state()
    url = session.authorize_url(state)
    print(f"Sign in as the system owner and approve read-only access:\n\n  {url}\n")
    webbrowser.open(url)
    session.exchange(input("Paste the full address your browser was sent to (or just the code): "), state)
    print(f"Connected. Tokens saved to {session.store}")
    if path := DISCOVERY.get(source):
        body = live_adapter(source, cfg.tokens_dir).transport.get(ApiRequest("discover", path))
        print("Systems on this account (use the ID with --site):\n" + json.dumps(body, indent=2)[:2000])


def pull_live(cfg: Settings, source: str, external_id: str, days: int, profile_path: Path,
              cdr_service_point: str | None = None, export: bool = True) -> None:
    profile = _load_profile(profile_path)
    site = profile["site"]
    start, end = cfg.as_of - timedelta(days=days - 1), cfg.as_of
    conns = [Connection(f"C-{site['site_id']}-OEM", site["site_id"], source, external_id, site["timezone"])]
    if cdr_service_point:
        conns.append(Connection(f"C-{site['site_id']}-CDR", site["site_id"], "cdr", cdr_service_point,
                                site["timezone"]))
    adapters = [(conn, live_adapter(conn.source, cfg.tokens_dir)) for conn in conns]  # credentials checked first

    print(f"[1/5] Writing the owner-confirmed registry for {site['site_id']} ({start} to {end})...")
    _write_registry(cfg, profile, conns, start)
    print("[2/5] Fetching real irradiance from Open-Meteo (free, first: fail before spending API credits)...")
    weather = fetch_poa(site["latitude"], site["longitude"], site["timezone"], start, end,
                        site.get("array_tilt_deg", 20), site.get("array_azimuth_deg", 180), str(site["postcode"]))
    _land_weather(weather)
    print(f"       {len(weather)} days of plane-of-array irradiance")
    for conn, adapter in adapters:
        calls = sum(1 for _ in adapter.plan(conn, start, end))
        minutes = calls * DEFAULT_PACE_S.get(conn.source, 1.0) / 60
        print(f"[3/5] Pulling {conn.source}: {calls} API calls, paced to its limits (about {minutes:.0f} min)...")
        print(f"       {_land(adapter, conn, start, end)} raw payloads landed")
    print("[4/5] Running dbt models on real data...")
    run_models(cfg)
    with db_connect() as con:
        print(f"       {certificates.issue_consented(con)} certificates issued")
    if export:
        from sunledger.export import export_demo

        path = export_demo(cfg, read_only=False)  # dbt keeps a read-write connection open in this process
        print(f"[5/5] Demo written to {path} (git-ignored: it contains the owner's real data)")


def _load_profile(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise SystemExit(f"{path} not found: copy site.example.toml to site.toml and describe the real system")
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _write_registry(cfg: Settings, profile: dict[str, Any], conns: list[Connection], connected_on: date) -> None:
    """Same files and tables as the synthetic build: what the owner and installer confirm at onboarding."""
    s, b, i, c = profile["site"], profile["battery"], profile["installer"], profile.get("consent", {})
    recipient = c.get("certificate_recipient") or None
    registry = {
        "sites": [{
            "site_id": s["site_id"], "owner_display_name": s["owner_display_name"], "suburb": s["suburb"],
            "postcode": str(s["postcode"]), "state": s["state"], "latitude": s["latitude"], "timezone": s["timezone"],
            "installer_id": i["installer_id"], "brand": b["brand"], "battery_model": b["model"],
            "battery_units": b["units"], "battery_usable_kwh": b["usable_kwh"], "warranty_years": b["warranty_years"],
            "warranty_eol_soh": b["warranty_eol_soh"], "rte_spec": b["rte_spec"], "pv_kwp": s["pv_kwp"],
            "inverter_kw": s["inverter_kw"], "install_date": str(s["install_date"]),
            "connected_on": connected_on.isoformat(), "source": conns[0].source, "certificate_recipient": recipient,
        }],
        "installers": [{"installer_id": i["installer_id"], "name": i["name"], "state": i["state"]}],
        "connections": [conn.__dict__ | {"access": SOURCE_ACCESS[conn.source].value} for conn in conns],
    }
    folder = cfg.fixtures_dir / "registry"
    folder.mkdir(parents=True, exist_ok=True)
    events = [(s["site_id"], purpose, "grant", recipient if purpose == "certificate" else None,
               f"{connected_on}T09:00:00+10:00", "owner_cli") for purpose in c.get("purposes", ["monitoring"])]
    with db_connect() as con:
        con.execute(LIVE_DDL)
        for name, records in registry.items():
            (folder / f"{name}.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
            _load_json_table(con, f"raw.{name}", folder / f"{name}.json")
        ids = [conn.connection_id for conn in conns]  # raw mirrors the registry: no stale sources double-count
        con.execute(f"delete from raw.api_payloads where connection_id not in ({', '.join('?' * len(ids))})", ids)
        con.execute("delete from app.consent_events where site_id = ?", [s["site_id"]])
        con.executemany("insert into app.consent_events values (?, ?, ?, ?, ?, ?)", events)


def _land(adapter: SourceAdapter, conn: Connection, start: date, end: date) -> int:
    """Fetch first, then swap this connection's payloads in one transaction (archives are kept)."""
    rows = [(p.source, p.connection_id, p.site_id, p.endpoint, json.dumps(p.params), p.fetched_at, json.dumps(p.body))
            for p in adapter.extract(conn, start, end)]
    keep = sorted(getattr(adapter, "append_only", ()))
    with db_connect() as con:
        con.execute("begin")
        con.execute("delete from raw.api_payloads where connection_id = ?"
                    + "".join(" and endpoint <> ?" for _ in keep), [conn.connection_id, *keep])
        for endpoint, params in {(r[3], r[4]) for r in rows if r[3] in keep}:  # re-fetched capture: replace
            con.execute("delete from raw.api_payloads where connection_id = ? and endpoint = ? "
                        "and cast(params as varchar) = ?", [conn.connection_id, endpoint, params])
        if rows:
            con.executemany("insert into raw.api_payloads values (?, ?, ?, ?, ?, ?, ?)", rows)
        con.execute("commit")
    return len(rows)


def _land_weather(weather: list[dict[str, Any]]) -> None:
    with db_connect() as con:
        con.execute('create or replace table raw.weather_daily (postcode varchar, "date" date, irradiance_kwh_m2 double)')
        if weather:
            con.executemany("insert into raw.weather_daily values (?, ?, ?)",
                            [(w["postcode"], w["date"], w["irradiance_kwh_m2"]) for w in weather])
