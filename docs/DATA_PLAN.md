# SunLedger data plan

What we can start with today, what only we will hold, and what "exclusive" can honestly mean. Checked 24 December 2026. Not legal advice.

## Do we have enough to start?

**Enough to start testing: yes. Enough to sell data or claim how often batteries fall short: no.** The first test needs only the owner's own smart meter file. That file, given with consent, is our main data and what every sale is made from. Open data and battery makers' APIs only help us start and check. They never go in the register and are never sold.

| Data | What it gives us | Can we use it now? | Limit |
|---|---|---|---|
| **Owner's smart meter file** (NEM12) | The capacity test itself | Yes, with their consent | One site at a time. Ausgrid takes [up to 10 business days][ausgrid] |
| [RWTH Aachen home battery data][rwth] | One-second measurements from 21 real German homes over up to 8 years, which may help check our method | Yes. CC BY 4.0: commercial use is allowed with credit | 21 GB. German homes, older models. The page lists **no reference capacity**, so it may not prove anything. Not downloaded yet |
| [Ausgrid solar homes][ausgrid-homes] | Real half-hourly power use from 300 homes. We used it to choose and check the test, and in the demo | **In use.** CC BY 3.0 AU: commercial use is allowed with credit | New South Wales, 2010 to 2013. No batteries |
| [NASA POWER sunlight][nasa] | Real daily sunlight for the demo's homes | **In use.** Free, with credit | Large grid squares, not the roof |
| [Canberra battery test reports][itp] | Measured capacity and faults for batteries sold here | Yes, to read and cite | Lab tests, mostly mid-2010s models |
| [Regulator postcode data][cer] | How many batteries are installed, and where | Yes, to read and cite. Check its copyright terms before reuse | No brand, no performance |
| Demo data | Shows the product | Yes | Made up. Never use it as evidence |

None of these is exclusive. The register below is the part others would not have.

## What only we will hold

**The register is empty today.** Every consented test will add one record (`sunledger register`):

| We keep | Why it is hard to get elsewhere |
|---|---|
| Measured capacity against the **quoted** capacity | The maker knows the battery. It does not know the quote |
| The shape of the test on the meter, with no date | A controlled full discharge is rare in normal meter data |
| How the owner heard about the test | Lets us show how many came with a complaint |
| Same method across every brand | Each maker sees only its own batteries |
| What happened next: fixed, replaced, refunded, refused | Only the customer can tell us |
| The same site tested again each year | Needs a lasting relationship |

**We never keep** a name, address, meter number, test date or the meter file in the register.

## Can it be exclusive to us?

**The collection can. Each customer's own data cannot, and we should not ask for that.**

- **Customers stay free.** They can give the same meter file to anyone. Asking them to give that up would cost trust and could be an unfair term.
- **The law gives little automatic protection.** Australia has [no European-style database right][mondaq], and courts have refused copyright in automatically compiled directories.
- **So we protect it in practice:** keep the register confidential, share only totals, put no-copying and no-re-identification terms in every contract, and control who can open it.
- **The real lead is time.** Repeat tests and outcomes take years to copy.

**What we can truthfully say:** "A record of tested batteries that nobody else holds." That is not true yet. Say it only once there are enough tests to back it up.

## Consent

The owner first agrees to the test. Then come two separate choices about the register, both off by default. The result is the same either way. If an installer paid, sending it a copy is one more separate choice. So is letting us ask later what happened: contact details stay in a separate list, never in the register. The full wording is in the [field test kit](FIELD_TEST.md#2-consent-before-any-file).

1. **Keep my result** without my details.
2. **Count it in group results, which we may be paid for.** Only in groups of 10 or more different owners. This needs the first choice too.

Each person gets a receipt. With it, `register withdraw` deletes every test of that site. We also remove its row from `field-test/tests.csv` ([steps](FIELD_TEST.md#5-keep-the-results)). We keep only a scrambled code for the site, so it cannot be added again by mistake. Group results already shared, and a copy already sent to an installer, cannot be taken back, and we say so first.

The person agreeing must own the battery or be able to speak for its owner. An installer cannot agree for its customer.

**Privacy law.** Small businesses under A$3 million turnover are mostly exempt from the Privacy Act, but trading in personal information removes the exemption. We follow the Act from day one. Removing names is not always enough: an unusual battery in a small state can be recognised, which is why groups with fewer than 10 different owners are held back. Get a privacy lawyer to check the wording before the first real test.

## How much data is enough?

| Tests | What we can do | What we cannot do |
|---|---|---|
| Under 10 owners | Give each customer their own result | Share any totals |
| 30 | Tell "common" from "rare": if none of 30 is short, the true rate is probably under 10% | Quote a national rate |
| 100 | Give an overall rate to within about 6 points, if about 1 in 10 is short | Compare brands |
| 10+ owners per brand and size | Share that group's totals | Rank brands fairly. Ten is a privacy limit, not proof |
| About 1,000 | Offer paid group results (A$5,000 a report, *assumed*) | Promise anyone will buy them |

People who suspect a problem are more likely to test. The register stores how each site was found, so `register dataset` reports the share that came with a complaint. Tests paid by installers lean the other way: an installer may send only its good jobs.

## Using the register

```
uv run sunledger register --register data/sample/register.db add examples/register-sample.csv
uv run sunledger register --register data/sample/register.db outcome SLT-XXXXXXXX fixed
uv run sunledger register --register data/sample/register.db dataset
uv run sunledger register --register data/sample/register.db withdraw SLT-XXXXXXXX
```

It lives in `field-test/register.db`, which git ignores. Columns for the CSV:

| Column | Example |
|---|---|
| `home`, `owner`, `file` | `Shop B`, `Owner 2`, `shop-b.csv`. Labels are stored only as scrambled codes. Use the same `owner` for every site one owner has |
| `quoted_kwh`, `reserve_pct`, `started_full` | `40`, `0`, `yes` |
| `start`, `end`, then `start2`, `end2`, `start3`, `end3` | Business tests only, one pair a night, AEST: `2026-12-08 00:00` |
| `state`, `brand`, `model`, `install_year` | `NSW`, `Halvora`, `Halvora 40`, `2026` |
| `found_via` | `installer`, `owner group`, `complaint` |
| `consent_keep` | `yes` only if the owner ticked "keep my result" |
| `consent_dataset` | `yes` only if they also ticked group results |

## Next

1. Test one battery whose real capacity is already known.
2. Check whether the RWTH paper gives reference capacities. If not, leave that data out.
3. Have a privacy lawyer check the consent wording.
4. Add the first real tests.

[ausgrid-homes]: https://data.nsw.gov.au/data/dataset/solar-home-electricty-data
[nasa]: https://power.larc.nasa.gov/
[rwth]: https://zenodo.org/records/12091223
[ausgrid]: https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data
[itp]: https://arena.gov.au/knowledge-bank/itp-battery-test-centre-reports/
[cer]: https://cer.gov.au/markets/reports-and-data/small-scale-installation-postcode-data
[mondaq]: https://www.mondaq.com/australia/data-protection/1693106/protecting-data-assets-the-legal-landscape-and-practical-recommendations
