# SunLedger

**An independent health record for home batteries in Australia.**

> Early concept with a working demo; no customers yet. All demo data is synthetic, and every person, company and battery brand in it is fictional ([details](#what-is-real-vs-simulated)).

## At a glance

**Business model.** Installers pay for a battery meter kit (at cost), a capacity test and record for each job (A$100), and a fleet monitoring tool (A$1–3 per site a month). Insurers and lenders pay later for battery health certificates (A$20–50 each). Owners use it free. All prices are untested.

**How we use APIs.** Only to get started: to build and check the product, and to read batteries already installed. For new installs the plan is our own data, from a meter the installer fits (planned, not built). We never sell API data or put it in a dataset.

**Is it working?** The demo works on made-up data. The code for four APIs is written and tested against sample responses, but **no API has been called with a real account yet**.

| API | What we use it for | Can we register today? | ABN needed? | Our code |
|---|---|---|---|---|
| Open-Meteo | Sunlight, to work out expected solar output | **Yes, no account needed.** Free for non-commercial use only | No | Built |
| Enphase | Solar, battery and home energy use | **Yes, self-serve.** Battery data may need a paid plan | Not asked for in the docs | Built |
| SolarEdge | Battery capacity, charge and energy | **Yes, self-serve.** Left Australia in Nov 2026, so existing systems only | No: your own name is accepted as the company name (user guides) | Built |
| Tesla | Powerwall charge, capacity and energy | **Apply, Tesla reviews.** Also needs a web domain and a payment method | **Have one ready.** Asks for legal business details, and users report a tax-number field | Built |
| Alpha ESS | Battery capacity, charge and energy | **Yes, with an email.** Each system is added by serial number and check code | Not asked for in user guides | Not built |
| Fox ESS | Battery charge and energy | **Yes, but the owner does it.** They create a key in their own account | No | Not built |
| Sungrow | Battery charge, health on some models | **Apply.** App review, reported as 1–2 business days | No: the portal's terms allow individuals. The form has a company name field | Not built |
| Sigenergy (top brand) | Battery charge and energy | **Not on our own.** Needs an invitation code from Sigenergy (reported 3–5 days) | Unknown | Not built |
| GoodWe (joint top brand) | Battery charge and energy | **Not on our own.** Needs an NDA with GoodWe | Unknown; expect to need a business | Not built |
| Smart meter (Consumer Data Right) | Cross-check of grid exports | **No.** Needs a contract with an accredited provider | Expect yes | Client only |

- **An account is not enough.** Every battery API also needs a real owner (or their installer) to give access to their system.
- **ABN and GST.** As far as the public docs show, we can start with Enphase or SolarEdge without an ABN. An ABN is free to apply for once you are starting a business. GST registration is only compulsory from A$75,000 turnover a year.
- **The gap.** The battery APIs we have built cover small or declining brands. Alpha ESS and Fox ESS are bigger and easy to join, so they are the best ones to build next. The two biggest, Sigenergy and GoodWe, need their agreement first.

Sign-up rules checked 22 Dec 2026 from public docs and user guides; we have not submitted any application. Steps and links: [docs/REAL_DATA.md](docs/REAL_DATA.md#registration-and-abn).

**Contents:** [At a glance](#at-a-glance) · [In 60 seconds](#in-60-seconds) · [Problem](#the-problem) · [Solution](#the-solution) · [Why now](#why-now) · [Insight and moat](#insight-and-moat) · [Demo](#see-it-in-the-demo) · [Data](#where-the-data-comes-from) · [Business model](#business-model) · [Go-to-market](#go-to-market) · [Risks](#risks-what-has-to-be-true) · [Next steps](#next-steps) · [Glossary](#glossary) · [Quickstart](#quickstart)

---

## In 60 seconds

- **What it is.** When a home battery is installed, the installer's electrician fits a small SunLedger meter and runs a short capacity test. SunLedger then checks whether the battery holds the capacity on the quote, tracks its health against the warranty, and writes evidence the owner can use in a dispute. Batteries already installed connect through the maker's app account instead.
- **Who it helps.** Owners get proof, not a feeling. Installers see problems before the customer calls and can prove a good handover. Later, insurers and lenders can check a battery's condition.
- **What it never does.** It never sells raw data and never controls the battery. It sells reports made at the owner's direction, installer tools and, later, de-identified benchmarks built from its own measurements.

```mermaid
flowchart LR
  NEW["New install: SunLedger meter<br/>and handover test (planned)"] -- "own data" --> SL["SunLedger checks<br/>capacity, health, faults"]
  OLD["Existing battery: maker's cloud,<br/>owner consents, read-only"] -. "borrowed data" .-> SL
  SL --> PACK["<b>Alerts and evidence pack</b><br/>for the owner<br/>Free"]
  SL --> TRI["<b>Handover record and triage</b><br/>for the installer<br/>kit at cost + fees"]
  SL --> CERT["<b>Health certificate</b><br/>for a lender or insurer<br/>A$20–50 each<br/>Phase 2 (later)"]
```

Solid line: data SunLedger measures itself. Dotted line: data read through a manufacturer's API. Prices are hypotheses. Raw data is never sold.

## The problem

**Owners.** The manufacturer's app shows how full the battery is. It does not show whether the battery holds what was paid for, or whether it is wearing out faster than the warranty allows. When something looks wrong, the owner has no evidence that will stand up with the installer or the manufacturer.

**Installers.** Installers hear about faults when the customer calls. Their data is spread across several manufacturer portals (we assume four to six; not yet confirmed). In a dispute there is no independent record that the job was done right. The CER inspected 4,322 rebated battery installs and rated **59.7% substandard** and **0.86% unsafe**. The defects were workmanship (labels, wiring, safety switches), not the batteries.

**Insurers and lenders (later).** They cover or finance an asset worth roughly A$10,000 or more (our assumption). They know the brand and install date, but not the battery's condition.

**Nobody independent measures the battery.** Manufacturer apps grade their own products, and their data stays in their cloud. Solar monitoring services focus on solar output, and the best known is owned by a device maker. Retailers and optimisers want control of the battery. Industry checklists ask the installer to confirm the battery charges and discharges, but not to measure how much it holds.

## The solution

SunLedger builds one read-only health record per home, across brands.

- **SunLedger meter and handover test (planned, new installs).** An off-the-shelf meter, fitted by the installer's licensed electrician during the install, measures energy in and out. At commissioning the battery is charged full and discharged overnight while the meter records it. This gives a measured usable kWh that SunLedger collected itself.
- **Handover record.** The installer enters the quote, serial numbers, settings and photos (labels, isolators, safety switches) in SunLedger's app, and the owner confirms. It records what was photographed; it is not a compliance inspection.
- **Handover check.** Does the battery hold the usable kWh on the quote? Below 95% is a *handover shortfall*: an install issue that goes to the installer, not the manufacturer. Meter results are corrected for inverter losses before comparing with the quote, and the 95% threshold for metered tests is provisional until the pilot sets the tolerance. Systems without a meter use the first 60 days of data instead.
- **Health over time.** Capacity against the warranty curve (70% at 10 years), round-trip efficiency, and solar output against the weather. A 0 to 100 health score with every component shown.
- **Alerts and evidence packs.** Each finding says what it means and who should act. A printable report for a warranty or Australian Consumer Law claim, addressed to the right party. AI writes only the summary paragraph; every number comes from the data. It is not legal advice.
- **Outcomes.** After an evidence pack is sent, SunLedger asks what happened: repaired, replaced, refunded or refused. These outcomes are what make the record valuable over time.
- **Fleet triage for installers.** Every shared site ranked by what needs a truck first, with a handover record for each job.
- **Health certificate (Phase 2).** A report the owner shares with one named insurer or lender. Its ID is a fingerprint (SHA-256 hash) of its contents, so any change is detectable. Digital signing is planned.
- **Benchmarks.** De-identified comparisons by brand and installer, only from owners who opted in separately. The demo uses groups of five or more sites; anything sold will use groups of 10 or more.

**One important limit.** SunLedger is performance evidence, not a compliance check. Telemetry cannot see labels, wiring or safety switches, which are the CER's main findings. Handover photos show what was there; they do not certify it.

## Why now

- **A battery boom with money tied to usable kWh.** The Clean Energy Regulator (CER) reports **569,000+ batteries** installed between 1 July 2025 and 30 September 2026, holding 16.44 GWh. Since 1 May 2026 the federal rebate (the Cheaper Home Batteries Program) is paid per **usable kWh**, in tiers: the first 14 kWh at 100%, 14 to 28 kWh at 60%, and 28 to 50 kWh at 15%, stepping down each January and July. So the quoted usable kWh sets both the price and the rebate, and nobody independent checks that the system delivers it. On 11 December 2026 the government announced smaller rebates from March 2027 and an earlier end on 31 December 2029, subject to regulations.
- **Complaints are rising.** The consumer regulator (ACCC) reported in July 2026 that consumer reports about household batteries and new energy services were **up 107% in 12 months**. The industry code has no independent dispute resolution. A top-selling brand issued a limited fire-risk recall in November 2025.
- **The makers' data is closed.** Battery data sits in each manufacturer's cloud. Most leading brands have an official API, but access needs approval, comes in 5-minute steps at best and can be withdrawn; few report battery health. See the [data access review](docs/DATA_ACCESS_REVIEW.md).
- **Owners want to keep control.** Most battery owners have not joined a virtual power plant (VPP): about 24% have by the ACCC's estimate, and 4 to 10% in a household survey. A read-only product that never touches the battery is an easy yes.

## Insight and moat

**Insight.** There is one moment when a battery can be measured independently and cheaply: the install. An electrician is already in the switchboard, the installer wants proof the job was right, and the owner has just paid for a number of kWh. After that day the battery's data lives in the maker's cloud, on the maker's terms.

**Moat: an owned, first-party dataset.** Each monitored home adds a measured handover capacity, the install settings and photos, health over time and, when something goes wrong, the outcome of the claim. Collected across brands and under SunLedger's own terms, this is data no single party has: makers see only their own brand and never measure the install, installers see only their own jobs, and data read through a maker's API can be withdrawn (Tesla's terms require deleting stored content when access ends). Outcome labels are what a degradation or failure model needs, and no public source of them was found.

**Honest limits.** It is only a moat at scale (we assume about 1,000 monitored sites before any data product), it depends on installers fitting the meter, and degradation takes years to show. Until then SunLedger sells handover evidence and installer tools, not data products.

## See it in the demo

Download [`demo/index.html`](demo/index.html) and open it in any browser (GitHub shows its source, not the page). It is one self-contained file and works offline. The story below follows the first demo owner. The second, Priya N., shows a battery fading below its warranty curve.

The demo shows the API route (Mei connects her Tesla account). The SunLedger meter and handover test are planned and are not in the demo data.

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

**Plan: borrow data to start, then own it.** A battery's own data goes to its **manufacturer's cloud**, not to the power company. SunLedger can read it through each maker's official API with the owner's permission, but that data is borrowed: the maker controls access and its terms limit what SunLedger may keep. So APIs are used to bootstrap the product and to reach batteries already installed, and SunLedger's own measurements become the default for new installs.

| Source | Role | Status |
|---|---|---|
| **SunLedger meter and handover test** (off-the-shelf meter, fitted at install) | Main source for new installs with partner installers; owned data | Planned. Not in the demo data. Meter, protocol and costs to be tested in the pilot |
| **Handover record and claim outcomes** (entered by installer and owner) | Settings, serials, photos; what happened after a claim | Planned |
| **Manufacturer APIs** (table below) | Bootstrap; existing installs; the maker's own figures as a cross-check | Tesla and Enphase built; leading brands need approval |
| **Local read of the inverter** (Modbus or local API) | State of health without the cloud, on brands that allow it | Later, brand by brand, with the maker's written agreement |
| **Smart-meter data** (owner's file, or the Consumer Data Right) | Cross-check of exports; never sees the battery | Adapter built; needs an accredited partner |

A current-clamp meter measures AC power, so on a DC-coupled hybrid battery the test runs with no solar and reports energy delivered after inverter losses. Each result states where it was measured. Details, costs and electrical rules are in [section 6 of the review](docs/DATA_ACCESS_REVIEW.md#6-data-strategy-from-borrowed-to-owned-data).

Brands are listed roughly by share of new installs. The figures come from press coverage and company releases citing SunWiz, and they mix periods, so they cannot be added up. "Simulated" means the demo uses synthetic data in that source's place.

| Source | Share of new installs | How access works | What to know | In the demo |
|---|---|---|---|---|
| Sigenergy | ~25% in 2025, No.1 | Developer portal: app review, then the owner authorises each system | Not confirmed that the app can onboard other people's systems commercially (largest risk). One call per endpoint every 5 minutes; terms not published | Simulated |
| GoodWe | 23% in Q2 2026, joint No.1 with Sigenergy (GoodWe release citing SunWiz) | Switched on per account after a non-disclosure agreement | Uses the account password; ask for a token route. NDA to start in week one | Not yet |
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

**What the data cannot tell you.** Tesla and SolarEdge report pack capacity, and SunLedger uses it. Sungrow reports state of health for some batteries, Alpha ESS reports battery capacity, and Sigenergy reports health over a local connection the installer must enable; none is built yet. Without a meter, SunLedger estimates capacity from charging patterns, assumed accurate to within about 3 percentage points; that has not been tested. The handover test gives each monitored home a measured starting point.

## Business model

**What is sold, and what is not.** An owner's consent does **not** give SunLedger the right to resell data, and platform terms restrict onward sharing: the [Tesla Fleet API Agreement][tesla-agreement] §5.6.7 bars making user data available "to any third party other than to Users in the Application, without a valid legal basis". SunLedger never sells raw data, and never puts API or CDR data in a dataset or de-identified product. Reports and installer tools for a consenting site may use API readings where the maker's terms allow. It sells:

- **Reports at the owner's direction:** evidence packs, and certificates to one named insurer or lender.
- **Installer tools:** the handover record, fleet triage and peer benchmarks for the installer of record.
- **Later, de-identified products from its own measurements:** degradation curves by brand, age and climate, handover shortfall rates, and benchmarks, from sites that opted in, in groups of 10 or more, after a de-identification check. Battery data tied to a home is likely personal information, so SunLedger follows the Privacy Act from day one.

| Who pays | For what | Price (hypothesis) | When |
|---|---|---|---|
| Owner | Nothing to SunLedger (an installer may include the kit in the job price) | Free | From day one |
| Installer | Meter kit, fitted during the install | At cost (about A$250–600 all-in, estimate) | Pilot (SunLedger funds the first ~50 kits) |
| Installer | Handover test and record per job | A$100 per job | Pilot |
| Installer | Fleet triage and peer benchmarks | A$1–3 per site per month | Pilot, once a fleet passes 25 sites |
| Insurer or lender | A verifiable health certificate | A$20–50 per certificate | Phase 2, one partner |
| Insurers, lenders, others | De-identified indices and portfolio monitoring | Not yet priced | Phase 3, after about 1,000 monitored sites |

**Hardware economics.** SunLedger cannot fund the meter from a monthly fee: a A$300 kit at A$1–3 a month takes 8 to 25 years to pay back. So the installer buys the kit at cost as a line item on the job (roughly 2–6% of a A$10,000 battery job; job size is our assumption) and can pass it to the owner. SunLedger earns the handover fee and the subscription, and builds the dataset. As an illustration only, not a forecast: 1,000 monitored installs a year at A$100 is A$100,000, plus 2,000 sites on triage at A$2 a month (A$48,000 a year) and 1,000 certificates at A$35 (A$35,000).

## Go-to-market

1. **One mid-size Victorian installer** doing rebate jobs. The meter and handover test are offered as dispute protection and a selling point ("your battery's capacity, measured at handover"), installer-branded for the owner.
2. **More installers in Victoria, then other states**, using the first installer's handover records and callback savings as the case.
3. **Insurers and lenders** once there are enough certificates from measured handovers (Phase 2).
4. **De-identified data products** once the owned dataset is large and varied enough (Phase 3).

Existing battery owners can connect through their maker's API at any time; they get the same alerts and evidence packs, labelled as estimates where no test was run.

## Risks: what has to be true

| Assumption | Why it might fail | How we test it |
|---|---|---|
| Installers fit the meter and pay for the kit | Adds cost and time to every job; margins are thin | Pilot kill criteria: fitted on 50%+ of eligible jobs, a written commitment to pay at cost for kits after the funded ones, all-in under A$600 a site |
| The handover test is practical | Export limits, time on site, owners' reserve settings; no industry standard to copy | 60%+ of monitored sites complete a valid test; installers start it in about 15 minutes |
| Owners consent at handover | It is a hassle; privacy worries; no pain yet | Pilot target: 40%+ of new jobs |
| Installers accept a record that can show their own shortfall | SunLedger routes handover shortfalls to them | Installer calls first; the owner holds the consent and the record cannot be deleted by the installer |
| Hardware does not sink the business | Consumer energy hardware has a poor record (Sense stopped selling its monitor; Solar Analytics stopped new Wattwatchers sites); Wi-Fi dropouts | Off-the-shelf, RCM-marked meter only; no own-brand device; offline under 10% of days |
| Makers do not object | A maker may say a connection affects the warranty, or change local access (Tesla removed it on Powerwall 3 home Wi-Fi) | Current clamps do not touch the inverter; local reads only with written agreement |
| API access holds for existing systems | Sigenergy third-party onboarding unconfirmed; approvals; unpublished terms; two built brands left Australia in 2026 | Apply in week one; terms in writing; APIs are a supporting source, not the asset |
| Data products find buyers | The value of energy data is "not widely understood" (Wattwatchers' ARENA project); the dataset will start small and skewed to one installer | No data product before about 1,000 monitored sites across several installers; stay an installer tool if nobody pays |
| It is not mistaken for a safety check | The CER's main defects are invisible to battery data | Sell it as performance evidence only; photos are a record, not an inspection |
| Benchmarks cannot be reverse-engineered | Comparing groups before and after one owner leaves could reveal that site | Groups of 10+, added noise, fixed refresh schedule, contracts that ban re-identification |

Rules that do not change: separate consent for each purpose, recorded as an append-only log; read-only access only; no raw data sold, and no API or CDR data in any dataset or de-identified product; CDR data only through an accredited arrangement and only for the consented purpose; evidence packs point to the Australian Consumer Law but are not legal advice.

## Next steps

1. **Talk to about 10 installers:** is the problem real, would their electrician fit a meter during the install, and would they pay for the kit at cost?
2. **Choose an RCM-marked meter and write the handover test,** then dry-run it on two or three friendly homes, including one DC-coupled system.
3. **Apply for API access** with Sigenergy and Sungrow and start GoodWe's NDA in week one, then Fox ESS and Alpha ESS, to bootstrap and cover existing systems. Tesla and Enphase connections are already built.
4. **Get a one-hour legal read** of the data terms (storing, model training) and the privacy plan (de-identification, automated decisions).

Then a 90-day plan:

| Days | Goal | Done when |
|---|---|---|
| 1 to 30 | Installer calls; meter chosen; test protocol drafted and dry-run on 3 homes; API applications lodged and written terms requested | A protocol that works on 3 homes; at least one top-two brand API approved or in review |
| 31 to 60 | Pilot with one mid-size Victorian installer: meter and handover test on new jobs, handover records, triage | 25+ monitored sites; 60%+ valid tests; first shortfall caught at handover |
| 61 to 90 | Outcome logging live; first insurer or lender conversation using measured handovers; kill-criteria review | A written commitment from the installer to pay for further kits at cost, or a decision to stay API-first |

Pilot targets (12 weeks, one Victorian installer; same as the [product brief](docs/PRODUCT_BRIEF.md)): meter fitted on 50%+ of eligible new jobs; 60%+ of monitored sites complete a valid handover test; 40%+ of owners consent at handover; 50%+ opt in to benchmarks; 60%+ of eventual callbacks caught early; 70%+ of flagged sites really needed action; the installer pays for kits at cost and signs a letter of intent at A$2 per site per month; one insurer or lender reviewing certificates from monitored pilot sites.

## Glossary

- **Usable kWh:** the energy a battery can actually deliver. The price and the rebate are based on it.
- **Handover shortfall:** the battery holds less than 95% of the quoted usable kWh, measured by the handover test or, without a meter, over its first 60 days.
- **SunLedger meter:** an off-the-shelf meter with current clamps, fitted by a licensed electrician during the install, that measures energy in and out of the battery circuit (planned).
- **Handover test:** charge the battery full, then discharge it overnight with no solar while the SunLedger meter records the energy delivered (planned).
- **Owned data:** data SunLedger measures or collects itself, under its own terms and the owner's consent, as opposed to data borrowed through a manufacturer's API.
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
| SunLedger meter, handover test, handover photos, outcome logging | Planned; not built and not in the demo data |
| Pricing, kit costs, pilot targets, revenue scenario | Hypotheses and estimates |

## Project layout

```
docs/PRODUCT_BRIEF.md          background, problem, personas, requirements, consent model, data sources, metrics
docs/DATA_ACCESS_REVIEW.md     who holds the data, brand coverage, access strategy, edge cases
docs/REAL_DATA.md              live APIs: status, access steps, costs, limits, terms, commands
docs/images/walkthrough/       demo screenshots used in this README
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
