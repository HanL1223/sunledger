"""`sunledger` command line: build, export-demo, serve, evidence-pack, certificate, meter-test, meter-study, connect, pull-live."""

from __future__ import annotations

import argparse
import csv
import json
import os
import time
from pathlib import Path

from sunledger import meter_test


def _build(args: argparse.Namespace) -> None:
    if args.sites:
        os.environ["SUNLEDGER_SITES"] = str(args.sites)
    if args.seed:
        os.environ["SUNLEDGER_SEED"] = str(args.seed)
    from sunledger import certificates
    from sunledger.config import settings
    from sunledger.synth.generate import generate
    from sunledger.warehouse.db import connect
    from sunledger.warehouse.dbt import run_models
    from sunledger.warehouse.ingest import ingest

    cfg = settings()
    t0 = time.perf_counter()
    print(f"[1/4] Generating synthetic fleet and API fixtures (seed {cfg.seed}, {cfg.sites} sites)...")
    print("      ", generate(cfg))
    print("[2/4] Extracting via source adapters into DuckDB raw layer...")
    cfg.db_path.unlink(missing_ok=True)
    with connect() as con:
        print("      ", ingest(cfg, con))
    print("[3/4] Running dbt models (staging -> intermediate -> marts)...")
    run_models(cfg)
    print("[4/4] Issuing owner-consented certificates...")
    with connect() as con:
        print(f"       {certificates.issue_consented(con)} certificates issued")
    print(f"Done in {time.perf_counter() - t0:.0f}s -> {cfg.db_path}")


def _models(_: argparse.Namespace) -> None:
    from sunledger.config import settings
    from sunledger.warehouse.dbt import run_models

    run_models(settings())


def _export(_: argparse.Namespace) -> None:
    from sunledger.config import settings
    from sunledger.export import export_demo

    path = export_demo(settings())
    print(f"Demo written to {path} ({path.stat().st_size / 1024:.0f} KB)")


def _serve(args: argparse.Namespace) -> None:
    import uvicorn

    uvicorn.run("sunledger.api:app", host=args.host, port=args.port)


def _pack(args: argparse.Namespace) -> None:
    from sunledger.config import settings
    from sunledger.evidence import build_pack, narrator, to_html_document
    from sunledger.warehouse.db import connect

    with connect(read_only=True) as con:
        pack = build_pack(con, args.site_id, args.kind, narrator(settings()))
    out = Path(args.out or f"{pack.pack_id}.html")
    out.write_text(to_html_document(pack), encoding="utf-8")
    print(f"{pack.title} ({pack.narrator}) -> {out}")


def _certificate(args: argparse.Namespace) -> None:
    from sunledger import certificates
    from sunledger.warehouse.db import connect

    with connect(read_only=args.action == "verify") as con:
        if args.action == "issue":
            result = certificates.issue(con, args.target, args.to)
        else:
            result = certificates.verify(con, args.target)
    print(json.dumps(result, indent=2, default=str))


def _assess_file(path: Path, quoted: float, reserve: float, started_full: bool) -> meter_test.Result:
    with path.open(encoding="utf-8-sig", newline="") as lines:
        return meter_test.assess(lines, quoted, reserve, started_full)


def _meter_test(args: argparse.Namespace) -> None:
    try:
        r = _assess_file(Path(args.file), args.quoted, args.reserve, args.started_full)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Test window   {r.start:%d %b %Y %H:%M} to {r.end:%H:%M} AEST")
    print(f"At the meter  at least {r.exported_kwh:.1f} kWh came from the battery")
    print(f"Estimate      {r.estimated_kwh:.1f} of {r.expected_kwh:.1f} kWh expected ({r.ratio:.0%})")
    print(f"Repeats       {r.repeats} other night(s) agree within 5%")
    print("\n              ".join([f"Verdict       {r.verdict}", *r.notes]))


def _meter_study(args: argparse.Namespace) -> None:
    listing, results = Path(args.homes), []
    try:
        with listing.open(encoding="utf-8-sig", newline="") as f:
            homes = list(csv.DictReader(f))
        for h in homes:
            full = h["started_full"].strip().lower() in {"yes", "y", "true", "1"}
            quoted, reserve = float(h["quoted_kwh"]), float(h["reserve_pct"] or 0)
            try:
                r = _assess_file(listing.parent / h["file"], quoted, reserve, full)
                print(f"{h['home']:<12} {r.exported_kwh:5.1f} measured {r.ratio:5.0%} of quote  {r.verdict}, {r.repeats} repeat(s)")
            except (OSError, ValueError) as exc:
                r = None
                print(f"{h['home']:<12} no result: {exc}")
            results.append(r)
    except (OSError, KeyError, ValueError) as exc:
        raise SystemExit(f"Could not read {listing}: {exc!r}. See docs/FIELD_TEST.md for the columns.") from exc
    t = meter_test.tally(results)
    print(f"\n{t.homes} homes, {t.usable} usable, {t.short} short ({t.confirmed} on two or more nights)")
    print(f"Decision: {t.decision}")


def _live_env() -> None:
    os.environ["SUNLEDGER_LIVE"] = "1"  # data/live, real platform names, as-of yesterday (see config)


def _connect(args: argparse.Namespace) -> None:
    _live_env()
    from sunledger.config import settings
    from sunledger.live.pipeline import connect

    connect(settings(), args.source)


def _pull_live(args: argparse.Namespace) -> None:
    _live_env()
    from sunledger.config import settings
    from sunledger.live.pipeline import pull_live

    pull_live(settings(), args.source, args.site, args.days, Path(args.profile), args.cdr, not args.no_export)


def main() -> None:
    parser = argparse.ArgumentParser(prog="sunledger", description=__doc__)
    sub = parser.add_subparsers(required=True)

    p = sub.add_parser("build", help="generate fixtures, ingest, run dbt, issue certificates")
    p.add_argument("--sites", type=int)
    p.add_argument("--seed", type=int)
    p.set_defaults(func=_build)

    sub.add_parser("models", help="re-run dbt models only").set_defaults(func=_models)
    sub.add_parser("export-demo", help="write demo/index.html from the marts").set_defaults(func=_export)

    p = sub.add_parser("serve", help="run the API")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.set_defaults(func=_serve)

    p = sub.add_parser("evidence-pack", help="render an evidence pack to HTML")
    p.add_argument("site_id")
    p.add_argument("--kind", choices=["warranty_claim", "certificate_summary"], default="warranty_claim")
    p.add_argument("--out")
    p.set_defaults(func=_pack)

    p = sub.add_parser("certificate", help="issue or verify a battery health certificate")
    p.add_argument("action", choices=["issue", "verify"])
    p.add_argument("target", help="site ID (issue) or certificate ID (verify)")
    p.add_argument("--to", help="recipient named in the owner's consent (issue)")
    p.set_defaults(func=_certificate)

    p = sub.add_parser("meter-test", help="capacity test from an owner's smart meter file (NEM12), no API needed")
    p.add_argument("file")
    p.add_argument("--quoted", type=float, required=True, help="usable kWh on the quote")
    p.add_argument("--reserve", type=float, default=0, help="percent the battery keeps in reserve")
    p.add_argument("--started-full", action="store_true", help="the battery app showed 100%% at the start")
    p.set_defaults(func=_meter_test)

    p = sub.add_parser("meter-study", help="tally the field test: many homes, one go or stop answer")
    p.add_argument("homes", help="CSV: home,file,quoted_kwh,reserve_pct,started_full")
    p.set_defaults(func=_meter_study)

    p = sub.add_parser("connect", help="owner OAuth consent for a live API (see docs/REAL_DATA.md)")
    p.add_argument("source", choices=["solaredge", "enphase", "tesla", "sma"])
    p.set_defaults(func=_connect)

    p = sub.add_parser("pull-live", help="pull one real site from a live API, run dbt, export data/live/demo.html")
    p.add_argument("--source", required=True, choices=["solaredge", "enphase", "tesla", "sma"])
    p.add_argument("--site", required=True, help="the platform's site / system / energy site / plant ID")
    p.add_argument("--days", type=int, default=90, help="history to backfill, ending yesterday")
    p.add_argument("--profile", default="site.toml", help="owner-confirmed system details (see site.example.toml)")
    p.add_argument("--cdr", metavar="SERVICE_POINT_ID", help="also pull smart-meter usage via your CDR provider")
    p.add_argument("--no-export", action="store_true", help="skip writing data/live/demo.html")
    p.set_defaults(func=_pull_live)

    args = parser.parse_args()
    args.func(args)
