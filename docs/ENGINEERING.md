# SunLedger engineering guide

[Back to the README](../README.md). For an engineer who wants to check the work. Updated 25 December 2026.

## The part that matters: the battery test

`src/sunledger/meter_test.py` is about 250 lines of standard-library Python. The demo page runs the same method in the browser, so the meter file never leaves the owner's computer.

1. **Read the file.** NEM12 is the industry format. A corrected copy of a day replaces the first. The main grid-use channel (E1) must be there. A damaged row, a mix of interval lengths or a second meter stops the test with a plain message. A day with a missing channel, a blank value or a reading not marked actual is not trusted.
2. **Find the nights.** For homes, the code finds runs of export after dark. For businesses, the tester gives the times.
3. **Work out the usual power use** from one idle hour before and one after.
4. **Energy the battery gave** = usual use x hours, minus what the meter recorded during the test.
5. **Margin** = hours x the larger of half the before-and-after difference, or the spread of the idle readings.
6. **Verdict.** The result is the average of the clean nights within 5% of the middle one. There must be at least two, and more than half of the clean nights. This way one odd night cannot decide the answer. 95% or more meets the quote, 85% to under 95% is close, under 85% is short. Anything else is unclear: a margin above 10%, a result above 110%, daylight, a result under 95% without a proven full start, or a result under 85% whose margin reaches 85%.

The 95%, 85%, 10% and 5% limits are provisional. They need real batteries of known size.

## What has been checked

| Check | Result | What it does not prove |
|---|---|---|
| NEM12 reader against the open-source [nemreader](https://github.com/aguinane/nem-reader) (MIT) | 89 single-meter test files compared. Energy totals match on 87. The other 2 repeat a day, and we keep the last copy on purpose | They are industry-format test files, not files from real homes with batteries |
| **Real homes, pretend battery** | [Ausgrid data][ausgrid-homes]: 300 homes, half-hourly, 2010 to 2013. Good battery: clear answer 82%, wrongly short 0.3%. A battery holding 70%: called short 90%, called good 0%. The method was chosen on part of this data, but results are alike in all three years. Repeat it with `research/real_homes.py` | The battery is pretend: it empties at a steady 5 kW with no losses. Winter half of the year only |
| Python against the demo page | Same answer on 1,500 simulated tests and on 80 real-home tests. `tests/test_demo_page.py` repeats 25 real-home tests on every run | Both could share a design mistake |
| Simulated homes | No good battery was called short, and no battery at 85% or less was called good, in 1,500 random cases | Simulations use our own idea of how homes behave |
| Open-Meteo weather API | Called on 25 Dec 2026 with the exact request our code builds. 168 hourly values became 7 daily totals, from 2.2 to 8.7 kWh/m² | The call went through a browser, because the build machine blocks outside sites. Our own HTTP client was not used |
| Enphase, SolarEdge, Tesla, SMA, Consumer Data Right | Code written from public documents and run on sample replies | **No real account has been connected** |

The simulations and file comparisons were one-off runs. The repo keeps a small test set in `tests/`. Run it with `uv run pytest`. It fails if the page and Python disagree, if `demo/index.html` was not rebuilt after a page change, or if the consent wording on the page differs from the form.

**Known hole.** Large equipment switched only during the test, on every night, can fool it both ways. In a simulation, a 30 kWh battery passed as 40. In the real data, one home uses about 1 kW from midnight every night, and its good battery looked short (Home E in the demo). Timers off, a signed log and a repeat of every short result lower the risk. The maths alone cannot catch it.

[ausgrid-homes]: https://data.nsw.gov.au/data/dataset/solar-home-electricty-data

## How consented data is stored

`src/sunledger/register.py` holds the test register in one SQLite file.

- **Nothing goes in without a yes.** Group results need a second yes. The wording version is stored with each record.
- **No name, address, meter number, test date or meter file.** Owners and sites become codes made with HMAC-SHA256.
- **Follow-up contacts are a separate list,** kept by hand outside the register. The receipt number links an owner to their record, so store the list apart. Delete the entry once they have told us what happened or the owner asks.
- **The key is a separate file,** readable by one user. Today it must sit beside the register, so protect the whole folder. Someone holding both could test guesses at a name.
- **Withdrawing** deletes every test of that site, wipes it from the file, and keeps only its code, so it is not added again by mistake.
- **Group results** need 10 different owners and count each site once, by its latest test.
- **Sign-in tokens** for battery APIs are saved in a git-ignored folder, readable by one user.

Before real customers: encrypt the disk, back up the key apart from the data, log every read, and move both to a managed database and secret store.

## Architecture of the full demo

The test and register do not use any of this. It supports the wider demo: daily health tracking, installer lists and certificates.

```mermaid
flowchart LR
  SRC["Consented sources<br/>battery APIs, smart meter, weather"] --> AD["Source adapters<br/>plan and fetch"]
  AD --> RAW[("raw.api_payloads<br/>verbatim JSON")]
  RAW --> STG["dbt staging<br/>one model per API shape"]
  STG --> INT["dbt intermediate<br/>daily record, health, faults"]
  INT --> MART[("dbt marts<br/>health, alerts, fleet, benchmarks")]
  CL[("Consent ledger")] --> MART
  MART --> OUT["Evidence packs<br/>and certificates"]
  MART --> API["FastAPI"]
  OUT --> API
  MART --> EXP["export-demo"]
  OUT --> EXP
  EXP --> DEMO["demo/index.html"]
```

- **ELT, not ETL.** Adapters only extract: they plan requests within each API's window limits (SolarEdge `storageData` is one week per call, for example), fetch them and land the **verbatim JSON** in `raw.api_payloads`. All parsing happens in dbt staging, one model per API shape, so raw payloads stay replayable and auditable when a record is used as evidence.
- **dbt-core + dbt-duckdb, Snowflake-portable.** Staging, intermediate and marts port to Snowflake by switching the profile (DuckDB JSON landing maps to `VARIANT`). dbt runs through `dbtRunner`, so there are no shell scripts. Fault thresholds and the minimum benchmark group size are dbt `vars`; fault wording is a seed.
- **Adapters behind one contract.** Each source implements `plan` and is served by a transport. Fixtures are generated from the adapters' own request plans, so real calls swap `FixtureTransport` for `HttpTransport` (OAuth, pacing, back-off on 429 and 5xx). Live adapters reshape only the real responses that differ (SolarEdge v2, Enphase 15-minute telemetry).
- **Consent ledger.** Grants and revocations per purpose (`monitoring`, `installer_share`, `benchmark`, `cdr_meter`, `certificate`) are append-only events. Consent-gated marts are views over the ledger, so a revocation takes effect on the next query with no rebuild.
- **AI layer with offline fallback.** "LLM narrates, data decides": every number, table and threshold in an evidence pack comes from the marts. The narrator (Claude or the template) writes only the summary paragraph, its prompt forbids new facts, and any API failure falls back to the template.
- **Integrity-checked certificates.** Schema `sunledger.battery-health-certificate/v2`, valid for 90 days. The ID is the first 96 bits of the SHA-256 of the canonical payload (sorted keys, no whitespace, decimals as strings), so any language can reproduce it, and the demo page recomputes it in the browser. Signing (KMS) is planned.
- **No real platform per site.** In synthetic mode each site's platform is drawn independently of its fictional product, and every per-site output shows only a neutral label: "Manufacturer cloud (owner OAuth)" or "Manufacturer cloud (simulated feed)".
- **Demo auth is a stub.** The API trusts `X-Demo-Role` and `X-Demo-Tenant` headers to show tenant isolation; production replaces this with OIDC role and tenant claims.

## Known gaps

| Gap | Why it is open | When to close it |
|---|---|---|
| Sign-in is a stub: the API trusts a header | Demo only. It listens on this computer by default | Before any shared server |
| No real battery tested | Needs one battery of known size | First milestone |
| The 90-day deletion of meter files is a manual step | Few tests, so a calendar reminder is enough | After 30 tests |
| No battery API connected | Needs developer accounts and an owner's consent | After 30 tests, if owners want daily tracking |
| Checks are run by hand | Automatic checks on GitHub need the founder's yes | Before a second engineer joins |
| Certificates are hashed, not signed | Nobody is asking for them yet | Before any insurer or lender relies on one |
| Group totals are exact and live, so asking before and after one owner leaves could expose them | No noise or fixed refresh yet | Before any group result is shared |
| Register is a local file | One person can run 30 tests with it | Before a second person needs access |
| Benchmarks in the demo use groups of 5 | Made-up data. Anything sold uses 10 owners | Before any sale |

## API endpoints

| Endpoint | Purpose | Consent gate |
|---|---|---|
| `GET /v1/sources` | Access model per source | n/a |
| `POST /v1/connect/{source}/authorize` | Real-format OAuth authorise URL with read-only scopes; 409 for developer-API and partner-gated sources until their integration is live | n/a |
| `GET/POST /v1/sites/{id}/consents` | Read, grant or revoke a purpose | n/a |
| `GET /v1/sites/{id}/dashboard`, `/alerts` | Health score, state-of-health trend, generation, faults | `monitoring` |
| `POST /v1/sites/{id}/evidence-pack?kind=warranty_claim\|certificate_summary&format=json\|html` | Evidence pack | `monitoring` |
| `GET /v1/installers/{id}/fleet`, `/sites/{site}/commissioning` | Triage-ranked fleet; handover performance record | `installer_share` |
| `POST /v1/certificates`, `GET\|POST /v1/certificates/{id}/verify` | Issue to a named recipient; verify, optionally against a presented payload | `certificate` + recipient |
| `GET /v1/benchmarks/installers`, `/brands` | De-identified benchmarks, groups of 5 or more | `benchmark` |

Changed 25 Nov 2026: the commissioning endpoint returns `soh_handover` (median battery capacity in the first 60 days as a share of the quoted usable kWh, the value the `CAPACITY_SHORT_AT_HANDOVER` check uses) in place of `soh_first30`. Certificate schema v2 renames `nameplate_usable_kwh` to `quoted_usable_kwh` and adds `handover_capacity_kwh`, `handover_soh` and `short_at_handover`.


## What the marts compute

| Output | Method (demo) |
|---|---|
| Expected generation | `pv_kWp x daily irradiance (postcode) x 0.80` performance ratio |
| Battery state of health | Reported capacity where the API has it (SolarEdge `fullPackEnergyAvailable`, Tesla `total_pack_energy`); otherwise discharge / state-of-charge swing on days with a swing of 40% or more, corrected by sqrt(round-trip efficiency) |
| Warranty curve | Linear from 100% to 70% at 10 years |
| Round-trip efficiency | Rolling 30-day discharge / charge |
| Faults | `OFFLINE`, `DATA_GAPS`, `STRING_UNDERPERFORMANCE`, `SEASONAL_SHADING`, `INVERTER_CLIPPING`, `ARRAY_OVERSIZED` (CEC 133%), `CAPACITY_SHORT_AT_HANDOVER` (first-60-day capacity under 95% of quoted usable kWh; routed to the installer), `CAPACITY_BELOW_WARRANTY`, `CAPACITY_FADE_ACCELERATED`, `RTE_DEGRADED` |
| Health score | Generation 30 + capacity 30 + efficiency 15 + availability 15 + faults 10, rescaled over components with data; grades A to E |
| Meter reconciliation | Inverter export vs CDR smart-meter export |
| Benchmarks | Installer and brand groups from `benchmark`-consented sites only, hidden below 5 sites; brands shown as Brand A to H in synthetic mode |


## Path to production (AWS sketch)

EventBridge schedules start a Step Functions run per source. Lambda adapters use `HttpTransport`, with OAuth refresh tokens in Secrets Manager. Verbatim JSON lands in an S3 raw zone (13-month lifecycle), then Snowpipe loads Snowflake RAW and the same dbt models build the marts. API Gateway fronts FastAPI, and a KMS asymmetric key signs each certificate hash, with a published revocation list. Also add dbt freshness checks in CI, an incremental `fct_site_daily`, BOM or satellite irradiance per postcode, and row-level access by tenant.

## What is real and what is made up

| Area | Status |
|---|---|
| API request paths, parameters, window chunking | Modelled on public docs: SolarEdge Monitoring, Enphase v4, Tesla Fleet energy endpoints, CDS Energy `EnergyUsageRead` |
| Payload shapes | Real field names where documented. Simplified: sub-daily telemetry is pre-aggregated to two samples a day; Enphase epochs use a fixed +10:00 offset; SMA set names are approximated; SolarEdge v2 is not field-compatible with v1, so live mode reshapes it ([REAL_DATA](REAL_DATA.md)) |
| Tesla `live_status` history | The endpoint has no history; SunLedger is assumed to poll it, and fixtures bundle monthly captures |
| Developer-API and partner-gated platforms | Simulated through a generic bridge feed, as if access were in place |
| Battery brands, models and capacities | **Fictional** (for example "Halvora HB Series 2, 9.2 kWh"), drawn independently of the data platform. Real manufacturer names appear only as API integrations, and no figure here is a statement about any manufacturer's products |
| Capacity estimate uncertainty | Assumed about ±3 points, not yet validated |
| Daily sunlight | **Real.** NASA POWER satellite data for 15 grid points covering the 25 demo postcodes, 1 Aug 2025 to 19 Nov 2026, on flat ground, to the nearest 0.15 kWh/m². The panels' output is made up from it |
| Power use on the *Test a battery* page | **Real,** from five Ausgrid homes in winter 2012 (CC BY 3.0 AU). No customer number or postcode is kept. The battery is pretend |
| Homes, owners, faults, installers, insurers, lenders, consents | Synthetic and seeded (reproducible) |
| OAuth sign-in, notifications, authentication | Mocked; the API returns real-format authorise URLs |
| Home and business tests (*Test a battery*) | Real methods. The home sample uses real power use with a pretend battery; the business sample is made up. Not yet run on a real battery |
| Test register | Works; holds no real tests yet |
| SunLedger meter kit, outcome logging | Later options; not built and not in the demo data |
| Pricing, test targets, revenue sums | Hypotheses and estimates |

## Commands

Requires [uv](https://docs.astral.sh/uv/). uv installs Python 3.12 and every dependency; nothing needs bash.

**Windows (PowerShell)**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   # once
git clone https://github.com/HanL1223/sunledger
cd sunledger
uv sync
uv run sunledger build         # synthetic fixtures -> adapters -> DuckDB -> dbt -> certificates (~30 s)
uv run sunledger export-demo   # rebuild demo/index.html from the marts
uv run sunledger serve         # API docs at http://127.0.0.1:8000/docs
```

**macOS / Linux**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/HanL1223/sunledger && cd sunledger && uv sync && uv run sunledger build && uv run sunledger export-demo && uv run sunledger serve
```

| Command | What it does |
|---|---|
| `uv run sunledger build [--sites 220] [--seed N]` | Generate the fleet and API-shaped fixtures, extract them through the adapters, run `dbt build`, issue consented certificates |
| `uv run sunledger models` | Re-run the dbt models only |
| `uv run sunledger export-demo` | Write `demo/index.html` with the data embedded |
| `uv run sunledger serve [--port 8000]` | Run the FastAPI service |
| `uv run sunledger evidence-pack S0001 [--kind certificate_summary] [--out pack.html]` | Render an evidence pack to printable HTML |
| `uv run sunledger certificate issue S0001 --to "Harbourline Home Insurance"` | Issue a certificate to the recipient named in the owner's consent |
| `uv run sunledger certificate verify SLC-...` | Verify a certificate |
| `uv run sunledger meter-test <file> --quoted 13.5 [--reserve 10] [--started-full]` | Home test from a smart meter file; needs no `build` and no account. For a business test, add `--start` and `--end` once for each of the three nights |
| `uv run sunledger meter-study <homes.csv>` | Tally many homes and print the go or stop decision |
| `uv run sunledger register add <tests.csv>` | Keep consented results and print each owner's receipt. Also `withdraw` (deletes every test of that site), `outcome` and `dataset` (safe group totals, with the share that came with a complaint) |
| `uv run --env-file .env sunledger connect <source>` and `pull-live` | Real data for one home (see [Real data](REAL_DATA.md)) |

**Settings** (environment variables): `SUNLEDGER_SEED`, `SUNLEDGER_SITES`, `SUNLEDGER_AS_OF` (default `2026-11-19`), `SUNLEDGER_HISTORY_START` (default `2025-08-01`), `SUNLEDGER_SYNTHETIC` (default `1`), `SUNLEDGER_LIVE` (default `0`), `SUNLEDGER_LLM_MODEL` (Claude model for the optional narrator), `SUNLEDGER_HOME` (repo root override).

**Call the API.** Demo auth is a header stub (see [Architecture](ENGINEERING.md)):

```powershell
curl.exe -H "X-Demo-Role: owner" -H "X-Demo-Tenant: S0001" http://127.0.0.1:8000/v1/sites/S0001/dashboard
```

```bash
curl -H "X-Demo-Role: owner" -H "X-Demo-Tenant: S0001" http://127.0.0.1:8000/v1/sites/S0001/dashboard
```

**AI narrative (optional).** The demo runs offline with a fixed template narrator. To have Claude write the evidence-pack summary instead:

```powershell
$env:ANTHROPIC_API_KEY = "<your key>"
uv run --extra llm sunledger export-demo
```

If the call fails, the pack falls back to the template and records which narrator was used.

**Demo file notes.** `demo/index.html` has inline CSS, JS, SVG and data. Online it loads two Google Fonts (Inter Tight, Instrument Serif); offline it falls back to system fonts. Printing works when the file is opened locally; sandboxed previews block it and show a note. Exports are reproducible: the build date is pinned to the data as-of date, and only the evidence pack's export date varies.

**Windows notes:** stop `serve` before `build` (DuckDB holds a file lock). Fixture paths stay under about 105 characters below the repo root, so a normal path such as `C:\Users\<you>\dev\sunledger` is fine.

### Real data

`pull-live` runs the demo on one real home. It makes real API calls through the same adapters, raw tables and dbt models, and writes the output to the git-ignored `data/live/` folder. The weather source (Open-Meteo) needs no account, but its free plan is for non-commercial use only. Every inverter or battery platform needs a developer app and the owner's consent.

```powershell
uv run --env-file .env sunledger connect enphase
uv run --env-file .env sunledger pull-live --source enphase --site <system_id>
```

For each API's status, sign-up steps, cost, limits and data terms, see [docs/REAL_DATA.md](REAL_DATA.md).

## Project layout

```
docs/PRODUCT_BRIEF.md          background, problem, personas, requirements, consent model, data sources, metrics
docs/BUSINESS_REVIEW.md        is it a good business; when to stop
docs/DATA_PLAN.md              data to start with, what only we hold, and consent
docs/FIELD_TEST.md             call questions, consent wording and test steps
docs/DATA_ACCESS_REVIEW.md     who holds the data, brand coverage, access strategy, edge cases
docs/REAL_DATA.md              live APIs: status, access steps, costs, limits, terms, commands
docs/ENGINEERING.md            this guide
docs/DEMO.md                   the demo, step by step
docs/images/walkthrough/       demo screenshots
examples/                      sample smart meter files and test lists
research/real_homes.py         tries the battery test on 300 real homes
tests/                         tests for the battery test, the register and the demo data
demo/index.html                generated single-file demo (inline CSS/JS/SVG, data embedded)
src/sunledger/
  cli.py                       `sunledger` console script
  config.py                    settings from environment variables
  catalog.py                   fictional products, data sources and access tiers, installers, localities
  adapters/                    one adapter per source, common contract, transports
  synth/                       made-up homes under real sunlight, standing in for the real APIs
  warehouse/                   DuckDB connection, raw landing, dbt runner
  live/                        live mode: OAuth, real-API adapters and mapping, Open-Meteo, pull-live
  evidence/                    narrators (template or Anthropic) and evidence-pack builder
  meter_test.py                home and business tests from a smart meter file (the demo page runs the same methods)
  register.py                  the test register: consent, receipts, withdrawal and safe totals
  certificates.py              issue and verify, canonical JSON, SHA-256 IDs
  api.py                       FastAPI service
  export.py                    marts -> demo/index.html
  web/index.template.html      demo page template
warehouse/                     dbt project: staging, intermediate, marts, seeds, macros
```
