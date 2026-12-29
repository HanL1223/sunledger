# SunLedger

**An outside check of how much energy a new battery really holds, using the power meter the building already has.**

**Status: active.** Working demo and test method. No customers and no real battery tested yet.

[Demo](demo/index.html) (download and open) · [Demo guide](docs/DEMO.md) · [Business review](docs/BUSINESS_REVIEW.md) · [Data plan](docs/DATA_PLAN.md) · [Engineering guide](docs/ENGINEERING.md) · [Field test kit](docs/FIELD_TEST.md)

## The short version

**The problem.** Australia added more than 569,000 home batteries in 15 months. Buyers pay for a promised amount of stored energy, and the government rebate is based on it too. We have not found anyone independent who measures it for homes or small businesses.

**What we do.** We fill the battery, empty it at night, and read the building's own smart meter to see how much energy came out. There is no solar at night, so the energy came from the battery. At least two of three nights must agree. No new device is needed.

| | |
|---|---|
| **Who pays** | Companies that install home batteries: A$100 a test, to show the customer the battery is good. Owners can also buy one for A$150 |
| **What we earn** | About A$65 a test after costs. One founder covers costs at 1,847 tests a year |
| **Our main data** | The owner's own meter file, given with consent. It is what the paid report is made from |
| **What APIs do** | Help only. The test needs none. Battery makers' APIs could give a second check later |
| **What only we would have** | Energy **promised** against energy **measured**, for every brand, plus what happened next |
| **What is proven** | On real power use from 300 homes, with a pretend battery added, the test gave a clear answer for a good battery 82% of the time. It wrongly called a good one short less than 1% of the time |
| **What is not** | That anyone will pay, and that it works on a real battery. All prices are guesses |

**Next:** test one battery whose size is known, then call five installers and five owners.

```mermaid
flowchart LR
  PAY["<b>Installer or owner pays</b>"] --> YES["<b>Owner says yes</b><br/>in writing"]
  YES --> TEST["<b>Battery emptied</b><br/>on three nights"]
  TEST --> FILE["<b>Owner sends</b><br/>the meter file"]
  FILE --> REP["<b>Report</b><br/>measured vs promised"]
  REP -- "if the owner ticks yes" --> REG[("<b>Our own dataset</b><br/>no names")]
  REG -. "10 or more owners" .-> SELL["Group results<br/>sold later"]
```

**Try it now:** open the demo. It starts on *Test a battery*. Pick a real home, slide how much the pretend battery holds, and see if the test finds it. Then choose *Print or save report* to see what a customer would get.

---

# The full version

**Business:** [Problem](#the-problem) · [How the test works](#how-the-test-works) · [Business model](#business-model) · [Unique data](#our-unique-data) · [APIs](#how-we-use-apis) · [Why now](#why-now) · [Risks](#risks) · [Milestones](#milestones-and-funding)
**Engineering:** [Overview](#engineering) · [Run it](#run-it) · [Glossary](#glossary) · [Sources](#sources)

## The problem

- **Owners** see how full the battery is, not whether it holds what they paid for. If something looks wrong, they have little evidence to show the installer or the maker.
- **Installers** hear about faults when a customer calls, and have no outside record that the job was done right. The Clean Energy Regulator (CER) inspected 4,322 rebated installs and rated 59.7% substandard and 0.86% unsafe. Those defects were labels, wiring and switches, not the batteries, so our test would not find them.
- **Insurers and lenders** know the brand and the date, not the battery's condition. We have found none that price on condition yet, so they come later.

Battery makers' apps check their own products. Industry checklists ask if a battery charges and discharges, not how much it holds.

## How the test works

The full battery sits idle for an hour, empties to the street from midnight AEST until it stops, then sits idle for another hour. The owner sets this in the battery's app, so nobody stays up. We take what the home usually uses and compare it with what the meter recorded. The difference came from the battery. We do this on three nights, and at least two must agree. 95% or more of the quote holds up, under 85% looks short, and in between is "close": a little under the quote, which heat loss can explain. If something went wrong, fewer than two nights agree, or we cannot be sure, the result is "unclear" and we repeat it free or refund it. These limits may change. If the hot water has its own meter channel, we leave it out.
**For a business,** the same method works for sites that cannot send power out. The tester writes down the times.

**How we know the method works.** We took three years of real half-hourly power use from [300 homes in New South Wales][ausgrid-homes], added a pretend 13.5 kWh battery to each, and ran the test about 3,500 times for each row:

| The battery really holds | Meets | Close | Short | Not clear |
|---|---|---|---|---|
| 100% of the quote | **80%** | 2% | 0.3% | 18% |
| 90% | 2% | **84%** | 0.8% | 14% |
| 70% | 0% | 0% | **90%** | 10% |

This check changed the design. Our first version started at 10 pm and used two nights. It gave a clear answer for only about half of homes or fewer. You can [repeat the check](research/real_homes.py). It uses real homes but **not real batteries**, which is why the first milestone is a real one.

**Will it work at my place?** The battery must empty in three hours, or four if it starts at 11 pm (75% of those tests gave a clear answer, against 81%). Add the power you may send out to the power you use at night (both in kW). Multiply by 4. Your battery must be smaller than that, in kWh. If you may send out 5 kW and use 0.5 kW, that is 22 kWh. We guess about half of new batteries fit. The program average is about 29 kWh, and about 23 kWh recently, so half may be too high.

**What can fool it.** Anything large that switches on or off only during the test, on every night. Hot water on a midnight timer makes a good battery look short. Equipment switched off only for the test makes a weak one look good. So timers are turned off, the site signs a log, and a "short" result is repeated before anyone acts on it.

**What it is not.** It is not a safety check. It cannot see labels, wiring or switches, and it does not say why a battery is short.

## Business model

**We sell reports made from data the owner chose to give us.** A result goes only to the owner, and to the installer that paid if the owner agrees. Saying yes to a test does **not** let us sell that data. Battery makers' terms also limit sharing: the [Tesla Fleet API Agreement][tesla-agreement] §5.6.7 bars making user data available "to any third party other than to Users in the Application, without a valid legal basis". So API and CDR data never go in the register or in anything we sell.

| Step | Who pays | For what | Price (*assumed*, before GST) | Starts |
|---|---|---|---|---|
| 1 | Home battery installer | A test for each new battery | A$100, in packs of 10 | After ten calls |
| 2 | Owner | The same test, asked for directly | A$150 in total (business site A$290) | After ten calls |
| 3 | Insurers, lenders, large installers | Group results, 10 or more owners who agreed | A$5,000 a report | After about 1,000 tests |

**One installer test (*all assumed*):** price A$100, cost A$35, left over A$65. The cost covers paid help, finding installers, repeats and refunds, payment fees and storage. Step 3 is not counted in these sums.

| To cover | Yearly costs (*assumed*) | Tests a year | Installers at 10 tests a month | At 25 a month | Share of new batteries |
|---|---|---|---|---|---|
| Founder alone | A$120,000 | 1,847 | 16 | 7 | 0.4% |
| Two people | A$300,000 | 4,616 | 39 | 16 | 1.1% |

**How big must an installer be?** We guess half of batteries fit. So 10 tests a month means fitting at least 20 batteries a month, and 25 means at least 50 (40 and 100 if a quarter fit), even if every owner agrees.

**GST.** We charge none until we are registered. After that, installers pay GST on top and owners see one total price, A$165.

**How big is it?** More than [438,000 batteries][cer-q2] went in during the program's first year, and [over 98%][cer-q4] of program batteries go to homes. We guess half fit the four-hour limit, so the shares of those are 0.8% and 2.1%. At A$70 a test, two people would need 8,572 tests, which we do not think is believable. The working is in the [business review](docs/BUSINESS_REVIEW.md#the-numbers).

**Not in the plan.** The meter kit, more battery APIs, daily tracking, fleet view and certificates are demo ideas. They are not built further or counted.

**Finding customers**

1. **Ten calls:** five home battery installers and five owners, counted separately.
2. **Installers with steady work,** who can set a battery from its app, without a visit. One sale can bring many tests.
3. **Owners who ask directly,** Victoria first, where every distributor offers a meter data download.
4. **Insurers and lenders** only once there are about 1,000 results to show them.

## Our unique data

**This is the most important asset, and today it is empty.** The code to collect it is built and tested. No real test is in it yet.

### How we capture it

```mermaid
flowchart LR
  A["<b>1. Owner signs</b><br/>yes to the test"] --> B["<b>2. Three test nights</b>"]
  B --> C["<b>3. Owner asks power company<br/>for the meter file</b><br/>and sends it to us"]
  C --> D["<b>4. We work out the result</b><br/>file deleted within 90 days"]
  D --> E["<b>Owner gets the report</b>"]
  D -- "if the owner ticks yes" --> F["<b>5. We keep the result</b><br/>no name or address"]
  F --> G["<b>6. We ask later what happened</b><br/>if the owner agreed"]
```

1. **The owner signs.** An installer cannot sign for them.
2. **Four extra choices, all off to start:** send the installer a copy, let us keep the result, count it in group results we may be paid for, and let us ask later what happened. The report is the same whatever they choose.
3. **The meter file** comes from the owner, not from us logging in anywhere. It can take [10 business days][ausgrid].
4. **The owner gets a receipt.** With it they can change their mind, and we delete every result from that site. We keep only a scrambled code, so it is not added again by mistake. Group results already shared cannot be taken back.

The exact words are in the [consent form](docs/FIELD_TEST.md#2-consent-before-any-file).

### What makes it unique

Each result we keep joins up facts that sit in different places today:

| We keep | Who else has it? |
|---|---|
| Energy **promised** on the quote against energy **measured** | Battery makers do not see the quote |
| The same test on **every brand** | Each maker sees only its own batteries |
| How power use looked during a full, planned emptying (no date) | Rare in normal meter data |
| What happened next: fixed, replaced, refunded or refused | Only the owner can tell us |
| The same battery tested again in later years | Takes years to copy |

We have not found anyone publishing this for Australia. **But the list is empty today**, and only the collection is ours: owners can still share their own data with anyone. The register never holds a name, address, meter number, test date or the meter file. More in the [data plan](docs/DATA_PLAN.md). If an owner lets us ask later what happened, their contact details sit in a separate list.

### How it grows

Every paid test can add one record. At A$100 a test, customers pay for the data to be collected.

| Tests with consent | What it lets us do |
|---|---|
| 0 (today) | Nothing to sell but the test itself |
| 30 | See if the method works on real homes |
| 10 owners in one group | Share a first group result, such as one brand and size |
| About 1,000 | Offer paid group results to insurers, lenders and large installers |

**Why it could last.** The method is easy to copy. The history is not: it needs the owner's yes, the quote, and a follow-up on what happened. Battery makers and power companies each hold one piece.

## How we use APIs

| | Data the owner gives us | Data from APIs |
|---|---|---|
| **What it is for** | **The test itself, and what we earn from** | Starting and supporting: a second check, daily tracking later |
| **Who controls it** | The owner | The battery maker, who can switch it off |
| **Do we keep it?** | Only the result, and only if the owner says yes | Never in our dataset |
| **Do we sell it?** | Never the raw file. We sell the report, and later group results | Never |

### What each API is used for

An API is a way for two computer systems to share data. **The battery test needs no API.** We have written code for the ones marked *built* and tried it on sample data. The weather API was called live on 25 December 2026 and works. **No battery account has been connected yet.**

| API | What we would use it for | Can we sign up today? | ABN needed? | Our code |
|---|---|---|---|---|
| Enphase | Second check: solar, battery and home energy use each day | **Yes, online.** Battery data may need a paid plan | Not asked for in the docs | Built |
| SolarEdge | Second check: the size the battery itself reports | **Yes, online.** Older systems only: it left Australia in Nov 2026 | No, your own name is accepted (user guides) | Built |
| Tesla | Second check: Powerwall charge and size | **Apply.** Needs a web domain and a payment method | Have one ready | Built |
| Open-Meteo (weather) | Works out how much solar power to expect. Demo only | Free for non-commercial use only. Paid work needs a [paid plan][open-meteo] | No | **Built, called live** |
| Consumer Data Right (government data-sharing scheme) | Could fetch the same meter readings without the owner downloading a file | **No.** Needs a contract with an approved company | Expect yes | Partly built |
| Alpha ESS, Fox ESS | Daily battery charge and energy | **Yes.** Fox ESS owners must create their own key | Not asked for (user guides) | Not built |
| Sungrow | Daily charge, and battery health on some models | **Apply.** Reported as 1–2 business days | No, individuals are allowed | Not built |
| Sigenergy, GoodWe (the two biggest brands) | Daily battery charge and energy | **Not on our own.** One needs an invitation code, the other a secrecy agreement | Unknown | Not built |

- **Every battery API also needs the owner's permission.** Our account alone shows us nothing.
- **ABN.** An ABN is a free Australian business number. We can try some APIs without one, but must **get one before the first paid test**: a business that pays us more than A$75 without one [must keep back 47%][ato]. GST, a 10% sales tax, is only compulsory from A$75,000 of sales a year.

Checked 22 Dec 2026 from public documents; we have not applied anywhere. More: [how to sign up](docs/REAL_DATA.md#registration-and-abn) and [every brand reviewed](docs/DATA_ACCESS_REVIEW.md).

## Why now

- **A battery boom with money tied to usable kWh.** The Clean Energy Regulator (CER) reports **569,000+ batteries** installed between 1 July 2025 and 30 September 2026, holding 16.44 GWh. Since 1 May 2026 the federal rebate (the Cheaper Home Batteries Program) is paid per **usable kWh**, in tiers: the first 14 kWh at 100%, 14 to 28 kWh at 60%, and 28 to 50 kWh at 15%, stepping down each January and July. So the quoted usable kWh sets both the price and the rebate, and we have not found an independent check at handover that the system delivers it. On 11 December 2026 the government announced smaller rebates from March 2027 and an earlier end on 31 December 2029, subject to regulations. Smaller rebates may mean fewer installs, so this window can close.
- **Complaints are rising.** The consumer regulator (ACCC) reported in July 2026 that consumer reports about household batteries and new energy services were **up 107% in 12 months**. The industry code has no independent dispute resolution. A top-selling brand issued a limited fire-risk recall in November 2025.
- **The makers' data is closed.** Battery data sits in each manufacturer's cloud. Most leading brands have an official API, but access needs approval, comes in 5-minute steps at best and can be withdrawn; few report battery health. See the [data access review](docs/DATA_ACCESS_REVIEW.md).
- **Owners want to keep control.** Most battery owners have not joined a virtual power plant (VPP): about 24% have by the ACCC's estimate, and 4 to 10% in a household survey. Our test never takes control of the battery.

## Risks

| Assumption | Why it might fail | How we test it |
|---|---|---|
| Installers will pay for an outside check | None has been asked. They pay and run the discharge, so it is not fully independent. It may show their own mistake, and they are busy | 2 of 5 buy a pack of 10 for A$1,000, or 2 of 5 owners pay A$150 |
| Enough owners let us keep the result | The unique data depends on it. We do not know how many will tick yes | Count it from the first test |
| Batteries fall short often enough to matter | The regulator's chair says no battery has failed in 600,000+ installs; reported defects are wiring and labels | Count real problems only when the installer or maker confirms |
| Owners can run the test | Large batteries, some plans, export limits and virtual power plants block it; the file can take 10 business days | 22 of the first 30 homes give a usable result |
| The result is accurate enough for a dispute | 30-minute data, heat losses, and power use that moves or is changed on purpose | Test a battery of known capacity first; three nights; a signed log; professional indemnity insurance |
| Installers send every job, not just good ones | They choose which batteries to test | Ask for every job that fits; never quote these results as a national rate |
| The boom lasts | Rebates shrink from March 2027 and end on 31 December 2029, as announced and subject to regulations | Watch the regulator's figures each quarter |
| Free or built-in checks do not win | At least one free battery health check exists; makers can show their own health figure | Ask owners why they would or would not pay |
| API access holds, for later features | Approvals, unpublished terms; two built brands left Australia in 2026 | No more API work until the first 30 tests pass |
| Data products find buyers | The value of energy data is "not widely understood" (Wattwatchers' ARENA project); the dataset will start small and skewed to people with a problem | No group results sold before about 1,000 tests |
| It is not mistaken for a safety check | The CER's main defects are invisible to battery data | Sell it as performance evidence only |
| Benchmarks cannot be reverse-engineered | Comparing groups before and after one owner leaves could reveal that site | Groups of 10 or more different owners today. Before any sale: added noise, a fixed refresh schedule, and contracts that ban re-identification |

Rules that do not change: separate consent for each purpose, recorded as an append-only log; read-only access only; no raw data sold, and no API or CDR data in any dataset or de-identified product; CDR data only through a government-approved partner and only for the agreed purpose; evidence packs point to the Australian Consumer Law but are not legal advice.

## Milestones and funding

The exact rules are in the [business review](docs/BUSINESS_REVIEW.md#go-or-stop).

| Stage | What we do | Go on if | Cost (*assumed*) |
|---|---|---|---|
| 1. Get ready | ABN, insurance quote, lawyer checks the consent wording | All three are done | Quotes needed |
| 2. Prove the method | Test one battery whose real size is known | At least two of three nights are within 5% | Founder's time |
| 3. Prove demand | Ten calls: five installers, five owners | 2 installers buy a pack of 10, or 2 owners pay | Founder's time |
| 4. Prove both together | Test 30 homes: 20 paid by installers, 10 free | 22 give a usable answer, and an installer buys again | About A$1,050 of test costs, against A$2,000 of sales |
| 5. Grow | Sign up installers with steady work | 16 installers sending 10 tests a month | One founder for a year: A$120,000 |

If only one sale comes from a group in stage 3, we make ten more calls, once. If a stage fails, we fix it once or stop. **Funding is mainly for stage 5.** Stage 1 needs a small amount for legal advice and insurance. Stages 2 to 4 are cheap on purpose: they answer whether this deserves funding. Until then we do not build the meter kit, more battery APIs or data products.

## Engineering

**In short:** a small, tested core that does the paid job, and a larger demo around it that shows where the product could go. Full detail, evidence and known gaps are in the [engineering guide](docs/ENGINEERING.md).

| Part | What it is | State |
|---|---|---|
| Battery test | `meter_test.py`: reads the meter file, finds the nights, gives a result and how far off it could be | Works on sample files |
| Test register | `register.py`: consent, receipts, withdrawal, scrambled codes, safe group results | Works, empty |
| Demo page | One HTML file. The meter file is read in the browser and never uploaded | Works offline |
| API connectors | Sign-in, pacing and retries for battery makers, plus weather | Weather called live. Battery APIs not connected |
| Data pipeline | DuckDB and dbt: raw replies kept as they came, then cleaned, then turned into health records | Works on made-up data |
| Checks | Lint and tests, run by hand: `uv run ruff check src tests` and `uv run pytest` | In place. They also check that the demo page and the Python code agree (needs Node.js). Automatic checks on GitHub are not set up yet |

**Choices an engineer may ask about**

- **Few dependencies in the core.** The test and register use only Python's standard library.
- **Raw replies are kept as they arrive** and cleaned later, so any number can be traced back to its source.
- **In the demo, consent is a log, not a switch.** The test register stores only a yes. Signed forms are kept separately.
- **AI never makes a number.** It may write a summary paragraph. If it fails, a template does the job.
- **Privacy by design.** No names in the register, small groups hidden, deleted records wiped from the file.

**Not ready for production:** sign-in is a stub, the register is a local file, and certificates are hashed but not signed. Each has a trigger for when to fix it in the [known gaps](docs/ENGINEERING.md#known-gaps).

## Run it

Needs [uv](https://docs.astral.sh/uv/), which installs Python and everything else.

```bash
git clone https://github.com/HanL1223/sunledger && cd sunledger
uv sync
uv run sunledger meter-test examples/meter-test-sample.csv --quoted 13.5 --started-full   # the battery test
uv run sunledger register --register data/sample/register.db add examples/register-sample.csv   # keep consented results
uv run pytest                                                                              # the tests
uv run sunledger build && uv run sunledger export-demo                                     # the full demo, about 30 seconds
```

Every command, setting and API route is in the [engineering guide](docs/ENGINEERING.md#commands).

## Glossary

- **Usable kWh:** the energy a battery can actually deliver. The price and the rebate are based on it.
- **Home test:** fill the battery, empty it to the street at night, and read what the smart meter recorded. At least two of three nights must agree.
- **Business test:** the same check for sites that cannot send power out, based on how the site's grid use drops while the battery runs.
- **Test register:** our own list of results from owners who agreed. It holds no names, addresses, meter numbers or test dates. Owners and sites are scrambled codes. Withdrawing deletes every test of that site.
- **ABN, GST:** a free Australian business number, and the 10% sales tax.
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
- **Phase 2:** a later stage with insurers and lenders. We have found none pricing home batteries on condition data yet.

## Licence

Proprietary. Copyright (c) 2026 Han Li. All rights reserved. See [LICENSE](LICENSE).

## Sources

Market facts were checked on 25 Nov 2026; market size, ABN and meter-file facts on 24 Dec 2026.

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

[ausgrid]: https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data
[ausgrid-homes]: https://data.nsw.gov.au/data/dataset/solar-home-electricty-data
[open-meteo]: https://open-meteo.com/en/pricing
[ato]: https://www.ato.gov.au/forms-and-instructions/statement-by-supplier-not-quoting-an-abn?page=2
[cer-q2]: https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-june-quarter-2026/consumer-energy-resources
[cer-q4]: https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-december-quarter-2025/small-scale-renewable-energy-scheme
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
