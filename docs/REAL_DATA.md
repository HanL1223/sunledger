# Real data

The demo can run on one real home instead of the synthetic fleet. `sunledger pull-live` calls the real APIs through the same adapters, lands the responses in the same `raw` tables, runs the same dbt models and writes the demo page. Checked against the official docs on 1 Dec 2026; market and access notes updated 22 Dec 2026.

**Short answer:** every battery platform needs some form of approval plus the owner's (or installer's) authorisation. Some use owner sign-in (OAuth: Tesla, Enphase, SolarEdge), some an approved developer app (Sigenergy, Sungrow, Alpha ESS), some an owner key or an NDA (Fox ESS, GoodWe). SolarEdge retired its V1 site API keys on 3 Nov 2026. Weather is the one source that needs no account. For who holds which data and brand coverage, see [DATA_ACCESS_REVIEW.md](DATA_ACCESS_REVIEW.md).

**Role of these APIs.** Manufacturer APIs are a **bootstrap and supporting source**: they let SunLedger build and calibrate its models, show value early, and reach batteries already installed. They are not the asset. Makers control access, and their terms limit what may be kept (the Tesla Fleet API Agreement §10.3.6 requires deleting stored content when the agreement ends). For new installs the plan is SunLedger's own data: a meter fitted at install and a handover test ([review §6](DATA_ACCESS_REVIEW.md#6-data-strategy-from-borrowed-to-owned-data)). Data from these APIs never goes into a dataset or de-identified product; reports for a consenting site may use it where the maker's terms allow. It is used to tune models only where the maker's terms allow.

## Status at a glance

| Source | Status | What you need | Cost | Implemented |
|---|---|---|---|---|
| Owner's smart meter file (NEM12) | **Works now** on a sample file; not yet run on a real home | The owner downloads the detailed file and runs `sunledger meter-test` | Free | Yes: `meter_test.py` |
| SunLedger meter + handover test (own device) | **Later option, not built.** Owned data, not an API | Off-the-shelf RCM-marked meter fitted by a licensed electrician at install; a handover test protocol | Est. A$250–600 per install, at cost to the installer | No. No loader or test protocol yet |
| Local inverter read (Modbus TCP or local API) | **Not built.** Varies by brand and firmware | Installer enables it; the maker's written agreement; a gateway on site | Not costed | No. Community sources: Sigenergy and Alpha ESS expose state of health; Sungrow charge level and power; GoodWe and Fox ESS local access; Tesla Powerwall 3 removed home-Wi-Fi access (Sep 2026) |
| NASA POWER (daily sunlight) | **In use** in the demo: fetched once and stored in the repo | Nothing | Free, credit asked for | Yes: `synth/sunlight.csv` |
| Open-Meteo (irradiance) | **Works now** | Nothing | Free, non-commercial | Yes, pulled on every live run |
| Enphase API v4 | **Needs dev account** (self-serve, same day) | Developer app + an Enphase owner's consent | Watt plan free | Yes |
| SolarEdge Monitoring API v2 | **Needs dev account** (self-serve, same day). SolarEdge left Australia in Nov 2026: existing systems only | Developer app + a SolarEdge owner's consent + an HTTPS redirect page | Free tier | Yes |
| Tesla Fleet API (Powerwall) | **Needs dev account** + your own domain + billing | App approval, hosted public key, partner registration | Pay per use | Yes |
| SMA | **Needs SMA onboarding** (assisted, not self-serve). SMA left the Australian home market in 2026: existing systems only | Client issued by SMA developer support | Not published | Auth and transport yes; data paths not yet verified |
| Energy CDR (smart meter) | **Needs accreditation** for automated access. Without it, the owner can request a meter data file from the retailer or network ([Ausgrid example](https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data)) | An accredited CDR provider or representative arrangement | Provider fees (not published) | Client yes; runs only through a provider |
| Sigenergy, Sungrow, Alpha ESS | Developer app with review (Sigenergy, Sungrow) or serial-number binding (Alpha ESS). Not confirmed that Sigenergy's app can onboard other people's systems commercially | Approved app + the owner's or installer's authorisation | Not published | No: still simulated. Sigenergy and Sungrow are the next adapters to build |
| GoodWe, Fox ESS | NDA, then account login (GoodWe; start the NDA in week one); owner API key (Fox ESS) | See [DATA_ACCESS_REVIEW.md](DATA_ACCESS_REVIEW.md) | Not published | No |
| Fronius | Contract and paid data packages | Business agreement | Paid | No: still simulated |

**Fastest path to real data on day one:** whichever of Enphase or SolarEdge the founder's (or a friendly owner's) home uses. These are the quickest to set up, but they are small brands in new Australian installs; Sigenergy, GoodWe and Sungrow matter most and need approval or an NDA first. Enphase is the quickest to set up: free plan, instant API key, and Enphase hosts the redirect page, so no website is needed. SolarEdge is the same amount of work plus a redirect page (a GitHub Pages URL is enough). Weather comes from Open-Meteo automatically.

## Registration and ABN

Checked 22 Dec 2026 from public documents and user guides. No application has been submitted, so a form may ask for more than is listed here.

| API | Who approves | Business details asked for |
|---|---|---|
| Open-Meteo | Nobody | None on the free, non-commercial tier |
| Enphase | Nobody: "Anyone can register" ([quick start](https://developer-v4.enphase.com/docs/quickstart.html)) | None listed |
| SolarEdge | Nobody: self-serve ([docs](https://api-docs.solaredge.com/)) | A developer profile with a company name; users report entering their own name ([guide](https://github.com/rvdwal1991/solaredge-v2-ha)) |
| Tesla | Tesla reviews each request ([docs](https://developer.tesla.com/docs)) | Legal business details. A Tesla engineer said in Dec 2023 that individuals can enrol ([issue](https://github.com/teslamotors/vehicle-command/issues/111)), but users report a tax-number field. Use a real ABN |
| Alpha ESS | Nobody: email sign-up ([guide](https://homey.app/fr-ma/app/nl.aboreaon.alpaess/)) | None reported |
| Fox ESS | Nobody: the owner generates a key in their account ([guide](https://www.github.com/macxq/foxess-ha)) | None |
| Sungrow | Sungrow, reported as 1–2 business days ([ODS-E](https://opendataschema.energy/docs/schemas/inverter-api-access.html)) | Company name field; the [service agreement](https://developer-api.isolarcloud.com/static/html/service/index.html?lang=_en_US) covers individuals as well as companies |
| Sigenergy | Sigenergy: invitation code, typically 3–5 days ([Shelly guide](https://www.shelly.com/blogs/documentation/for-diy-developers)) | Not published |
| GoodWe | GoodWe, after an NDA ([Solytic](https://kb.solytic.com/en/knowledge/set-up-api-access-goodwe-api)) | Not published |
| Energy CDR | An accredited provider, by contract | Set by the provider |

An ABN is free ([business.gov.au](https://business.gov.au/registrations/register-for-taxes/tax-registration-for-your-business)). GST registration is compulsory only from A$75,000 turnover a year.

## One-time setup (Windows PowerShell)

```powershell
uv sync
Copy-Item .env.example .env              # secrets: git-ignored
Copy-Item site.example.toml site.toml    # the home's details: git-ignored
notepad .env
notepad site.toml
```

`site.toml` holds what the owner and installer confirm at onboarding and the APIs do not return: quoted usable kWh, warranty terms, installer, roof tilt and direction, and which consents the owner gives.

Each platform then has two steps: `connect` (the owner signs in once) and `pull-live` (pull, model, export). The result is `data\live\demo.html`. Open it with `start data\live\demo.html`.

## Open-Meteo (weather reference)

- **Status:** works now, no account. Every `pull-live` run fetches it first, so a network problem shows up before any paid or quota-limited call.
- **What it gives:** hourly global tilted irradiance for the home's latitude, longitude, tilt and azimuth, summed to kWh/m² per day. That replaces the synthetic `raw.weather_daily` and drives expected generation. Source: [Historical Forecast API](https://open-meteo.com/en/docs/historical-forecast-api) (2022 onwards, up to today).
- **Limits:** 600 calls/min, 10,000/day on the free tier. One call per run.
- **Terms that matter:** the free API is for **non-commercial use only**. The cheapest commercial plan does not include the historical APIs; they need the Professional plan or higher ([pricing](https://open-meteo.com/en/pricing)). Attribution to Open-Meteo is required. Before charging customers, buy a plan or switch to BOM or satellite data.

## Enphase API v4

- **Status:** needs a free developer account. Battery telemetry may need a paid plan (see below).
- **Steps:**
  1. Register at [developer-v4.enphase.com](https://developer-v4.enphase.com) and create an application on the **Watt** plan.
  2. Copy the **API key**, **Client ID** and **Client Secret** into `.env`. Keep `ENPHASE_REDIRECT_URI` as Enphase's default page.
  3. Run `uv run --env-file .env sunledger connect enphase`. The owner signs in to Enlighten and approves. Paste the address (or code) shown back into the terminal. The command then lists the account's systems.
  4. Run `uv run --env-file .env sunledger pull-live --source enphase --site <system_id> --days 90`
- **Cost and limits:** Watt is free with 10 calls/min and 1,000 calls/month. Kilowatt costs USD 249/month for 50/min and 50,000/month ([plans](https://developer-v4.enphase.com/developer-plans)). A 90-day pull is about 17 calls, paced at one every 6.5 s.
- **Tokens:** the access token lasts 1 day and the refresh token 1 month ([quick start](https://developer-v4.enphase.com/docs/quickstart.html)). Pull at least monthly or reconnect.
- **Watch for:** Watt covers system details and site-level production and consumption. If Enphase refuses battery telemetry on your plan, the pull lands energy only, prints a warning, and the dashboard has no battery health.
- **Mapping:** energy and import/export arrays land unchanged. Battery telemetry comes back in 15-minute intervals; the adapter adds them into the two daily windows the models use (06:00 to 15:00 charging, 15:00 to 06:00 discharging). The original response is kept under `verbatim`.

## SolarEdge Monitoring API v2

- **Status:** needs a free developer account. V1 site API keys stopped working on 3 Nov 2026. SolarEdge left the Australian market in Nov 2026 (final deliveries 18 Dec 2026), with support through its international centre ([ESS News](https://www.ess-news.com/2026/11/09/solaredge-exits-australian-market/)); whether the API keeps serving Australian sites long term is unconfirmed.
- **Steps:**
  1. Sign in at [developer.solaredge.com](https://developer.solaredge.com) with the **homeowner's** mySolarEdge account, not an installer account.
  2. Create an app with service **Monitoring API**, access type **Site Access**, scopes `SITE_DATA` and `DEVICE_DATA`.
  3. The redirect URI must be HTTPS on a real hostname. Any page you control works, for example a GitHub Pages URL. After approval the browser lands there (a "page not found" is fine). Copy the full address from the address bar.
  4. Copy the Client ID and Client Secret into `.env`. SolarEdge shows the secret only once.
  5. Run `uv run --env-file .env sunledger connect solaredge`. The site ID is the number in the monitoring portal URL.
  6. Run `uv run --env-file .env sunledger pull-live --source solaredge --site <site_id> --days 30`
- **Cost and limits:** each call costs 1 credit. The free tier gives 2,000 credits a month at 10 calls a minute, as reported by integrators. The API docs say limits depend on the subscription tier. A pull costs 1 call, plus 2 per month of history, plus 1 per day of battery history: hourly battery data is limited to 24 hours per call and to the last 12 months. `--days 30` is about 35 credits and takes about 4 minutes; `--days 90` is about 100 credits and takes about 11 minutes.
- **Tokens:** refresh tokens rotate on every use and expire if unused; integrators report 14 to 30 days. Grants last up to 24 months.
- **Mapping:** V2 is not field-compatible with V1. The adapter reshapes the responses into the V1 shape the models read:
  - Daily site energy plus meter import, export and consumption become `energyDetails`.
  - Hourly battery charge, discharge, state of energy and remaining energy become the 06:00 and 15:00 samples. Charge counters are rebuilt from hourly energy. Pack capacity is remaining energy ÷ state of energy, skipped below 20% charge.
  - The original responses are kept under `verbatim`.
- **Docs:** [SolarEdge ONE for Developers](https://api-docs.solaredge.com/docs/developer-platform/xfdh5szlltdtn-welcome-to-solar-edge-one-for-developers), [Homeowner and Self-Access Guide](https://api-docs.solaredge.com/docs/developer-platform/df8kx5j4z9vi0-homeowner-and-self-access-guide), [V1 to V2 migration](https://api-docs.solaredge.com/docs/developer-platform/mxj41549n0nxk-migrating-from-v1-to-v2).

## Tesla Fleet API (Powerwall)

- **Status:** needs a developer account, a domain you control and billing set up. Plan on days, not hours.
- **Steps** ([setup guide](https://developer.tesla.com/docs/fleet-api/getting-started/what-is-fleet-api)):
  1. Request app access at [developer.tesla.com](https://developer.tesla.com) with business details and purpose. Add your redirect URI and request only the read scope `energy_device_data`.
  2. Generate a key pair (`openssl ecparam -name prime256v1 -genkey -noout -out private-key.pem`). Host the public key at `https://<your-domain>/.well-known/appspecific/com.tesla.3p.public-key.pem`. Never host the private key.
  3. Get a partner token and call the register endpoint once for the North America / Asia-Pacific region. Australia uses `fleet-api.prd.na.vn.cloud.tesla.com` ([base URLs](https://developer.tesla.com/docs/fleet-api/getting-started/base-urls)).
  4. Raise the account's billing limit. **It starts at 0**, so calls fail until you raise it ([billing and limits](https://developer.tesla.com/docs/fleet-api/billing-and-limits)).
  5. Run `uv run --env-file .env sunledger connect tesla`. It lists the products; use the `energy_site_id`.
  6. Run `uv run --env-file .env sunledger pull-live --source tesla --site <energy_site_id> --days 31`
- **Cost and limits:** pay per use, with a USD 10 monthly discount for small developers. Energy data is reportedly capped at 1 request per site per 5 minutes; the cap is not on Tesla's current billing and limits page. Calls are paced at 300 s by default (`TESLA_MIN_INTERVAL_S`), so `--days 31` (about 4 calls) takes about 15 minutes.
- **Tokens:** refresh tokens are single-use and expire after 3 months ([third-party tokens](https://developer.tesla.com/docs/fleet-api/authentication/third-party-tokens)). The new one is saved on every refresh.
- **Battery health needs polling:** `live_status` is a snapshot with no history. Each run archives one capture, and archived captures are kept between runs. Capacity comes from captures taken at about 06:00 and 15:00, so schedule `pull-live --source tesla --days 2` at those times in Windows Task Scheduler.
- **Terms:** the Fleet API Agreement §5.6.7 bars making user data available to third parties. Keep raw payloads internal and share only owner-directed derived outputs.

## SMA

- **Status:** needs SMA onboarding. SMA API Developer Support issues the client credentials; it is not self-serve ([FAQ](https://developer.sma.de/faq)). SMA left the Australian home market in 2026, so this matters only for existing systems.
- **What is built:** the OAuth code flow ([access control](https://developer.sma.de/api-access-control): `auth.smaapis.de`, with `offline_access` for a lasting refresh token) and paced transport.
- **Not yet verified:** the measurement-set paths (`EnergyBalance`, `BatterySoc`, period `Month`, `Date=YYYY-MM`) follow the synthetic model and were not checked against SMA's Swagger. `EnergyBalance` with `pvGeneration` and `gridFeedIn` is confirmed by a public example; `BatterySoc` is not. Test in the [sandbox](https://sandbox.smaapis.de/monitoring/index.html) first and adjust `SmaAdapter.plan` and the `stg_sma__*` models.
- **Owner side:** the owner needs the "system-owner" flag in Sunny Portal (or the owner role in ennexOS).
- **Limits:** a per-credential limit over 5-minute windows. A 429 comes without `Retry-After`, so the client backs off on its own.
- **Commands:** `uv run --env-file .env sunledger connect sma`, then `pull-live --source sma --site <plantId>`.

## Energy Consumer Data Right (smart meter)

- **Status:** needs accreditation. SunLedger cannot call retailers or AEMO directly. You need a CDR representative arrangement with an unrestricted accredited person, or a CDR provider that runs consent and the mutual-TLS connection ([accreditation guidelines](https://cdr.gov.au/sites/default/files/2024-08/CDR-accreditation-guidelines-version-5-published-8-August-2024.pdf)).
- **What is built:** a client for the CDS **Get Usage For Service Point** call. It sends the bearer token, `x-v` and `x-fapi-interaction-id` headers, uses an optional mutual-TLS client certificate, and follows `meta.totalPages`. Responses land unchanged.
- **Setup:** put the provider's details in `.env` (`CDR_BASE_URL`, `CDR_ACCESS_TOKEN`, certificate paths). Then add `--cdr <servicePointId>` to any `pull-live` command.
- **Terms:** use CDR data only for the purpose the owner consented to, and delete it when consent ends. A consent lasts at most 12 months ([CDR rule 4.12](https://cx.dsb.gov.au/overview/cx-checklist/cx-guidelines/01-amending-data-and-duration-3)). Energy CDR covers the eastern market only, not WA or NT.
- **What it can and cannot give:** meter, tariff and DER Register data. The DER endpoint (`/secondary/energy/electricity/servicepoints/{servicePointId}/der`) lists the registered battery's manufacturer, model and nominal storage capacity in kVAh, as entered by the installer ([CDS schema](https://consumerdatastandardsaustralia.github.io/standards-archives/standards-1.35.0/includes/swagger/cds_energy_sdh.yaml)); it defaults to 0 when unknown. There is no battery charge or health data, so the CDR is a cross-check, never a stand-in for a battery connection. The client does not call the DER endpoint yet.
- **Without the CDR:** retailers with fewer than 10,000 small customers need not offer CDR data ([CDR energy](https://cdr.gov.au/rollout/cdr-energy-sector)). In those cases, or for a one-off dispute, the owner can request up to two years of interval data as a file from the retailer or network, or sign a form letting SunLedger request it ([Ausgrid example](https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data)). There is no loader for these files yet.

## Rules that apply to every source

- **Consent is not a resale right.** Owner consent lets SunLedger produce outputs for that owner. It does not permit selling or sharing raw data; platform terms restrict onward sharing.
- **API data stays out of the owned dataset.** Keep it only as long as each maker's terms allow, delete it when a connection or agreement ends where the terms require it, and never include it in de-identified products.
- **Read-only scopes only.** SunLedger never requests control scopes.
- **Real data stays local.** Tokens are in `data\tokens`; the live database and demo are in `data\live`. Both folders are git-ignored. Do not publish `data\live\demo.html`: it contains the owner's real data.
- **Known UI gap:** the demo page copy still describes the data as synthetic. The export sets `meta.synthetic` to `false` for live builds so the page can switch its wording.

## Re-running the models or export on live data

```powershell
$env:SUNLEDGER_LIVE = "1"
uv run sunledger models
uv run sunledger export-demo
Remove-Item Env:SUNLEDGER_LIVE    # back to the synthetic demo
```
