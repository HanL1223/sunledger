"""`sunledger` command line: build, export-demo, serve, evidence-pack, certificate, meter-test, meter-study, register, connect, pull-live."""

from __future__ import annotations

import argparse
import csv
import json
import os
import time
from datetime import datetime
from pathlib import Path

from sunledger import meter_test, register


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


def _yes(value: str) -> bool:
    return value.strip().lower() in {"yes", "y", "true", "1"}


def _aest(value: str) -> datetime:
    return datetime.fromisoformat(value.strip()).replace(tzinfo=meter_test.AEST)


NIGHTS = ("", "2", "3")  # column endings for the nights of a business test


def _assess_row(folder: Path, row: dict[str, str]) -> meter_test.Result:
    """One test from a CSV row. Start and end times mean the business test."""
    lines = (folder / row["file"]).read_text(encoding="utf-8-sig").splitlines()
    pairs = [(row.get(f"start{n}"), row.get(f"end{n}")) for n in NIGHTS]
    windows = [(_aest(a), _aest(b)) for a, b in pairs if a and b]
    return meter_test.assess(lines, float(row["quoted_kwh"]), float(row["reserve_pct"] or 0), _yes(row["started_full"]), windows)


def _meter_test(args: argparse.Namespace) -> None:
    starts, ends = args.start or [], args.end or []
    if len(starts) != len(ends) or len(starts) > len(NIGHTS):
        raise SystemExit("Give one --start and one --end for each night, up to three nights. Give neither for a home test.")
    times = {f"start{n}": t for n, t in zip(NIGHTS, starts, strict=False)} | {f"end{n}": t for n, t in zip(NIGHTS, ends, strict=False)}
    row = {"file": args.file, "quoted_kwh": args.quoted, "reserve_pct": args.reserve, "started_full": "yes" if args.started_full else ""}
    try:
        r = _assess_row(Path(), row | times)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    n = r.night
    print(f"Test window   {n.start:%d %b %Y %H:%M} to {n.end:%H:%M} AEST")
    print(f"To the grid   {n.exported_kwh:.1f} kWh")
    print(f"Usual load    {n.load_kw:.2f} kW with the battery idle")
    print(f"Battery gave  {n.estimated_kwh:.1f} kWh, give or take {n.margin_kwh:.1f}, of {r.expected_kwh:.1f} expected ({r.ratio:.0%})")
    print(f"Repeats       {r.repeats} other night(s) agree within 5%")
    print("\n              ".join([f"Verdict       {r.verdict}", *r.notes]))


def _read_tests(path: str) -> tuple[Path, list[dict[str, str]]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return Path(path).parent, list(csv.DictReader(f))


def _meter_study(args: argparse.Namespace) -> None:
    results = []
    try:
        folder, homes = _read_tests(args.homes)
        for h in homes:
            if h.get("start"):
                continue  # a business site
            try:
                r = _assess_row(folder, h)
                print(f"{h['home']:<12} {r.night.estimated_kwh:6.1f} kWh  {r.ratio:5.0%} of quote  {r.verdict}, {r.repeats} repeat(s)")
            except (OSError, ValueError) as exc:
                r = None
                print(f"{h['home']:<12} no result: {exc}")
            results.append(r)
    except (OSError, KeyError) as exc:
        raise SystemExit(f"Could not read {args.homes}: {exc!r}. See docs/FIELD_TEST.md for the columns.") from exc
    t = meter_test.tally(results)
    print(f"\n{t.homes} homes, {t.usable} usable, {t.short} short")
    print(f"Decision: {t.decision}")


def _register_add(args: argparse.Namespace) -> None:
    con = register.connect(Path(args.register))
    try:
        folder, tests = _read_tests(args.tests)
        for t in tests:
            if not _yes(t["consent_keep"]):
                print(f"{t['home']:<12} skipped: no consent to keep the result")
                continue
            try:
                r, home = _assess_row(folder, t), not t["start"]
                lines = (folder / t["file"]).read_text(encoding="utf-8-sig").splitlines()
                entry = register.Entry(
                    in_dataset=_yes(t["consent_dataset"]),
                    site_type="home" if home else "business",
                    state=t["state"],
                    brand=t["brand"],
                    model=t["model"],
                    install_year=int(t["install_year"]),
                    found_via=t["found_via"].strip().lower(),
                    quoted_kwh=float(t["quoted_kwh"]),
                    reserve_pct=float(t["reserve_pct"] or 0),
                    estimated_kwh=round(r.night.estimated_kwh, 2),
                    margin_kwh=round(r.night.margin_kwh, 2),
                    ratio=round(r.ratio, 4),
                    verdict=r.verdict,
                    complete=r.complete,
                    repeats=r.repeats,
                    trace=meter_test.trace(lines, r.night, home),
                )
                receipt = register.add(con, entry, t["owner"], t["home"], r.night.start.isoformat())
                print(f"{t['home']:<12} added. Give the owner this receipt: {receipt}")
            except (OSError, ValueError) as exc:
                print(f"{t['home']:<12} not added: {exc}")
    except (OSError, KeyError) as exc:
        raise SystemExit(f"Could not read {args.tests}: {exc!r}. See docs/DATA_PLAN.md for the columns.") from exc


def _register_withdraw(args: argparse.Namespace) -> None:
    deleted = register.withdraw(register.connect(Path(args.register)), args.receipt)
    print(f"Deleted {deleted} test(s) of that site." if deleted else "No test has that receipt.")


def _register_outcome(args: argparse.Namespace) -> None:
    done = register.set_outcome(register.connect(Path(args.register)), args.receipt, args.outcome)
    print("Saved." if done else "No test has that receipt.")


def _register_dataset(args: argparse.Namespace) -> None:
    rows, held_back = register.dataset(register.connect(Path(args.register)))
    for r in rows:
        print(f"{r['site_type']:<9} {r['brand']:<16} {r['size']:<16} {r['sites']:>4} sites  {r['short_pct']:>3}% short")
        print(f"          median {r['median_pct_of_quote']}% of the quote; {r['had_complaint_pct']}% came to us with a complaint")
    print(f"{len(rows)} group(s) can be shared. {held_back} site(s) held back: fewer than {register.MIN_OWNERS} owners in their group.")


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
    p.add_argument("--start", action="append", help='business test only, AEST: "2026-12-08 00:00". Repeat for each night')
    p.add_argument("--end", action="append", help="business test only, AEST: when the battery stopped")
    p.set_defaults(func=_meter_test)

    p = sub.add_parser("meter-study", help="tally the field test: many homes, one go or stop answer")
    p.add_argument("homes", help="CSV: home,file,quoted_kwh,reserve_pct,started_full")
    p.set_defaults(func=_meter_study)

    p = sub.add_parser("register", help="SunLedger's own dataset: consented test results only")
    p.add_argument("--register", default="field-test/register.db", help="where the register is kept")
    actions = p.add_subparsers(dest="action", required=True)
    a = actions.add_parser("add", help="add consented tests from a CSV and print each owner's receipt")
    a.add_argument("tests")
    a.set_defaults(func=_register_add)
    a = actions.add_parser("withdraw", help="delete every test of one site at the owner's request")
    a.add_argument("receipt")
    a.set_defaults(func=_register_withdraw)
    a = actions.add_parser("outcome", help="record what happened after the test")
    a.add_argument("receipt")
    a.add_argument("outcome", choices=register.OUTCOMES)
    a.set_defaults(func=_register_outcome)
    actions.add_parser("dataset", help="show the totals that are safe to share").set_defaults(func=_register_dataset)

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
