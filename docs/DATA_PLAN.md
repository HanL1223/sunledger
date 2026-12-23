# SunLedger data plan

What we can start with today, what only we will hold, and what "exclusive" can honestly mean. Checked 24 December 2026. Not legal advice.

## Do we have enough to start?

**Enough to start testing: yes. Enough to sell data or claim how often batteries fall short: no.** The first test needs only the customer's own smart meter file.

| Data | What it gives us | Can we use it now? | Limit |
|---|---|---|---|
| **Customer's smart meter file** (NEM12) | The capacity test itself | Yes, with their consent | One site at a time |
| [RWTH Aachen home battery data][rwth] | One-second measurements from 21 real German homes over up to 8 years, to check our method against real batteries | Yes. CC BY 4.0: commercial use is allowed with credit | 21 GB. German homes and older models. **Not downloaded or tested yet** |
| [Canberra battery test reports][itp] | Measured capacity and faults for batteries sold here | Yes, to read and cite | Lab tests, mostly mid-2010s models |
| [Regulator postcode data][cer] | How many batteries are installed, and where | Yes, to read and cite. Check its copyright terms before reuse | No brand, no performance |
| Demo data | Shows the product | Yes | Made up. Never use it as evidence |

None of these is exclusive. They help us start and check the method. The register below is the part others do not have.

## What only we will hold

Every consented test adds one record to the **test register** (`sunledger register`):

| We keep | Why it is hard to get elsewhere |
|---|---|
| Measured capacity against the **quoted** capacity | The maker knows the battery. It does not know the quote |
| The shape of the test on the meter, with no date | A controlled full discharge is rare in normal meter data |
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

**What we can truthfully say:** "An independent record of tested batteries that nobody else holds." Say it only once there are enough tests to back it up.

## Consent

Two separate choices, both off by default. The result is the same either way.

1. **Keep my result** without my details.
2. **Count it in shared totals.** Only in groups of 10 or more.

Each person gets a receipt. With it, `register withdraw` deletes their record. We keep only a scrambled fingerprint of the file, so the record cannot be added again by mistake. Totals already shared cannot be recalled, and we say so first.

For a business site, the person agreeing must be able to speak for the battery's owner. An installer cannot agree for its customer.

**Privacy law.** Small businesses under A$3 million turnover are mostly exempt from the Privacy Act, but trading in personal information removes the exemption. We follow the Act from day one. Removing names is not always enough: an unusual battery in a small state can be recognised, which is why groups under 10 are held back. Get a privacy lawyer to check the wording before the first real test.

## How much data is enough?

| Tests | What we can do | What we cannot do |
|---|---|---|
| 0–9 | Give each customer their own result | Share any totals |
| 30 | Tell "common" from "rare": if none of 30 is short, the true rate is probably under 10% | Quote a national rate |
| 100 | Give an overall rate to within about 6 points, if about 1 in 10 is short | Compare brands |
| 10+ per brand and size | Share that group's totals | Rank brands fairly. Ten is a privacy limit, not proof |
| 1,000, with repeat tests | Discuss a data product, such as ageing by brand | Promise anyone will buy it |

People who suspect a problem are more likely to test. The register stores how each site was found, so we can see that bias and report it.

## Using the register

```
uv run sunledger register add examples/register-sample.csv
uv run sunledger register outcome SLT-XXXXXXXX fixed
uv run sunledger register dataset
uv run sunledger register withdraw SLT-XXXXXXXX
```

It lives in `field-test/register.db`, which git ignores. Columns for the CSV:

| Column | Example |
|---|---|
| `home`, `file` | `Shop B`, `shop-b.csv` (the label is not stored) |
| `quoted_kwh`, `reserve_pct`, `started_full` | `40`, `0`, `yes` |
| `start`, `end` | Business tests only, AEST: `2026-12-08 22:00` |
| `state`, `brand`, `model`, `install_year` | `NSW`, `Halvora`, `Halvora 40`, `2026` |
| `found_via` | `installer`, `owner group`, `complaint` |
| `consent_test`, `consent_dataset` | `yes` or `no` for each choice above |

## Next

1. Download two or three of the smaller RWTH files and check our estimates against them.
2. Have a privacy lawyer check the consent wording.
3. Add the first 10 real tests.

[rwth]: https://zenodo.org/records/12091223
[itp]: https://arena.gov.au/knowledge-bank/itp-battery-test-centre-reports/
[cer]: https://cer.gov.au/markets/reports-and-data/small-scale-installation-postcode-data
[mondaq]: https://www.mondaq.com/australia/data-protection/1693106/protecting-data-assets-the-legal-landscape-and-practical-recommendations
