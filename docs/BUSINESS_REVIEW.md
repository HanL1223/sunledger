# SunLedger business review

A sceptical outsider's review, in the style of a startup accelerator application, from public sources on 23 December 2026. No customer has been interviewed. Prices, volumes and thresholds marked *assumed* are guesses to test.

## Verdict

**Doable: yes. Valuable: not proven. Worth doing: yes, as a six-week test that costs almost nothing.** The earlier plan (a meter kit on every install) was too heavy to start with, so it moves to later.

| Question | Answer |
|---|---|
| Can we build it? | Yes. The first check now needs only the owner's smart meter file: no battery account, no hardware. It is built and works on a sample file. It has not been run on a real home yet. |
| Does anyone need it? | Unclear. Complaints are up, but nobody has shown that batteries often fall short of the quoted capacity. |
| Will anyone pay? | Unclear. A similar independent battery check sells for electric cars. |
| Is it a big company? | Not as a testing service. Only if a measured capacity test becomes a normal, or required, step for rebates, warranties or virtual power plants. |

## What the evidence says

**For**

- The market is large: more than 640,000 batteries since July 2025, and almost 60% of inspected installs were substandard ([ABC, Dec 2026][abc-fraud]).
- Consumer reports about batteries and new energy services rose 107% in a year (ACCC, July 2026).
- Paying for an independent battery check is normal elsewhere: [EV360][ev360] sells electric car battery certificates from A$199.
- Grid planners already discount batteries. Western Australia's 2026 outlook reportedly counts only half of the capacity of some household batteries ([Uptick, Nov 2026][uptick]).

**Against**

- The regulator's chair says no battery system has failed in more than 600,000 installs ([ABC][abc-fraud]). The reported defects are wiring, labels and sales conduct, not missing capacity.
- Installs fell from a record 68,598 in April 2026 to just over 20,000 in May ([ABC, Jul 2026][abc-fall]). A business that needs new installs is exposed to rebate changes.
- Rebate apps such as [Formbay][formbay] and GreenDeal already collect serial numbers, photos and checklists. A second handover app would duplicate them.
- A free service already offers [independent battery health checks][hbh] to homeowners. We could not see how it works or earns money.

## What changes

| Before | Now | Why |
|---|---|---|
| Installer fits a meter kit (A$250–600) on every job | Use the smart meter already on the house | No kit cost, no electrician and no change to the job |
| Battery makers' APIs to start | No API needed for the first check | Access can be refused or withdrawn |
| Our own handover app with photos | Only the capacity result; later, offer it through rebate apps | Those apps already collect the rest |
| Installer pays A$100 per handover | A$20 per test (*assumed*) | Cheap enough to try, and close to no work to deliver |

## How the test works

1. The owner charges the battery to 100%.
2. After dark, the owner uses the battery app to discharge to the grid until it stops, then leaves the battery off for two hours. Ideally they repeat it on a second night.
3. The owner downloads the detailed smart meter file and loads it into SunLedger.

There is no solar after dark, so every kWh exported came from the battery. That is a measured minimum. Adding what the house used at the same time gives an estimate, which is compared with the quote.

**Guards against a wrong answer.** A low result counts only if the owner confirms the battery started at 100%. If the battery may not have been emptied, or the readings are not actual reads, the result is "not clear yet". Two nights within 5% of each other count as a repeat.

**Limits.** The file is often in 30-minute steps and arrives a day or more later. The meter sees AC energy after inverter losses, so 85–95% of the quote is reported as "not clear yet". Some retail plans, virtual power plants and export limits prevent the test. It shows that a battery is short, not why. Victoria is the easiest place to start: [every distributor offers a download][vic-data].

**The data is ours to use, with consent.** The owner gives us their own file directly, under our terms. No maker's API terms apply. The Privacy Act still matters, and we never sell a home's data.

## The numbers

These are rough upper limits, not forecasts.

| Line | Sum | A year |
|---|---|---|
| Installer tests | 20,000 installs a month × 12 × 30% share × A$20 | A$1.4 million |
| Owner reports | 1% of 640,000 owners × A$99, once | A$0.6 million, once |

So testing alone is a small business. It is worth starting because it is cheap and it answers the question that matters: **how often do batteries hold less than the quote?** Nobody appears to have published that for Australian homes. If the answer is "often", insurers, retailers and regulators have a reason to care. If it is "rarely", we stop.

## The test: six weeks, under A$500

| Step | Pass | If it fails |
|---|---|---|
| 30 real homes run the test, Victoria first | 25 give a usable result | Fix the instructions once, then stop |
| Count the short ones (under 85% of the quote) | 3 or more of 30 | Demand is not there: stop |
| Ask 10 installers to buy 20 tests up front at A$20 | 3 pay | Try one rebate app as a partner, then stop |

Thirty homes cannot give an accurate national rate. It is enough to tell "common" from "almost never".

**Do not build** the meter kit, more API connections, certificates or data products until all three pass.

Use the [field test kit](FIELD_TEST.md) to run it. `sunledger meter-study` keeps the tally and prints the decision.

## Hard questions

- **Why would an installer pay for a test that might show their own mistake?** Many will not. The ones who will are those competing on quality or already in a dispute.
- **Why won't battery makers do this?** They can show a health figure, but an owner in a dispute with them needs someone else's number.
- **What stops a copy?** Nothing at first; the method is simple. The lead is the set of results, by brand and age, that builds up with consent.
- **What is the way to a big company?** Becoming the accepted test: for a rebate audit, a warranty claim or a virtual power plant that needs to know what its batteries can really deliver. None of these is agreed or promised.

[abc-fraud]: https://www.abc.net.au/news/2026-12-10/fraud-claims-solar-home-batter-program/107470154
[abc-fall]: https://www.abc.net.au/news/2026-07-18/battery-installation-rates-collapse-solar-coaster-strikes-back/106909726
[ev360]: https://ev360.com.au/
[uptick]: https://blog.uptickproject.com/australias-home-battery-vpps-the-second-half-from-installations-to-entitlements-e901aae4113c
[formbay]: https://formbay.com.au/what-we-do
[hbh]: https://homebatteryhealth.com.au/
[vic-data]: https://energysorted.com.au/resources/how-to-get-smart-meter-data
