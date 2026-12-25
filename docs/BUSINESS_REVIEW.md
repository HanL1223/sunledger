# SunLedger business review

A sceptical outsider's review from public sources, updated 24 December 2026. It replaces all earlier versions. **No customer has been interviewed and nobody has paid.** Figures marked *assumed* are our guesses. Prices exclude GST (the 10% sales tax).

## Verdict

**Worth ten calls, not yet worth more building.** The best first customer is an installer of home batteries who buys a test for each new battery. On our guesses, one founder needs 16 such installers sending 10 tests a month. Two people need 39, which is hard. If installers will not pay about A$100, we have no believable plan for two people.

| Question | Answer |
|---|---|
| Can we build it? | The test works on 300 real homes' power use with a pretend battery added. It has not been run on a real battery. |
| Will installers pay? | Unknown. Nobody has been asked. |
| Can we build a dataset others lack? | Slowly, and only with consent. The register is empty today. See the [data plan](DATA_PLAN.md). |

## Who pays

**More than 98% of batteries in the federal program [go to homes][cer-q4]**, so a plan built on business sites is too small. We compared three buyers:

| Buyer | Price and cost per test (*assumed*) | Left over | Tests a year for two people | Why we chose this place |
|---|---|---|---|---|
| **1. Home battery installer** (lead) | A$100, cost A$35 | A$65 | 4,616 | One sale can bring many tests |
| 2. Battery owner (follow-on) | A$150 in total, cost A$70 | A$80 | 3,750 | Fewer tests, but each owner must find us, one at a time |
| Business site, 20–200 kWh (on request only) | A$290, cost A$135 | A$155 | 1,936 | Over 1 in 5 of all program business batteries: too many |

The program reached [more than 438,000 installs in its first year][cer-q2]. Under 2% of that is fewer than 8,760 business batteries. So the business test stays available, but we do not chase it.

**Cost of an owner test, A$70:** paid help 25, finding the owner 30, repeats and refunds 10, payment fee 3, storage 2. **Business test, A$135:** paid help 68, finding the business 40, repeats and refunds 20, payment fee 5, storage 2.

**GST.** We cannot charge it until we register, which is compulsory from A$75,000 turnover a year. Until then an owner pays A$150 in total. After that, A$165, shown as [one total price][accc-price]. We keep A$150 either way.

**Why might an installer pay?** To show the customer the battery holds what was quoted, before an argument starts. **Why might it not?** The test may show its own mistake, and there is plenty of work without it.

**What people already pay for:** [Solarsafe][solarsafe] sells an independent site inspection for A$249. It does not say it measures capacity. Our installer price is lower because nobody visits.

## The numbers

**Cost of one installer test** (*all assumed*):

| | A$ |
|---|---|
| Price | 100 |
| Paid help: 20 minutes at A$45 an hour | −15 |
| Finding and keeping installers | −8 |
| Repeats and refunds | −8 |
| Payment fee | −2 |
| Storage and software | −2 |
| **Left over** | **65** |

The installer's own time is not in our cost. It sets the battery from the maker's app, with no visit (about 15 minutes over three nights, *assumed*). If a person must attend at night, this price does not work.

**Break-even** (*assumed*):

| | Yearly costs (*assumed*) | Tests a year | Installers at 10 tests a month | At 25 a month | Share of all new batteries | Share of those that fit |
|---|---|---|---|---|---|---|
| **Founder alone** | A$120,000: A$100,000 pay, A$6,000 insurance, A$6,000 lawyer and accountant, A$8,000 other | 1,847 | 16 | 7 | 0.4% | 0.8% |
| **Two people** | A$300,000, everything included | 4,616 | 39 | 16 | 1.1% | 2.1% |

**"Fits" means about half,** or 219,000 a year (*assumed*). The battery must empty in 4 hours at most (3 is better), so its kWh must be under about 4 times the power (kW) the home can send out plus use at night. At 5 kW out and 0.5 kW used, that is 22 kWh. New batteries [averaged about 23 kWh][cer-q2] in May and June 2026.

**How big must the installer be?** If half its batteries fit, 10 tests a month means fitting at least 20 batteries a month, and 25 tests means at least 50 (40 and 100 if only a quarter fit). That is if every owner agrees; some will not. So we lead with 10. We do not know how many installers are this big. Ask on every call.

**What breaks it:**

| If | Founder alone | Two people |
|---|---|---|
| Price is A$70, not A$100 | 3,429 tests, 1.6% of those that fit | 8,572 tests, 3.9% |
| New installs halve, or only a quarter of batteries fit | 1,847 tests, 1.7% | 4,616 tests, 4.2% |
| Paid help takes 40 minutes, not 20 | 2,400 tests, 1.1% | 6,000 tests, 2.7% |
| Unclear results match our real-home check: 19% need a second test, 9% are then refunded | 1,968 tests, 0.9% | 4,919 tests, 2.2% |
| 20% of tests are refunded | 2,265 tests, 1.0% | 5,661 tests, 2.6% |
| 40% of tests are refunded | 3,637 tests, 1.7% | 9,091 tests, 4.2% |

The real-home row raises the A$8 line to A$12: one free repeat at A$17 for 19% of tests, then a refund for 9%. The other refund rows replace the A$8 line with the lost price, and count every test run. Only an "unclear" result is refunded or repeated free. The other three are answers: "meets" (95% or more of the quote), "close" (85% to under 95%) and "short" (clearly under 85%).

The insurance is professional indemnity: cover in case someone relies on a wrong report. Get a real quote first.

## Where the money comes from

Every sale starts with data the owner chose to give. APIs (links to battery makers' systems) and open data only help us start and check the method. They are never put in the register or sold. We never sell raw data. A result goes only to the owner, and to the installer that paid if the owner agrees.

| Step | Buyer | They pay for | Price (*assumed*) | Starts | Owner's consent |
|---|---|---|---|---|---|
| 1 | Installer | A test and report for each new home battery | A$100, in packs of 10 | After ten calls | To test. The installer's copy is a separate choice |
| 2 | Owner | The same test, asked for directly | A$150 in total (business site A$290) | After ten calls | To test |
| 3 | Insurers, lenders, large installers | Group results | A$5,000 a report | After about 1,000 tests | To keep the result **and** count it in paid group results |

Step 3 is **not counted** in any break-even above. Yearly re-checks are not counted either: they need a new test, and nobody has asked for one.

## The flow

1. An installer buys a pack of 10.
2. The **owner** signs the consent. The installer cannot sign for them.
3. The installer sets the battery to empty on three nights. The owner notes anything large that switches on or off.
4. The owner sends the meter file, which can take [up to 10 business days][ausgrid] from Ausgrid. Larger business meters: not checked.
5. The owner gets the report, whatever it says. The installer gets a copy if the owner agreed, and can never change it.
6. If it is short, we ask what happened next.

## Go or stop

| Step | Go on if | Otherwise |
|---|---|---|
| 1. Test one battery whose real capacity is already known | At least two of three nights are within 5% of it | Fix once, then stop |
| 2. Call 5 home battery installers and 5 owners, counted separately | 2 installers pay A$1,000 for a pack, or 2 owners pay A$150 | A group has only one sale: ten more calls, once. Nobody pays: stop |
| 3. First 30 home tests (20 paid by installers, 10 free) | 22 are usable, and an installer buys a second pack | Stop |

**Why 22 of 30?** On real power use from 300 homes, about 81% of tests of a good battery gave a clear answer. At that rate, 30 homes pass this rule about 9 times in 10. If only 60% really work, it passes about 1 time in 10. Choose homes whose battery empties in 3 hours: at 4 hours the rate falls to about 75%.

If only owners pay, go on with owners alone: step 3 uses 20 owner-paid tests, with no second pack. One founder then needs 1,500 paid tests a year. A "real problem" counts only when the installer or maker confirms it.

**Before the first paid test:** get an ABN (a free business number), an insurance quote and a lawyer's check of the consent. Without an ABN, a business paying us more than A$75 [must keep back 47%][ato].

**Do not build** a meter kit, more APIs, certificates or data products before step 3 passes.

## Hard questions

- **Is it independent?** Installers pay and run the discharge, so this is not fully independent. We work out the result, and the owner always sees it.
- **Can the test be fooled?** Yes. In a simulation, a 30 kWh battery passed as 40 because 6 kW of equipment was off only during the tests. The other way round, a midnight timer makes a good battery look short: 0.3% of tests on real homes. So timers are turned off, the site signs a log, and a short result is repeated before anyone acts on it. That lowers the risk but does not remove it.
- **Will installers send only their good jobs?** Some will. Ask for every job that fits, and never quote installer-paid results as a national rate.
- **Do batteries fall short?** We do not know. The regulator's chair says [no system has failed][abc] in more than 600,000 installs. In one older Canberra lab report, only [3 of 18][canberra] finished without a problem.
- **What stops a copy?** Not the method. Years of results might.
- **What about cheaper checks?** The maker's app is free. It is also the maker's own number. That may be enough for most people.
- **Will the boom last?** The government has announced the federal discount will [end on 31 December 2029][close], subject to regulations. New-battery tests shrink with it.

[cer-q4]: https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-december-quarter-2025/small-scale-renewable-energy-scheme
[cer-q2]: https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-june-quarter-2026/consumer-energy-resources
[solarsafe]: https://www.solarsafe.au/
[ausgrid]: https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data
[ato]: https://www.ato.gov.au/forms-and-instructions/statement-by-supplier-not-quoting-an-abn?page=2
[accc-price]: https://www.accc.gov.au/consumers/pricing/price-displays
[close]: https://mediarelease.co/au/mr03738-changes-announced-to-the-cheaper-home-batteries-program-11122026.html
[abc]: https://www.abc.net.au/news/2026-12-10/fraud-claims-solar-home-batter-program/107470154
[canberra]: https://www.energymatters.com.au/renewable-news/solar-battery-degradation-australia/
