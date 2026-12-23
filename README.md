# SunLedger

**An independent health record for home batteries in Australia.**

> Early concept with a working demo; no customers yet. All demo data is synthetic, and every person, company and battery brand in it is fictional ([details](#what-is-real-vs-simulated)).

## At a glance

**What it does first.** Checks whether a home battery holds the capacity on the quote, using the smart meter already on the house. The owner empties the battery to the grid after dark and loads their meter file. No battery account, no extra hardware.

**Business model.** The self-test is free. A reviewed report for a dispute costs A$99, and installers pay A$20 for each job they test. Fleet monitoring (A$1–3 per site a month) and certificates for insurers and lenders (A$20–50 each) come later. All prices are untested.

**How we use APIs.** The first test needs none. APIs come later, to track a battery's health every day. We never sell API data or put it in a dataset.

**Is it working?** The meter test works today, on a sample file; it has not been run on a real home yet. The rest of the demo uses made-up data. The code for four APIs is written and tested against sample responses, but **no API has been called with a real account yet**.

**Is it worth doing?** As a six-week, low-cost test, yes. Demand is not proven. See the [business review](docs/BUSINESS_REVIEW.md) for the evidence, the sums and when to stop.

| Source | What we use it for | Can we use it today? | ABN needed? | Our code |
|---|---|---|---|---|
| **Owner's smart meter file** | The capacity test | **Yes.** The owner downloads it and gives it to us; nothing to register | No | **Built** |
| Open-Meteo | Sunlight, to work out expected solar output | **Yes, no account needed.** Free for non-commercial use only | No | Built |
| Enphase | Solar, battery and home energy use | **Yes, self-serve.** Battery data may need a paid plan | Not asked for in the docs | Built |
| SolarEdge | Battery capacity, charge and energy | **Yes, self-serve.** Left Australia in Nov 2026, so existing systems only | No: your own name is accepted as the company name (user guides) | Built |
| Tesla | Powerwall charge, capacity and energy | **Apply, Tesla reviews.** Also needs a web domain and a payment method | **Have one ready.** Asks for legal business details, and users report a tax-number field | Built |
| Alpha ESS | Battery capacity, charge and energy | **Yes, with an email.** Each system is added by serial number and check code | Not asked for in user guides | Not built |
| Fox ESS | Battery charge and energy | **Yes, but the owner does it.** They create a key in their own account | No | Not built |
| Sungrow | Battery charge, health on some models | **Apply.** App review, reported as 1–2 business days | No: the portal's terms allow individuals. The form has a company name field | Not built |
| Sigenergy (top brand) | Battery charge and energy | **Not on our own.** Needs an invitation code from Sigenergy (reported 3–5 days) | Unknown | Not built |
| GoodWe (joint top brand) | Battery charge and energy | **Not on our own.** Needs an NDA with GoodWe | Unknown; expect to need a business | Not built |
| Smart meter feed (Consumer Data Right) | The same meter data, collected automatically | **No.** Needs a contract with an accredited provider | Expect yes | Client only |

- **An account is not enough.** Every battery API also needs a real owner (or their installer) to give access to their system.
- **ABN and GST.** As far as the public docs show, we can start with Enphase or SolarEdge without an ABN. An ABN is free to apply for once you are starting a business. GST registration is only compulsory from A$75,000 turnover a year.
- **The gap.** The battery APIs we have built cover small or declining brands. Alpha ESS and Fox ESS are bigger and easy to join, so they are the best ones to build next. The two biggest, Sigenergy and GoodWe, need their agreement first.

Sign-up rules checked 22 Dec 2026 from public docs and user guides; we have not submitted any application. Steps and links: [docs/REAL_DATA.md](docs/REAL_DATA.md#registration-and-abn).

**Try it:** open [demo/index.html](demo/index.html) and choose *Test a battery*, or run `uv run sunledger meter-test examples/meter-test-sample.csv --quoted 13.5 --started-full`.

**Contents:** [At a glance](#at-a-glance) · [In 60 seconds](#in-60-seconds) · [Problem](#the-problem) · [Solution](#the-solution) · [Why now](#why-now) · [Insight and moat](#insight-and-moat) · [Demo](#see-it-in-the-demo) · [Data](#where-the-data-comes-from) · [Business model](#business-model) · [Go-to-market](#go-to-market) · [Risks](#risks-what-has-to-be-true) · [Next steps](#next-steps) · [Glossary](#glossary) · [Quickstart](#quickstart)

---

## In 60 seconds

- **What it is.** An independent check on home batteries. It starts with one question: does the battery hold the usable kWh on the quote? If owners and installers want it, SunLedger then tracks health against the warranty and writes evidence for a dispute.
- **Who it helps.** Owners get proof, not a feeling. Installers see problems before the customer calls and can prove a good handover. Later, insurers and lenders can check a battery's condition.
- **What it never does.** It never sells raw data and never controls the battery. It sells tests and reports made at the owner's direction, installer tools and, later, de-identified comparisons built from owners' own tests.

```mermaid
flowchart LR
  FILE["Owner's smart meter file<br/>after a night discharge"] -- "now" --> SL["SunLedger<br/>measured vs quoted kWh"]
  API["Battery maker's API,<br/>owner consents, read-only"] -. "later" .-> SL
  SL --> SELF["<b>Self-test result</b><br/>for the owner<br/>Free"]
  SL --> TEST["<b>Capacity test per job</b><br/>for the installer<br/>A$20 each"]
  SL -.-> LATER["<b>Daily health, evidence packs,<br/>certificates</b><br/>later"]
```

Solid line: works now. Dotted line: later, only if the first test shows demand. Prices are hypotheses. Raw data is never sold.

## The problem

**Owners.** The manufacturer's app shows how full the battery is. It does not show whether the battery holds what was paid for, or whether it is wearing out faster than the warranty allows. When something looks wrong, the owner has no evidence that will stand up with the installer or the manufacturer.

**Installers.** Installers hear about faults when the customer calls. Their data is spread across several manufacturer portals (we assume four to six; not yet confirmed). In a dispute there is no independent record that the job was done right. The CER inspected 4,322 rebated battery installs and rated **59.7% substandard** and **0.86% unsafe**. The defects were workmanship (labels, wiring, safety switches), not the batteries.

**Insurers and lenders (later).** They cover or finance an asset worth roughly A$10,000 or more (our assumption). They know the brand and install date, but not the battery's condition.

**Nobody independent measures the battery.** Manufacturer apps grade their own products, and their data stays in their cloud. Solar monitoring services focus on solar output, and the best known is owned by a device maker. Retailers and optimisers want control of the battery. Industry checklists ask the installer to confirm the battery charges and discharges, but not to measure how much it holds.

## The solution

SunLedger builds one read-only health record per home, across brands.

- **Meter test (works now).** The owner charges the battery full, discharges it to the grid after dark, then loads the smart meter file. With no solar, every kWh exported came from the battery: a measured minimum. Adding what the house used gives an estimate to compare with the quote: 95% or more holds up, under 85% looks short, and between them is not clear, because inverter losses count against the battery. These limits are provisional. A low result only counts if the battery started at 100%, and a second night that agrees makes it much stronger.
- **Handover check from daily data (demo).** With a maker's API connected, the first 60 days of data are compared with the quote. Below 95% is a *handover shortfall*: an install issue that goes to the installer, not the manufacturer.
- **Health over time.** Capacity against the warranty curve (70% at 10 years), round-trip efficiency, and solar output against the weather. A 0 to 100 health score with every component shown.
- **Alerts and evidence packs.** Each finding says what it means and who should act. A printable report for a warranty or Australian Consumer Law claim, addressed to the right party. AI writes only the summary paragraph; every number comes from the data. It is not legal advice.
- **Outcomes.** After an evidence pack is sent, SunLedger asks what happened: repaired, replaced, refunded or refused. These outcomes are what make the record valuable over time.
- **Fleet triage for installers.** Every shared site ranked by what needs a truck first.
- **Health certificate (Phase 2).** A report the owner shares with one named insurer or lender. Its ID is a fingerprint (SHA-256 hash) of its contents, so any change is detectable. Digital signing is planned.
- **Benchmarks.** De-identified comparisons by brand and installer, only from owners who opted in separately. The demo uses groups of five or more sites; anything sold will use groups of 10 or more.

**One important limit.** SunLedger is performance evidence, not a compliance check. Telemetry cannot see labels, wiring or safety switches, which are the CER's main findings.

## Why now

- **A battery boom with money tied to usable kWh.** The Clean Energy Regulator (CER) reports **569,000+ batteries** installed between 1 July 2025 and 30 September 2026, holding 16.44 GWh. Since 1 May 2026 the federal rebate (the Cheaper Home Batteries Program) is paid per **usable kWh**, in tiers: the first 14 kWh at 100%, 14 to 28 kWh at 60%, and 28 to 50 kWh at 15%, stepping down each January and July. So the quoted usable kWh sets both the price and the rebate, and we found no independent check at handover that the system delivers it. On 11 December 2026 the government announced smaller rebates from March 2027 and an earlier end on 31 December 2029, subject to regulations.
- **Complaints are rising.** The consumer regulator (ACCC) reported in July 2026 that consumer reports about household batteries and new energy services were **up 107% in 12 months**. The industry code has no independent dispute resolution. A top-selling brand issued a limited fire-risk recall in November 2025.
- **The makers' data is closed.** Battery data sits in each manufacturer's cloud. Most leading brands have an official API, but access needs approval, comes in 5-minute steps at best and can be withdrawn; few report battery health. See the [data access review](docs/DATA_ACCESS_REVIEW.md).
- **Owners want to keep control.** Most battery owners have not joined a virtual power plant (VPP): about 24% have by the ACCC's estimate, and 4 to 10% in a household survey. A read-only product that never touches the battery is an easy yes.

## Insight and moat

**Insight.** Almost every home with a new battery already has a smart meter that belongs to neither the battery maker nor the installer. After dark, that meter can measure the battery. So the first check needs no permission from the battery maker and no new device.

**Moat: the results.** Each test adds a measured capacity by brand, size and age, given to us by the owner under our own terms. We have not found anyone publishing this for Australian homes. Repeat tests show ageing, and asking what happened after a report shows which claims succeed.

**Honest limits.** The method is easy to copy; only the results build a lead, and they matter only at scale (we assume about 1,000 tested homes before any data product). It is also not proven that many batteries fall short. If they do not, there is no business here.

## See it in the demo

Download [`demo/index.html`](demo/index.html) and open it in any browser (GitHub shows its source, not the page). It is one self-contained file and works offline. The story below follows the first demo owner. The second, Priya N., shows a battery fading below its warranty curve.

The demo shows the API route (Mei connects her Tesla account). To see the check that needs no API, open *Test a battery* in the demo and choose *Try a sample file*.

**The story.** Mei L. in Tarneit VIC had a battery installed on 16 June 2026, after the per-kWh rebate tiers started. It was quoted at 14.8 kWh usable. In its first 60 days it held 12.4 kWh. That is an install problem, so it goes to the installer, not the manufacturer.

```mermaid
sequenceDiagram
  actor Mei as Mei (owner)
  participant SL as SunLedger
  participant V as Varrowen Solar (installer)
  participant G as GreenNest Lending (Phase 2)
  Mei->>SL: Connect battery account, read-only
  SL->>SL: First 60 days: 12.4 of 14.8 kWh (84.0%)
  SL-->>Mei: Alert: below the 95% handover threshold
  SL-->>Mei: Evidence pack addressed to the installer
  Mei->>V: Send evidence pack
  SL-->>V: Site is P1 in triage, 3 of 4 handover checks pass
  V->>Mei: Check modules, stack and firmware, then fix or offer a remedy
  Mei->>G: Share certificate ID (optional)
  G->>SL: Verify certificate
  SL-->>G: Valid, with contents for the named lender only
```

1. **Pick the platform.** The demo opens on the Owner journey with Mei L. selected: an Ondelle battery (fictional brand), 14.8 kWh usable on the quote, installed by Varrowen Solar. Click **Tesla** ("Owner OAuth": Mei signs in with her own account). SunLedger only asks for read-only access.
2. **Choose what to share.** Each purpose is a separate consent that Mei can revoke at any time. Sharing with her installer and smart-meter data are on. Turn on **Share a health certificate with my insurer or lender**: it goes to GreenNest Lending only.
3. **See quoted vs measured.** Click **Authorise & connect** (23 weeks of history are imported). Mei's battery held **12.4 kWh in its first 60 days: 84.0% of the 14.8 kWh on the quote**, below the 95% handover threshold. Health score 64/100, grade C. Short of the quote: 2.4 kWh. Round-trip efficiency: 89.7%.

   ![Health dashboard: 12.4 of 14.8 kWh quoted in the first 60 days](docs/images/walkthrough/step-03.jpg)

4. **See why the quote matters.** Under **Your quote and the rebate tiers**, Mei's 14.8 kWh quote sits 14 kWh in the 100% band and 0.8 kWh in the 60% band. The measured 12.4 kWh is marked on the same bar: the price and rebate were based on 14.8 kWh, but the battery has delivered 12.4 kWh.
5. **Read the alert.** "Battery holds less than the quoted capacity": Critical, since 16 June 2026, routed to Varrowen Solar. Why it goes to the installer: the shortfall shows from day one (not wear), the battery reports its own capacity, and export matches the retailer's smart meter within 0.1% over 121 days.
6. **Get the evidence pack.** "Battery handover capacity evidence pack" (SLP-4647C9A444E6, site S0221), addressed to Varrowen Solar. It holds the findings, the monthly capacity record, the smart-meter check, a rights summary and a draft message. **Send to Varrowen Solar** is demo only and sends nothing.

   ![Evidence pack addressed to the installer](docs/images/walkthrough/step-06.jpg)

7. **Switch to the installer.** Click **See it in Varrowen Solar's triage**. Varrowen Solar has 34 shared sites, 10 of them P1 (act now). Mei's site is P1 and arrives selected. Another site in the fleet, Sam S. in Bendigo, has a similar shortfall and is also offline, so it ranks first. Mei's handover performance record shows 3 of 4 checks pass: array sizing, solar output and monitoring uptime pass; battery capacity fails (12.4 of 14.8 kWh).

   ![Installer triage with the handover performance record](docs/images/walkthrough/step-07.jpg)

8. **Verify the certificate (Phase 2).** Back in the Owner journey, click **See GreenNest Lending's certificate check**. Certificate SLC-6432-25A3-8DCF-7AF8-D468-8EC6 is Valid until 17 Feb 2027. Only the named lender sees the contents: handover capacity 12.4 of 14.8 kWh (84.0%), state of health 83.6% of quoted, 64/100, grade C. Valid means authentic and unaltered, not an endorsement of the battery. A tamper test and an owner revocation are one click each.

   ![Certificate check by the named lender](docs/images/walkthrough/step-08.jpg)

Also in the demo: **How it works** (sources, pipeline and buyers, with this build's access mix), **Why SunLedger** (market facts, who pays, how it compares), a **Configuration** menu (light or dark theme, and the owner's live consents) and **Export** (print or save the evidence pack as PDF; this works when the file is opened locally).

## Where the data comes from

**Full review:** [docs/DATA_ACCESS_REVIEW.md](docs/DATA_ACCESS_REVIEW.md) (who holds what, brand by brand coverage, the owned-data strategy, edge cases, checked 22 Dec 2026).

**Plan: start with data the owner gives us, then add APIs.** A battery's own data goes to its **manufacturer's cloud**, not to the power company. SunLedger can read it through each maker's official API with the owner's permission, but that data is borrowed: the maker controls access and its terms limit what SunLedger may keep. The owner's smart meter file has no such limit, so it comes first. APIs come later, for daily health tracking.

| Source | Role | Status |
|---|---|---|
| **Owner's smart meter file** (NEM12) | The first check: capacity after a forced night discharge. The owner gives it to us directly | Works now on a sample file. Not yet run on a real home |
| **Handover record and claim outcomes** (entered by installer and owner) | Settings, serials, photos; what happened after a claim | Planned |
| **Manufacturer APIs** (table below) | Later: daily health tracking, with the maker's own figures as a cross-check | Tesla and Enphase built; leading brands need approval |
| **Local read of the inverter** (Modbus or local API) | State of health without the cloud, on brands that allow it | Later, brand by brand, with the maker's written agreement |
| **Smart-meter feed** (Consumer Data Right) | The same meter data, collected automatically; cross-check of exports | Adapter built; needs an accredited partner |

The smart meter measures AC energy after inverter losses, so a small gap to the quote is normal. A meter kit fitted by the installer is a later option; its costs and electrical rules are in [section 6 of the review](docs/DATA_ACCESS_REVIEW.md#6-data-strategy-from-borrowed-to-owned-data).

Brands are listed roughly by share of new installs. The figures come from press coverage and company releases citing SunWiz, and they mix periods, so they cannot be added up. "Simulated" means the demo uses synthetic data in that source's place.

| Source | Share of new installs | How access works | What to know | In the demo |
|---|---|---|---|---|
| Sigenergy | ~25% in 2025, No.1 | Developer portal: app review, then the owner authorises each system | Not confirmed that the app can onboard other people's systems commercially (largest risk). One call per endpoint every 5 minutes; terms not published | Simulated |
| GoodWe | 23% in Q2 2026, joint No.1 with Sigenergy (GoodWe release citing SunWiz) | Switched on per account after a non-disclosure agreement | Uses the account password; ask for a token route. NDA needed | Not yet |
| Sungrow (iSolarCloud) | 17.1% in Mar 2025 (one month) | Developer portal: app key, third-party access enabled per account | Some batteries report state of health (community report) | Simulated |
| Alpha ESS | 15.2% in Mar 2025 (one month) | Free developer registration; systems linked by serial number | Reports battery capacity (kWh); state of health not confirmed. Check whether it is nameplate or measured | Simulated |
| Fox ESS | ~10% by end of 2025 | The owner creates an API key in their account | High friction; partner route to ask for | Not yet |
| Tesla (Fleet API, energy) | Falling | Partner account, then the owner's sign-in; read scope `energy_device_data` | Pay per use; a reported limit of 1 request per site per 5 minutes; the agreement restricts passing user data to third parties (§5.6.7). Reports pack capacity | Adapter |
| Enphase (API v4) | Small (est.) | Self-serve developer portal, then the owner's sign-in | Free plan: 1,000 calls a month | Adapter |
| SolarEdge (Monitoring API v2) | Small; **left Australia** Nov 2026 | Developer app, then the owner's sign-in | Existing systems only. V1 retired 3 Nov 2026. Reports pack capacity | Adapter |
| SMA | Small; **left the home market** in 2026 | Owner's sign-in, but SMA support must issue credentials | Existing systems only | Adapter |
| Fronius (inverter) | Inverter brand | Contract and paid data packages | Needs a business deal | Simulated |
| Smart meter (Energy CDR) | n/a: homes with a smart meter, eastern states | Owner consent under an accredited CDR partner | Meter, tariff and registered-battery details only, **no battery data**; consent lasts up to 12 months; not WA or NT | Adapter |

Not listed: Huawei, SolaX, Growatt, Deye and others, each a small share. Evidence for every row is in the [review's sources](docs/DATA_ACCESS_REVIEW.md#9-sources) and in [docs/REAL_DATA.md](docs/REAL_DATA.md).

The **Consumer Data Right (CDR)** is a government scheme that lets people share their data with approved businesses. Retailers with fewer than 10,000 small customers need not take part. For SunLedger it is a cross-check only: it can confirm what the system exported and which battery was registered, but it cannot see the battery's charge or health. CDR data never goes into the owned dataset.

**What the data cannot tell you.** Tesla and SolarEdge report pack capacity, and SunLedger uses it. Sungrow reports state of health for some batteries, Alpha ESS reports battery capacity, and Sigenergy reports health over a local connection the installer must enable; none is built yet. From daily API data, SunLedger estimates capacity from charging patterns, assumed accurate to within about 3 percentage points; that has not been tested. The meter test gives a measured minimum to compare with.

## Business model

**What is sold, and what is not.** An owner's consent does **not** give SunLedger the right to resell data, and platform terms restrict onward sharing: the [Tesla Fleet API Agreement][tesla-agreement] §5.6.7 bars making user data available "to any third party other than to Users in the Application, without a valid legal basis". SunLedger never sells raw data, and never puts API or CDR data in a dataset or de-identified product. Reports and installer tools for a consenting site may use API readings where the maker's terms allow. It sells:

- **Tests and reports at the owner's direction:** the capacity test, evidence packs, and later certificates to one named insurer or lender.
- **Installer tools:** tests per job, and later fleet triage.
- **Later, de-identified comparisons from owners' own tests:** how often batteries fall short, by brand, size and age, from owners who opted in, in groups of 10 or more, after a de-identification check. Battery data tied to a home is likely personal information, so SunLedger follows the Privacy Act from day one.

| Who pays | For what | Price (hypothesis) | When |
|---|---|---|---|
| Owner | Self-test | Free | Now |
| Owner | Reviewed report for a dispute or home sale | A$99, once | After the first 30 homes |
| Installer | Capacity test per job | A$20 per test | After the first 30 homes |
| Installer | Fleet triage | A$1–3 per site per month | Later, needs API access |
| Insurer or lender | A verifiable health certificate | A$20–50 per certificate | Phase 2, one partner |

**How big is it?** Testing alone is small: 30% of 20,000 installs a month at A$20 is about A$1.4 million a year. It gets big only if a measured test becomes a normal step for rebates, warranties or virtual power plants. The sums are in the [business review](docs/BUSINESS_REVIEW.md#the-numbers).

**Meter kit: later, if at all.** A SunLedger meter fitted at install would give minute-by-minute data, but costs about A$250–600 a home by our estimate. We would only offer it to customers who ask for continuous monitoring. The earlier design is kept in the [data access review](docs/DATA_ACCESS_REVIEW.md#6-data-strategy-from-borrowed-to-owned-data).

## Go-to-market

1. **30 battery owners, Victoria first,** where every electricity distributor offers a free meter data download.
2. **Installers who sell on quality,** or who already have an unhappy customer.
3. **Rebate apps** (Formbay, GreenDeal and similar) that installers already use for every job, as a channel for the test.
4. **Insurers, lenders and virtual power plants** only once there are enough results to show them.

## Risks: what has to be true

| Assumption | Why it might fail | How we test it |
|---|---|---|
| Batteries fall short often enough to matter | The regulator's chair says no battery has failed in 600,000+ installs; reported defects are wiring and labels | 30 real homes: 3 or more must look short, or we stop |
| Owners can run the test | Some plans, export limits and virtual power plants block it; the file arrives a day or more later | 25 of 30 homes give a usable result |
| Installers will pay for a test that can show their own mistake | Many will not want to know | 3 of 10 pay up front for 20 tests at A$20 |
| The result is accurate enough for a dispute | 30-minute data, inverter losses, an estimated house load | Repeat tests on the same home; report only the measured minimum as fact |
| Free or built-in checks do not win | At least one free battery health check exists; makers can show their own health figure | Ask owners why they would or would not pay |
| API access holds, for later features | Approvals, unpublished terms; two built brands left Australia in 2026 | No more API work until the first test passes |
| Data products find buyers | The value of energy data is "not widely understood" (Wattwatchers' ARENA project); the dataset will start small and skewed to people with a problem | No data product before about 1,000 tested homes |
| It is not mistaken for a safety check | The CER's main defects are invisible to battery data | Sell it as performance evidence only |
| Benchmarks cannot be reverse-engineered | Comparing groups before and after one owner leaves could reveal that site | Groups of 10+, added noise, fixed refresh schedule, contracts that ban re-identification |

Rules that do not change: separate consent for each purpose, recorded as an append-only log; read-only access only; no raw data sold, and no API or CDR data in any dataset or de-identified product; CDR data only through an accredited arrangement and only for the consented purpose; evidence packs point to the Australian Consumer Law but are not legal advice.

## Next steps

Six weeks, under A$500. The rules are in the [business review](docs/BUSINESS_REVIEW.md#the-test-six-weeks-under-a500), and the messages, consent wording and steps are in the [field test kit](docs/FIELD_TEST.md).

1. **Test 30 real homes** with the meter test, starting with friends and Victorian owner groups.
2. **Ask 10 installers to pay** for 20 tests up front at A$20 each.
3. **Ask one rebate app** whether a capacity test would fit in its workflow.
4. **Decide.** Go on only if 25 homes give a usable result, 3 or more look short, and 3 installers pay. If not, stop.

Do not build the meter kit, more API connections or data products before then.

## Glossary

- **Usable kWh:** the energy a battery can actually deliver. The price and the rebate are based on it.
- **Meter test:** charge the battery full, discharge it to the grid after dark, and read what the smart meter recorded.
- **NEM12:** the standard file format for detailed smart meter readings in the eastern states. Times are in AEST.
- **Handover shortfall (demo):** the battery held less than 95% of the quoted usable kWh over its first 60 days.
- **Owned data:** data the owner gives SunLedger directly, under SunLedger's own terms, as opposed to data borrowed through a manufacturer's API.
- **De-identified:** changed so that no person or home can reasonably be identified, checked before anything is shared.
- **State of health:** how much of its original capacity a battery still holds.
- **Round-trip efficiency:** how much of the energy put into the battery comes back out.
- **OAuth:** the standard way to give an app access through your own account, without sharing your password.
- **Fleet triage:** the installer's ranked list of every site its owners share, worst first.
- **P1 / P2:** installer priority. P1 means a critical fault is open (act now); P2 means warnings are open (this week).
- **Evidence pack:** a printable report of facts and figures for a warranty or consumer-law claim.
- **Certificate:** a shareable health report whose ID is a fingerprint of its contents.
- **Phase 2:** the later stage, after installers, when insurers and lenders become customers. No insurer or lender has been found pricing home batteries on condition data yet.

---

## Quickstart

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
| `uv run sunledger meter-test <file> --quoted 13.5 [--reserve 10] [--started-full]` | Capacity test from an owner's smart meter file; needs no `build` and no account |
| `uv run sunledger meter-study <homes.csv>` | Tally many homes and print the go or stop decision |
| `uv run --env-file .env sunledger connect <source>` and `pull-live` | Real data for one home (see [Real data](#real-data)) |

**Settings** (environment variables): `SUNLEDGER_SEED`, `SUNLEDGER_SITES`, `SUNLEDGER_AS_OF` (default `2026-11-19`), `SUNLEDGER_HISTORY_START` (default `2025-08-01`), `SUNLEDGER_SYNTHETIC` (default `1`), `SUNLEDGER_LIVE` (default `0`), `SUNLEDGER_LLM_MODEL` (Claude model for the optional narrator), `SUNLEDGER_HOME` (repo root override).

**Call the API.** Demo auth is a header stub (see [Architecture](#architecture)):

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

## Real data

`pull-live` runs the demo on one real home. It makes real API calls through the same adapters, raw tables and dbt models, and writes the output to the git-ignored `data/live/` folder. The free weather source (Open-Meteo) needs no account. Every inverter or battery platform needs a developer app and the owner's consent.

```powershell
uv run --env-file .env sunledger connect enphase
uv run --env-file .env sunledger pull-live --source enphase --site <system_id>
```

For each API's status, sign-up steps, cost, limits and data terms, see [docs/REAL_DATA.md](docs/REAL_DATA.md).

## Architecture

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

<details>
<summary>API endpoints</summary>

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

</details>

<details>
<summary>What the marts compute</summary>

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

</details>

<details>
<summary>Path to production (AWS sketch)</summary>

EventBridge schedules start a Step Functions run per source. Lambda adapters use `HttpTransport`, with OAuth refresh tokens in Secrets Manager. Verbatim JSON lands in an S3 raw zone (13-month lifecycle), then Snowpipe loads Snowflake RAW and the same dbt models build the marts. API Gateway fronts FastAPI, and a KMS asymmetric key signs each certificate hash, with a published revocation list. Also add dbt freshness checks in CI, an incremental `fct_site_daily`, BOM or satellite irradiance per postcode, and row-level access by tenant.

</details>

## What is real vs simulated

| Area | Status |
|---|---|
| API request paths, parameters, window chunking | Modelled on public docs: SolarEdge Monitoring, Enphase v4, Tesla Fleet energy endpoints, CDS Energy `EnergyUsageRead` |
| Payload shapes | Real field names where documented. Simplified: sub-daily telemetry is pre-aggregated to two samples a day; Enphase epochs use a fixed +10:00 offset; SMA set names are approximated; SolarEdge v2 is not field-compatible with v1, so live mode reshapes it ([REAL_DATA](docs/REAL_DATA.md)) |
| Tesla `live_status` history | The endpoint has no history; SunLedger is assumed to poll it, and fixtures bundle monthly captures |
| Developer-API and partner-gated platforms | Simulated through a generic bridge feed, as if access were in place |
| Battery brands, models and capacities | **Fictional** (for example "Halvora HB Series 2, 9.2 kWh"), drawn independently of the data platform. Real manufacturer names appear only as API integrations, and no figure here is a statement about any manufacturer's products |
| Capacity estimate uncertainty | Assumed about ±3 points, not yet validated |
| Homes, owners, faults, weather, installers, insurers, lenders, consents | Synthetic and seeded (reproducible) |
| OAuth sign-in, notifications, authentication | Mocked; the API returns real-format authorise URLs |
| Meter test (*Test a battery*) | Real method, made-up sample file; not yet run on a real home |
| SunLedger meter kit, outcome logging | Later options; not built and not in the demo data |
| Pricing, test targets, revenue sums | Hypotheses and estimates |

## Project layout

```
docs/PRODUCT_BRIEF.md          background, problem, personas, requirements, consent model, data sources, metrics
docs/BUSINESS_REVIEW.md        is it doable, valuable and worth doing; when to stop
docs/FIELD_TEST.md             messages, consent wording and steps for the first 30 homes
docs/DATA_ACCESS_REVIEW.md     who holds the data, brand coverage, access strategy, edge cases
docs/REAL_DATA.md              live APIs: status, access steps, costs, limits, terms, commands
docs/images/walkthrough/       demo screenshots used in this README
examples/                      sample smart meter file and tally (made up)
demo/index.html                generated single-file demo (inline CSS/JS/SVG, data embedded)
src/sunledger/
  cli.py                       `sunledger` console script
  config.py                    settings from environment variables
  catalog.py                   fictional products, data sources and access tiers, installers, localities
  adapters/                    one adapter per source, common contract, transports
  synth/                       seeded synthetic world standing in for the real APIs
  warehouse/                   DuckDB connection, raw landing, dbt runner
  live/                        live mode: OAuth, real-API adapters and mapping, Open-Meteo, pull-live
  evidence/                    narrators (template or Anthropic) and evidence-pack builder
  meter_test.py                capacity test from a smart meter file (the demo page runs the same method)
  certificates.py              issue and verify, canonical JSON, SHA-256 IDs
  api.py                       FastAPI service
  export.py                    marts -> demo/index.html
  web/index.template.html      demo page template
warehouse/                     dbt project: staging, intermediate, marts, seeds, macros
```

## Licence

Proprietary. Copyright (c) 2026 Han Li. All rights reserved. See [LICENSE](LICENSE).

## Sources

Market facts were checked on 25 Nov 2026.

- Clean Energy Regulator, [Solar battery inspection results][cer-results], data to 30 Sep 2026 (page updated 12 Nov 2026).
- Clean Energy Regulator, [Safety a priority as solar battery installations surge][cer], Feb 2026.
- Prime Minister of Australia, [Half a million Cheaper Home Batteries bringing down bills for Australian homes and businesses][pm-500k], 14 Aug 2026.
- Energy Matters, [Battery rebate changes on 1 January 2027][tiers] (tier bands from 1 May 2026), Nov 2026.
- Clean Energy Regulator, [Changes announced to Cheaper Home Batteries Program][cer-dec], 11 Dec 2026 (smaller rebates from March 2027, end on 31 Dec 2029, subject to regulations).
- ACCC, [Growing home battery uptake delivering lower electricity bills but consumer protections needed][accc], 10 Jul 2026 (+107% reports; no independent dispute resolution under the New Energy Tech Consumer Code).
- RenewEconomy, [Australia's top selling home battery issues limited recall over risk of fire][recall], Nov 2025.
- Energy Consumers Australia, [Why households adopt batteries and why many are not joining a VPP][eca], Jul 2026 (reports the ACCC estimate and its own survey).
- Insurance Business, [Lithium battery fires push insurers into underwriting questions and pricing][ins], 11 Nov 2026.
- Tesla, [Fleet API Agreement][tesla-agreement] (last updated 21 Mar 2025), §5.6.7: partners may not "rent, lease, sell, sublicense (except as expressly permitted herein), assign, distribute, publish, transfer or otherwise make available the API or Content or User Personal Data to any third party other than to Users in the Application, without a valid legal basis".
- Data-access and owned-data evidence (manufacturer APIs and terms, market shares, CDR, meter hardware and costs, electrical rules, privacy, Sense, Solar Analytics and Wattwatchers) is in the [data access review](docs/DATA_ACCESS_REVIEW.md#9-sources), checked 22 Dec 2026.

[pm-500k]: https://www.pm.gov.au/media/half-million-cheaper-home-batteries-bringing-down-bills-australian-homes-and-businesses
[accc]: https://www.accc.gov.au/media-release/growing-home-battery-uptake-delivering-lower-electricity-bills-but-consumer-protections-needed
[cer]: https://cer.gov.au/news-and-media/media/2026/february/safety-priority-solar-battery-installations-surge
[cer-results]: https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/small-scale-renewable-energy-system-inspections/solar-battery-inspection-results-report
[tiers]: https://www.energymatters.com.au/renewable-news/battery-rebate-1-january-2027-fake-deadline/
[cer-dec]: https://cer.gov.au/news-and-media/news/2026/december/changes-announced-to-cheaper-home-batteries-program
[ins]: https://www.insurancebusinessmag.com/au/news/property/lithium-battery-fires-push-insurers-into-underwriting-questions-and-pricing-report-596929.aspx
[recall]: https://reneweconomy.com.au/australias-top-selling-home-battery-issues-limited-recall-over-risk-of-fire/
[eca]: https://energyconsumersaustralia.com.au/sites/default/files/2026-07/web-doc-report-survey-why-households-adopt-batteries-why-many-arent-joining-vpp.pdf
[tesla-agreement]: https://digitalassets.tesla.com/tesla-contents/image/upload/Fleet-API-Agreement-EN.pdf
