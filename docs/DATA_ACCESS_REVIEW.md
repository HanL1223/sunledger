# SunLedger data access review

**Can SunLedger actually get the battery data it needs in Australia?** This review checks the plan against public sources, checked 21 and 22 December 2026. It is written for a founder or investor and says plainly where the plan is weak. Items marked **(unverified)** could not be confirmed from a primary source.

> **Update, 23 Dec 2026.** The first check no longer waits on any access in this review. An owner can discharge the battery to the grid after dark and give SunLedger their own smart meter file, which measures the battery without a maker's API or a new device. That file, given with consent, is the main source; makers' APIs only start and support, and their data is never sold. The SunLedger meter and any prices below are later ideas, not the current plan. The current plan for owned data is the [data plan](DATA_PLAN.md).

**Contents:** [Summary](#1-summary) · [Who holds the data](#2-who-holds-the-data) · [Brand coverage](#3-brand-coverage) · [Regulated routes](#4-regulated-and-meter-routes) · [Access strategy](#5-access-strategy-ranked) · [Owned data](#6-data-strategy-from-borrowed-to-owned-data) · [Edge cases](#7-edge-cases) · [Open questions](#8-open-questions-for-installer-and-oem-calls) · [Sources](#9-sources)

---

## 1. Summary

**The challenge.** "The data is held by the power company and there is no open API. Does our API list support the project? Is it feasible? Have we covered every data access issue and edge case?"

**Short answer: partly right, partly wrong.**

- **Wrong about who holds battery data.** A home battery's own data (charge level, charge and discharge, faults, sometimes capacity) goes from the battery to its **manufacturer's cloud**, not only to the power company (a VPP operator also gets a copy for the batteries it runs). Most of the leading brands, including Sigenergy, Sungrow and Alpha ESS, have an official API; so do Fox ESS and Tesla. GoodWe opens its API after a non-disclosure agreement.
- **Right that it is not "open".** No brand offers a simple, standard, self-serve API. Each one is different, most need an approval step, data comes in 5-minute steps at best, the terms for a business like SunLedger are mostly unpublished, and only a few report battery health directly.
- **Right about meter data.** The power company (retailer), the metering provider and AEMO hold the smart-meter data. Owners can download their own interval data, or authorise someone to request it, from the retailer or network (for example [Ausgrid][ausgrid-md]: up to two years, within 10 business days). For automated, ongoing access SunLedger needs the Consumer Data Right (CDR), which needs an accredited partner, covers only the eastern market (not WA or NT), lasts at most 12 months per consent, and does not cover retailers with fewer than 10,000 customers unless they opt in. Neither route **contains the battery's own data**, so neither can replace a battery connection for daily health tracking. A forced night discharge is the exception: with no solar, the meter's export is the battery's output.
- **Partly right about control.** When a battery joins a virtual power plant (VPP), the retailer or VPP operator controls it. That is a minority of batteries: about 24% by the ACCC's estimate, and 4 to 10% in a household survey. The data usually still sits in the manufacturer's cloud, but settings can be locked and dispatch changes how the battery cycles.
- **Missed: the installer is often the real gatekeeper.** Installers commission the system, often create the monitoring account, and keep remote access. On some platforms (for example Huawei) only the installer's company account can create API access.
- **Missed: the market moved.** SolarEdge and SMA left the Australian home market in 2026, and Sonnen Australia went into administration in October 2026. Of the four battery platforms SunLedger has built, two (SolarEdge and SMA) have left, and a third (Enphase) has a small battery share **(unverified)**. Only Tesla is a large brand, and its share is falling.

**Verdict: feasible with changes.** The core check (does the battery hold the usable kWh on the quote?) can be done for most new installs, but not through the "any owner connects any brand alone" route the plan assumed. It works if SunLedger connects through installers at handover, builds the top brands first, and runs a defined capacity test at handover instead of relying only on estimates.

**Strategy change: borrow data first, then own it** ([section 6](#6-data-strategy-from-borrowed-to-owned-data)). API data is borrowed: makers control access, and Tesla's terms require deleting stored content when the agreement ends. A dataset built only on APIs cannot be the asset SunLedger sells. So APIs bootstrap the product and cover existing systems, and for new installs SunLedger collects its own data: an off-the-shelf meter fitted by the installer's electrician during the install, a handover capacity test measured by that meter, a handover record with photos, and the outcomes of claims. This costs roughly A$250–600 per install (estimate), which the installer must pay for the model to work. It is untested, and consumer energy hardware has a poor record (Sense and Solar Analytics both moved away from it), so the pilot has kill criteria.

**Decisions this implies**

1. **Onboard through the installer at handover.** The installer has the account and the relationship, and its electrician fits the SunLedger meter. The owner still gives consent (recorded by SunLedger) and still pays nothing. Owner self-sign-in stays as a route for existing systems.
2. **Build the brands people are buying.** In week one, apply to Sigenergy and Sungrow and start GoodWe's NDA. Sigenergy (~25% of 2025 installs) and GoodWe (23% in Q2 2026, joint No.1 with Sigenergy) are the two leaders; Sungrow had 17.1% in March 2025. These figures come from different periods, so they cannot simply be added. Then Fox ESS and Alpha ESS. Keep Tesla and Enphase (already built). Stop new work on SolarEdge and SMA.
3. **Make the handover check a defined test, measured by SunLedger.** At commissioning, the installer charges the battery full and SunLedger's own meter records a full discharge with no solar. Battery-reported capacity from the API is a cross-check; the passive estimate covers systems without a meter and is labelled as an estimate.
4. **Use the CDR as a cross-check only, and later.** It can confirm exports and the registered battery model, never battery health. Defer it until installers are paying, because it needs an accredited partner.
5. **Get written API terms before charging anyone.** Every brand's terms on commercial use, storing data, model training and producing reports for the owner must be confirmed in writing. Budget for approval delays and per-call costs.
6. **Never sell raw data; sell what is built from owned data.** Evidence packs and certificates at the owner's direction, installer tools, and later de-identified benchmarks and indices from SunLedger's own measurements. API and CDR data never go into a dataset or de-identified product; reports for a consenting site may use API readings where the maker's terms allow.

**Reachable share of new installs.** Most new installs are on a brand with an official API route SunLedger can apply for: Sigenergy, GoodWe (after an NDA), Sungrow, Alpha ESS, Fox ESS and Tesla. The share figures mix periods and metrics (see [section 3](#3-brand-coverage)), so no precise total can be given. Through the cloud, health or capacity is reported by Sungrow (some models), Tesla, SolarEdge and, for capacity only, Alpha ESS. Sigenergy reports health over a local connection the installer must enable. No reliable share of installs can be given. For the rest, SunLedger depends on its own estimate or the handover test.

**Largest single risk.** It is not confirmed that Sigenergy's developer app can onboard other people's systems for a commercial service; the community notes found may describe owners accessing their own systems. If it cannot, the No.1 brand is reachable only through local hardware or a partner deal. This is the first question for Sigenergy. For new installs the SunLedger meter reduces this risk, because it works on any brand. The largest risk for the owned-data route is different: whether installers will fit the meter and pay for it.

## 2. Who holds the data

```mermaid
flowchart LR
  BAT["Battery and inverter<br/>at the home"]
  MTR["Smart meter<br/>at the switchboard"]
  OEM["Manufacturer cloud<br/>charge level, flows, faults,<br/>sometimes capacity or health"]
  INST["Installer portal<br/>often holds the account"]
  VPP["Retailer or VPP operator<br/>controls enrolled batteries"]
  METER["Metering provider, AEMO, retailer<br/>import and export only"]
  REG["AEMO DER Register<br/>model and nominal capacity,<br/>entered by the installer"]
  DNSP["Network company<br/>export limits"]
  SL["SunLedger<br/>read-only"]
  BAT -- "Wi-Fi telemetry" --> OEM
  BAT -. "local network, if enabled" .-> SL
  INST --- OEM
  OEM -- "control, for VPP homes" --- VPP
  DNSP -- "export signals" --> OEM
  OEM == "official API, after approval" ==> SL
  MTR -- "interval reads, next day" --> METER
  METER -- "CDR, accredited partner only" --> SL
  REG -- "CDR, via the retailer" --> SL
```

Solid thick line: SunLedger's main route. Dotted line: possible but needs hardware on site.

| Who holds it | What they hold | What they cannot see | Can SunLedger get it? |
|---|---|---|---|
| **Manufacturer cloud** (Sigenergy, Sungrow, Tesla and others) | Charge level, charge and discharge, solar, grid flows, faults; some brands also report capacity or state of health | The quote; install workmanship; anything while the battery is offline | **Yes, the main route.** Through each brand's API after approval, with the owner's or installer's authorisation |
| **The device itself** (local network) | Everything the battery management system knows, often including state of health (Sigenergy publishes it over Modbus) | Long history | Only with a device on site, and the installer must switch local access on. Tesla removed local access on the home Wi-Fi for Powerwall 3 |
| **Installer portal** | The same data as the manufacturer cloud, for the installer's whole fleet; often the account itself | Other installers' sites | Yes, if the installer agrees. This is the practical route at handover |
| **Retailer or VPP operator** | Bills, tariffs, meter data; for VPP homes, control of the battery and its own copy of the data | Batteries not in its VPP | Meter data through the CDR, or as a file the owner requests. No VPP was found that offers battery data to third parties |
| **Metering provider and AEMO** | Half-hourly or 5-minute import and export at the meter; meter details | Anything behind the meter: battery, solar and household use are mixed together | Automated: through the CDR (AEMO is a "secondary" data holder, requested through the retailer). One-off: the owner, or someone they authorise, requests a file from the retailer or network |
| **AEMO DER Register** | Battery make, model, nominal storage capacity (in kVAh) and commissioning date, entered by the installer | Real performance | Through the CDR's DER endpoint. Data quality is a known problem; capacity defaults to 0 if unknown |
| **Network company (DNSP)** | Connection approval, dynamic export limits (CSIP-AUS), power quality; also supplies the owner's interval meter data on request | Battery internals | Meter data as a file, with the owner's signed consent ([Ausgrid][ausgrid-md]). Nothing else |
| **Clean Energy Regulator** | Rebate claims: product, capacity, installer | Performance | No per-site access for third parties was found; only aggregate reports |
| **Owner** | Quote, invoice, warranty, install date | Live data, unless they have the app | Yes, at onboarding |

## 3. Brand coverage

Market share is for new home battery installs. SunWiz's full report is paid, so the figures come from press coverage and company releases, and they mix periods and metrics. Treat them as rough and do not add them up.

| Brand | Est. share of new installs | Access route | Capacity or health exposed? | Terms | Status for SunLedger |
|---|---|---|---|---|---|
| **Sigenergy** | ~25% in 2025, No.1 ([RenewEconomy, Jan 2026][re-sig]); joint No.1 with GoodWe in Q2 2026 ([GoodWe release][goodwe-q2]) | Developer portal: sign in, create an app, wait for review ("a few days" reported); the owner then authorises ("onboard") each system. **Not confirmed** that an app can onboard other people's systems for a commercial service; the notes found may describe owners' self-access. One call per endpoint every 5 minutes. Local Modbus TCP if the installer enables it ([sigen-mcp notes][sig-mcp], [Modbus integration][sig-modbus]) | Cloud: charge level and rated capacity; state of health not seen in the cloud **(unverified)**. Local Modbus: state of health | Not published. Warning: the app's "use in VPP dispatch" setting can lock the battery's mode | **First priority.** Apply now. Confirm third-party onboarding (the largest single risk), health fields and commercial terms |
| **Sungrow** | 17.1% in Mar 2025 (one month); No.1 in 2024 ([One Step Off The Grid, Apr 2025][osotg]) | iSolarCloud developer portal: app key and secret, third-party app enabled in the console; 5-minute data; timestamps in local device time ([vendor API notes][zen], [SmartgridOne guide][eniris]) | State of health reported for its SBR battery in a community integration, Jul 2026 **(unverified with Sungrow)** | Not published | **First priority** |
| **Alpha ESS** | 15.2% in Mar 2025 (one month) ([One Step Off The Grid][osotg]) | Free developer registration; systems bound by serial number, not owner sign-in ([alphaess-openAPI][aess-gh]) | Reports battery capacity in kWh ([integration][aess-ha]); state of health not confirmed. Check whether the capacity is nameplate or measured | Not reviewed | Second wave |
| **Fox ESS** | ~10% by end of 2025 ([RenewEconomy, Jul 2026][re-2025]) | The owner generates an API key in Fox ESS Cloud and gives it to the app ([guide][fox]) | Battery status; health **(unverified)** | Not reviewed; limits unpublished | Second wave. Owner key-pasting is high friction; ask Fox ESS for a partner route |
| **GoodWe** | 23% in Q2 2026, joint No.1 with Sigenergy ([GoodWe release citing SunWiz, 31 Jul 2026][goodwe-q2]; the release does not say whether this counts inverters or batteries) | SEMS API switched on per account after an NDA; logs in with the SEMS username and password; 3,600 calls an hour ([Solytic guide][gw-solytic]) | **(unverified)** | NDA | **First priority:** start the NDA in week one. Do not store owner passwords; ask for a partner or token route |
| **Tesla** | Falling; fourth in Mar 2025; no recent figure **(unverified)** | Fleet API: partner registration, owner sign-in (OAuth), pay per use, billing limit starts at 0. Powerwall 3 local access removed on home Wi-Fi (reported Sep 2026) ([Tesla docs][tesla], [HA thread][pw3]) | Pack energy (`total_pack_energy`) | §5.6.7 limits onward sharing. Tesla cut off a large third-party app's energy access for about 36 hours in Apr 2026 ([Teslemetry][teslemetry]) | **Built.** Keep |
| **BYD** | Falling ([RenewEconomy, Jul 2026][re-2025]) | Usually paired with another brand's inverter; data comes through that inverter's cloud | Depends on the inverter | n/a | Covered through the inverter brand |
| **Huawei** | Small **(unverified)** | FusionSolar northbound API, created only by a company administrator (the installer), strict call limits ([Solytic guide][hw]) | **(unverified)** | Not reviewed | Installer-led only |
| **Enphase** | Small battery share **(unverified)** | Self-serve developer portal, owner sign-in; free plan 1,000 calls a month ([plans][en-plans]) | Battery data may need a paid plan | Published plans | **Built.** Low priority |
| **SolarEdge** | Small; **left Australia** Nov 2026 (final deliveries 18 Dec 2026) ([ESS News][se-exit]) | Monitoring API v2, owner sign-in; V1 retired 3 Nov 2026 | Pack capacity, from remaining energy ÷ state of energy | Credits per call | **Built.** Existing systems only; watch for API changes |
| **SMA** | Small; **left the Australian home market** in 2026 ([ESS News][se-exit], [SolarQuotes][sma-exit]) | OAuth, but SMA support must issue credentials | **(unverified)** | Not reviewed | Partly built. Stop new work |
| **Fronius** (inverter, often with BYD) | Inverter brand | Solar.web Query API by contract and paid data packages; documented local API on the home network ([Fronius][fronius]) | Battery charge level through the inverter | Contract | Later |
| **SolaX, Growatt, Deye/Sunsynk** | Small each **(unverified)** | SolaX: owner token. Deye/Sunsynk via Solarman: API ID by support ticket, paid above a free quota ([Solarman FAQ][solarman]). Growatt: available through the Enode aggregator in Australia | Mostly charge level only | Varies | Later, possibly through an aggregator |
| **Sonnen** | Small installed base | Sonnen Australia in administration since 20 Oct 2026; future of its app unclear ([Energy Matters][sonnen]) | n/a | n/a | Treat as a stranded-cloud case |

**Aggregators do not solve this yet.** Enode, which sells one API across many brands, lists only Sungrow, Huawei and Growatt home batteries for Australia; Tesla, SolarEdge, Enphase and GoodWe are listed for Europe or the US only ([Enode brands][enode], checked 22 Dec 2026). Amber, which has worked on this for years, says integrations often need the manufacturer's direct help and can stretch from one month to four ([Amber, Oct 2025][amber]).

## 4. Regulated and meter routes

| Route | What it gives | Limits | Use for SunLedger |
|---|---|---|---|
| **Energy CDR** (live since Nov 2022) | Retailer: account, billing, tariffs. AEMO (secondary holder): interval meter data, meter details and DER Register data, including the battery's nominal storage capacity ([CDR energy][cdr-energy], [CDS DER schema][cds-der]) | Needs accreditation or a representative arrangement with an accredited partner; consent lasts at most 12 months ([CDR rule 4.12][cdr-12m]); eastern market only, not WA or NT ([InnovationAus][cdr-nem]); retailers with fewer than 10,000 small customers need not take part ([CDR energy][cdr-energy]); no battery telemetry; partner costs not published | Cross-check exports and the registered model. **Not** a fallback for battery health |
| **Owner's meter data file** | Up to two years of interval data, as a file, from the retailer or network; the owner can authorise a third party with a signed form ([Ausgrid][ausgrid-md]) | One-off, not automated; about 10 business days; fees may apply for repeat requests | A free way to cross-check exports in a dispute, without accreditation |
| **Real-time smart-meter data** (AEMC final rule, Dec 2025) | Real-time meter data for the customer, free; accredited third parties with consent | New meters from 30 Nov 2028 only; third parties must be accredited ([AEMC][aemc-rtd]) | A future cross-check. Still no battery data |
| **Smart meters everywhere by 2030** (AEMC, Nov 2024) | Universal smart meters; better power-quality data for networks ([AEMC][aemc-sm]) | Power-quality data goes to networks, not to customers' apps | None directly |
| **Flexible trading** (from 1 Nov 2026) | A second meter behind the main one, so a battery can be settled separately ([Energy Innovation Toolkit][flex]) | Set up by the retailer; suits AC-coupled batteries only | Possible future source if a retailer partner meters batteries separately |
| **Dynamic exports (CSIP-AUS)** | Network sends export limits to the inverter, via the manufacturer cloud or a gateway ([SolarQuotes][csip]) | Data flows between the network and the device; no third-party access route found | None |
| **AEMO CER Data Exchange** | Organisation-to-organisation exchange for device standing data and export limits | Project concluded 16 October 2026; detailed design and build not yet done; no launch date; no device telemetry in the use cases ([AEMO][cdx]) | Watch only |
| **National CER Roadmap, data sharing (M.2)** | Proposes standard data models and APIs, interoperability and better registry data ([Australian Energy Council][aec]) | No dates or binding rules yet | Watch; supports the case for open access |

## 5. Access strategy, ranked

This ranking reflects the owned-data strategy in [section 6](#6-data-strategy-from-borrowed-to-owned-data): manufacturer APIs bootstrap the product, and SunLedger's own measurements become the default for new installs.

| Rank | Route | Rely on it for | Why |
|---|---|---|---|
| 1 | **SunLedger monitor and handover test**, fitted by the installer's electrician at handover (planned) | Every new install with a partner installer, from the pilot | SunLedger's own measurement, under its own terms. Works on any brand. A current-clamp meter cannot read charge level or separate a DC-coupled battery from solar during the day, so the test runs with no solar (see section 6) |
| 2 | **Installer-led connection at handover**, through the manufacturer's official API | Bootstrap: charge level, faults and the maker's own capacity figure on supported brands | The installer has the account and is on site. The owner's consent is recorded by SunLedger. Terms limit what SunLedger may keep, so it is a supporting source, not the asset |
| 3 | **Owner self-sign-in** where the brand supports it (Tesla, Enphase, SolarEdge; Sigenergy's owner authorisation) | Existing systems and owners who come direct | Works without the installer, which matters when the installer is the party at fault |
| 4 | **Local read of the inverter** (Modbus TCP or local API), through the monitor's gateway | Charge level and, on some brands, state of health, without the cloud | Sigenergy and Alpha ESS publish state of health locally (community sources). Needs the installer to enable it, varies by firmware, and Tesla removed it from the home Wi-Fi. Added brand by brand once the maker agrees in writing |
| 5 | **Passive capacity estimate** (already built) | Health over time between tests | Labelled as an estimate; accuracy (about ±3 points) not yet tested. The handover test gives it a measured starting point |
| 6 | **Owner's meter data file** (retailer or network, on request) | Cross-check in a dispute | Free and needs no accreditation, but one-off and slow. Cannot see the battery |
| 7 | **CDR meter and DER Register data** | Automated cross-check | Cannot see the battery. Add once installers pay. Kept out of the owned dataset (CDR rules follow the data) |

**What changes in the product**

- **Onboarding:** "the owner connects for free" becomes "the installer fits the SunLedger monitor and runs the handover test, and the owner consents for free". Existing systems connect through the maker's API, by the owner or the installer.
- **Integration order:** Sigenergy, GoodWe (NDA started in week one) and Sungrow, then Fox ESS and Alpha ESS. Tesla and Enphase stay. SolarEdge and SMA stay for existing systems only.
- **Handover check:** a short test protocol for installers, measured by SunLedger's own meter.
- **Meter data:** described as a cross-check, never as a fallback for battery data. Owner-requested files cover disputes until a CDR partner is in place.
- **Security:** never store owner passwords. Where a brand only offers password login (GoodWe, Sigenergy's end-user API), ask for a token or partner route first.

**Where the plan is still weak**

- **Installer conflict of interest.** SunLedger routes handover shortfalls to the installer, yet relies on the installer to connect. Some installers will not want that. Mitigation: the owner holds the consent, the handover record cannot be deleted by the installer, and the owner can connect directly. Whether installers accept this is the biggest open question.
- **Battery health is not exposed by most brands.** Without the handover test, most verdicts rest on SunLedger's estimate. Existing installs (no monitor) stay in this position.
- **Sigenergy third-party onboarding is unconfirmed.** This is the largest single feasibility risk: if its developer app only covers an owner's own systems, the No.1 brand needs a partner deal or local hardware.
- **Terms are unknown.** No brand's terms for a business like SunLedger were found in public. One refusal from Sigenergy, GoodWe or Sungrow would remove a large share of the market.
- **Shrinking rebate.** On 11 December 2026 the government announced smaller rebates from March 2027 and an earlier end on 31 December 2029, subject to regulations ([CER][cer-dec]). Fewer new installs means a smaller handover market.

## 6. Data strategy: from borrowed to owned data

**Design goal.** APIs help to start and support the product. The data SunLedger builds its business on should be its own.

**Why.** Data read through a manufacturer's API is borrowed. The maker can change the API, throttle it or cut it off (Tesla did this to a large third-party app in April 2026), and its terms decide what SunLedger may keep. Tesla's agreement requires a partner to delete all cached or stored content when the agreement ends (§10.3.6), bars using previously collected personal data for a wider purpose (§9.3.7) and bars products that compete with "any actual or anticipated service of Tesla" (§5.6.21) ([Tesla][tesla-agreement]). Enphase's public API licence (dated 2014; the current v4 terms were not checked) bars commercially exploiting the API ([Enphase][en-licence]). No brand's terms say SunLedger may train models on API data or sell products built from it. A dataset built only on APIs could be taken away, and it would be the same data the maker already has.

**Why it is hard.** Owned data needs hardware in the home, and consumer energy hardware has a poor record. Sense (US) stopped selling its home monitor because up-front cost and complex installation limited adoption ([Latitude Media, Nov 2025][sense]). Solar Analytics stopped commissioning new Wattwatchers sites from 1 July 2026 and moved to inverter-integrated monitoring and its owner's own device ([pricing][sa]). Wattwatchers' ARENA project deployed over 5,000 monitors and found that people will share anonymised data for free services, but that the value of the data "is not widely understood" by buyers ([ARENA, 2023][ww-arena]). So SunLedger should not sell a gadget to owners. It should piggyback on the one moment an electrician is already in the switchboard: the battery install.

### What SunLedger collects itself

| Data | How it is collected | What it adds |
|---|---|---|
| **Measured energy in and out** | An off-the-shelf, RCM-marked DIN-rail meter with current clamps on the battery or inverter circuit and the grid connection, fitted by the installer's licensed electrician during the install. Minute-level data over the owner's Wi-Fi (4G where Wi-Fi is weak) | SunLedger's own measurement on any brand, with no 5-minute API limit and no maker terms on the data |
| **Handover capacity test** | At commissioning: record the reserve and charge settings, charge to full, then discharge with no solar (overnight) until the battery stops, measured by SunLedger's meter. The installer sets the temporary mode in the maker's app; SunLedger never writes to the battery | A measured usable kWh at handover, first-party evidence for the shortfall check and the starting point of every health trend |
| **Handover record** | The installer enters it in SunLedger's app: quote (usable kWh, price), serial numbers, settings, firmware, and photos of labels, isolators, safety switches (RCDs) and the switchboard, with a short checklist. The owner confirms | Covers what telemetry cannot see. It is a record of what was photographed, **not** a compliance inspection |
| **Local inverter reads** (later, brand by brand) | A small gateway reads the inverter over Modbus TCP or a local API, read-only. Community sources show charge level and state of health on Sigenergy ([local Modbus][sig-modbus]) and Alpha ESS ([local Modbus][aess-modbus]), charge level and power on Sungrow ([evcc][sg-local]), local access on GoodWe ([Home Assistant][gw-local]) and on Fox ESS through an RS485 adapter ([foxess_modbus][fox-local]). Tesla removed local access on the home Wi-Fi for Powerwall 3 in September 2026 ([HA thread][pw3]) | The battery's own state of health without the cloud. Needs the installer to enable it, and the maker's written agreement first |
| **Outcomes** | When an owner sends an evidence pack, SunLedger asks what happened: claim made, installer or maker response, repair, replacement, refund or nothing, and how long it took. Installers record the fix in their triage view | The labels that make a degradation or failure model worth something. No public dataset of Australian home-battery warranty outcomes was found |

**Two limits to state plainly.**

- **A current clamp sees AC power, not the battery itself.** On an AC-coupled battery (one with its own inverter) a clamp on the battery circuit measures it directly. On a DC-coupled hybrid (common with Sigenergy, Fox ESS and GoodWe) the inverter output mixes solar and battery, so the test must run with no solar, and the result is the energy delivered at the AC side, after inverter losses. Each verdict must state where it was measured and compare like with like: if the maker quotes DC usable kWh, allow for inverter efficiency, with a tolerance fixed before the pilot.
- **No standard test exists to copy.** The CER defines usable capacity as "the amount of energy that can be discharged" but does not require an on-site test ([CER][cer-bat]). The Clean Energy Council's commissioning checklist only asks the installer to confirm the battery charges and discharges ([CEC checklist][cec-check]). SunLedger has to write the protocol and test it with installers.

### Phases

```mermaid
flowchart LR
  API["Maker APIs<br/>bootstrap and existing installs"] -.-> REC
  KIT["Installer fits SunLedger monitor<br/>and runs the handover test"] --> REC["Owned record per home<br/>measured kWh, settings, photos"]
  REC --> OUT["Owners and installers log<br/>claims and outcomes"]
  OUT --> DS["Labelled dataset<br/>fade and faults by brand, age, climate"]
  DS --> PROD["Better checks, de-identified benchmarks,<br/>risk scores with owner consent"]
  PROD --> WIN["Installers win jobs<br/>with proven handovers"]
  WIN --> KIT
```

Dotted line: borrowed data, used to bootstrap and for systems without a monitor.

| Phase | Timing (estimate) | Main data source | What it is for | Move on when |
|---|---|---|---|---|
| **0. Borrow to bootstrap** | Now to pilot start | Maker APIs (Tesla and Enphase built; Sigenergy, Sungrow and GoodWe applied for), owner meter files, synthetic data | Build and calibrate the capacity estimate and pipeline, show value to installers, write the test protocol | Live data from 2 platforms; protocol written; meter chosen and its RCM status confirmed |
| **1. Own the handover** | Pilot, 12 weeks from the first fitted monitor | SunLedger monitor, handover test and handover record on the pilot installer's new jobs; APIs where approved | First-party handover verdicts; prove installers will fit it | Kill criteria below are passed |
| **2. Own the outcomes** | First 6–18 months | Monitored sites plus outcome logging; optional yearly re-test | Labelled data: which shortfalls and faults led to claims, and what fixed them | Enough sites per brand and age for cohorts (k ≥ 10) |
| **3. Sell products from owned data** | After roughly 1,000 monitored sites (assumption) | The owned dataset; APIs only as a cross-check | De-identified benchmarks and indices, risk scores and certificates at the owner's direction | A buyer pays for one data product |

APIs do not go away: existing systems (most of today's installed base) can only be reached through them, and the maker's own figures are a useful cross-check. They stop being the asset.

### Costs (estimates, to test in the pilot)

| Item | Estimate | Basis |
|---|---|---|
| Meter | A$150–500 | Multi-circuit current-clamp monitors ([Energy Matters, Nov 2026][em-monitors]); Shelly Pro 3EM A$192.99 retail ([OzSmartThings][shelly], RCM status not shown) |
| Fitting | Extra 20–40 minutes of the electrician's time during the install **(assumption)**; A$150–300 as a separate visit ([Energy Matters][em-monitors]) | Fitting at handover avoids a second visit |
| Handover test | About 15 minutes of installer time to start; runs unattended for several hours **(assumption)**. A 15 kWh battery discharging at 5 kW takes about 3 hours | Discharge rate is capped by the battery, the home's load and the site's export limit |
| Gateway for local reads (Phase 1b) | Not costed **(unverified)** | Only where a brand allows local reads |
| Connectivity | Owner's Wi-Fi by default; 4G adds a SIM fee **(unverified)** | Wi-Fi dropouts are a known problem for monitoring services |
| All-in per new install | About A$250–600 one-off **(estimate)** | Roughly 2–6% of a A$10,000 battery job (our assumption on job size) |

**Who pays for the hardware.** At A$1–3 per site per month, SunLedger cannot fund a A$300 kit itself: payback would take 8 to 25 years. So the installer buys the kit at cost as a line item on the job (it protects them in disputes and can be passed to the owner), plus a one-off handover fee and the monthly fleet subscription. SunLedger funds the first pilot kits only (about 50 sites, A$12,500–30,000, estimate), so the pilot tests a written commitment to pay for later kits. Whether installers accept this is the main thing the pilot tests.

**Electrical and product rules.** Fitting a meter in a switchboard is electrical work for a licensed electrician under AS/NZS 3000. In Victoria, installing meters and current transformers is non-prescribed work that needs a Certificate of Electrical Safety within a month ([Energy Safe Victoria][esv]); other states have their own rules. A mains-powered device sold in Australia must carry the RCM, and its "responsible supplier" must register on the EESS database and hold compliance evidence ([EESS][eess]). Buying a device that is already RCM-marked keeps SunLedger out of that role; a SunLedger-branded device would put it in. **Warranty:** no maker reviewed says that a meter or read-only connection voids the warranty, but Fox ESS excludes damage caused by components outside its product and parts it did not supply ([Fox ESS warranty, Apr 2026][fox-warranty]). Current clamps do not touch the inverter. Connect to an inverter's communication port only after the maker agrees in writing.

### What SunLedger controls, and what it may sell

Australian law does not treat data as property, so "our own data" means data SunLedger collects with its own device, under its own terms and the owner's consent. The owner can still revoke consent and have their site's data deleted.

| Data | May SunLedger keep it? | May SunLedger sell it? |
|---|---|---|
| **Site-level monitor data, handover records, outcomes** | Yes, while the owner consents | **No raw sale.** It is likely personal information when tied to a home ([KWM, 2024][kwm]). Shared only at the owner's direction: an evidence pack, a certificate to a named recipient, the installer of record |
| **De-identified aggregates**: degradation curves by brand, model, age and climate; handover shortfall rates; benchmarks | Yes | **Yes**, from sites that opted in to benchmarks, after a de-identification check (no reasonable likelihood of re-identification, the "motivated intruder" test, controls on who receives it) ([OAIC][oaic-deid]), in groups of 10 or more, with contracts that ban re-identification (as in the OAIC's I-MED inquiry, [Jul 2025][oaic-imed]) |
| **Per-site risk score or certificate** for an insurer or lender | Yes | **Yes, at the owner's direction**, per certificate. If it feeds a decision that significantly affects the owner (a loan, a premium), the automated-decision disclosure that applies from 10 December 2026 is relevant; SunLedger's privacy policy should explain the score ([OAIC][oaic-adm]) |
| **Installer handover scores** | Yes | To that installer, and as anonymous peer ranges to others. Naming installers publicly needs legal advice first |
| **Maker API data** | Only as each maker's terms allow (Tesla: delete on termination) | **Not as data.** Never in a dataset or de-identified product; reports for a consenting site may use it where terms allow. Models tuned on API data are treated as replaceable until a maker agrees in writing |
| **CDR data** | Only for the consented purpose, up to 12 months | **No.** Kept out of the owned dataset; CDR rules follow the data |

**Privacy Act.** Businesses with turnover of A$3 million or less are usually exempt, but not if they trade in personal information, that is, disclose it for a benefit without everyone's consent ([OAIC][oaic-sb], [OAIC][oaic-trade]). SunLedger should comply with the Australian Privacy Principles from day one regardless: consent per purpose (already built), a privacy impact assessment before any data product, and deletion within 30 days of revocation.

### Risks and kill criteria

| Risk | What we will do | Kill or change course if (end of pilot) |
|---|---|---|
| Installers will not fit the monitor or pay for it | Fit it during the install, not a second visit; kit at cost; frame it as dispute protection | Fitted on fewer than 50% of eligible pilot jobs, or the installer will not pay for the kit at cost: drop the hardware default and stay API-first |
| The handover test is impractical (time, export limits, owners' reserve settings) | Run overnight; installer starts it; record settings | Fewer than 60% of monitored sites complete a valid test: simplify the protocol or drop it |
| Cost per site too high | Off-the-shelf meter; Wi-Fi first | All-in above A$600 per site |
| Monitors drop offline | Offline alerts; 4G for weak Wi-Fi | Offline on more than 10% of days |
| A maker says a connection voids the warranty | Clamps only, no inverter connection, for that brand | n/a: change method, not plan |
| Hardware support load (the Sense and Wattwatchers lesson) | No own-brand device; installer handles faults | Support cost per site above the subscription |
| The dataset is small and skewed (one installer, one state) | Add installers and states before selling any index | n/a until Phase 3 |
| Degradation takes years to show | Sell handover and early-fault evidence first; fade products later | n/a |
| Nobody buys data products | Stay an installer and owner tool | No paying buyer for any data product after about 1,000 monitored sites |
| Privacy or re-identification incident | De-identification check, groups of 10+, contracts | n/a: stop sharing until fixed |

## 7. Edge cases

| Case | Impact | Likelihood | Mitigation |
|---|---|---|---|
| Installer created the only account; the owner has no login | No owner sign-in route | High | Installer-led onboarding; ask brands about owner sub-accounts; record the owner's consent separately |
| Installer refuses to share once a fault appears | Data lost exactly when it matters | Medium | Capture at handover; owner's own authorisation where possible; owner exports app history |
| Installer keeps remote access and can change settings ([SolarQuotes][sq-access]) | Setting changes can look like faults, or hide them | Medium | Record settings and firmware where the API shows them; flag sudden capacity jumps |
| Battery offline or Wi-Fi drops | Gaps; wrong capacity estimate | High | Offline and data-gap alerts (built); minimum data coverage before a verdict; backfill where the API allows |
| Battery joins a VPP | Dispatch changes cycling; modes can be locked; owners struggle to reconcile data ([EWON][ewon]) | Medium (4–24% of owners) | Read-only always; leave dispatch days out of capacity estimates; never switch on VPP settings |
| AC-coupled system with mixed brands (battery from one, solar inverter from another) | Two clouds for one home | Medium | Model a site as several sources (needs work) |
| Several inverters or battery stacks | Capacity summed wrongly | Medium | Match serial numbers to the quote at onboarding |
| Reserve or capacity limits set in software | Usable kWh lower by setting, not defect | Medium | Record reserve and charge limits at handover; report "setting" separately from "shortfall" |
| Health not exposed, or only the maker's own figure | Nothing to check, or not independent | High | Handover test plus estimate; label the method on every figure |
| 5-minute limits, per-call costs (Tesla), monthly quotas (Enphase, SolarEdge) | Cost and gaps | High | Daily pulls, paced calls; budget Tesla costs per site |
| API change or retirement (SolarEdge V1 ended 3 Nov 2026) | Connections break | Medium | Raw responses kept, one model per API shape (built); monitor errors |
| Brand leaves Australia or fails (SolarEdge, SMA, Sonnen in 2026) | Cloud or support may stop | Medium | Prompt owners to export history; keep SunLedger's copy as evidence, within terms |
| Brand blocks or throttles a third party (Tesla, Apr 2026) | Outage | Low to medium | Low call volumes; direct contact with partner teams |
| Terms ban commercial use or onward sharing | Business model blocked for that brand | Medium | Written terms before charging; sell only owner-directed outputs |
| Brand needs the owner's password or key (GoodWe, Fox ESS, SolaX, Sigenergy end-user API) | Security and terms risk | Medium | Never store passwords; encrypt keys; prefer partner routes |
| Tokens and consents expire (Enphase refresh 1 month, Tesla 3 months, CDR 12 months) | Data silently stops | High | Token health checks and re-consent reminders |
| Owner revokes consent | Must stop and delete | Certain | Consent ledger (built); deletion within 30 days |
| Tenant rather than owner | The wrong person consents; access ends when they move | Medium | Consent by the account holder; a landlord flow later |
| House sold or account transferred (Sungrow needs a support request to move a system) ([Solar Analytics][sg-transfer]) | Record breaks; new owner must consent | Medium | Re-consent on account change; a certificate helps at sale |
| Time zones and daylight saving (Sungrow uses device-local time) | Daily totals shift | High | Store UTC plus the site's time zone |
| DER Register data is wrong or empty | Misleading cross-check | Medium | Soft check only |
| Home in WA or NT | No CDR meter cross-check | Certain there | Say so in the product |
| Stored tokens leak | Harm to owners and loss of access | Low, high impact | Secrets manager, encryption, least access; legal review under the Privacy Act and, if used, CDR rules |
| Owners stop opening the app | Little value seen | High | Alerts only when action is needed; installer-driven value |
| Battery supplied by a retailer that holds the account | No access | Unknown | Ask in installer and retailer calls |
| Battery modules added, or replaced under warranty | Quoted capacity and serial numbers change; the health trend jumps | Medium | Record module serials; restart the baseline on a change and keep the history |
| Owner's retailer has fewer than 10,000 small customers | It need not offer CDR data ([CDR energy][cdr-energy]) | Medium | Use the owner's meter data file instead |

## 8. Open questions for installer and OEM calls

**Installers**

1. Who creates the monitoring account at commissioning, you or the owner? For what share of jobs?
2. Would you add SunLedger to each new job if the owner agrees? What would stop you?
3. Do you test capacity at handover today? Would you run a two to three hour test if it protected you in disputes?
4. Which brands did you install most in the last 12 months?
5. How often do owners lose app access or Wi-Fi?
6. Would you accept a record that can show your own install fell short? On what terms?
7. Would your electrician fit a SunLedger meter during the install? How long would it add? Would you pay for the kit at cost if it protected you in disputes?
8. Can you start an overnight discharge test from the maker's commissioning app before you leave site?

**Manufacturers**

1. **(Sigenergy first.)** Can a third-party business's app onboard other people's systems, with their authorisation, for a commercial service? Or does the developer app only cover an owner's own systems?
2. Can a third-party business get production API access? What does it cost, and how long does approval take?
3. Does the API expose usable capacity, state of health, cycle count and reserve settings?
4. Does access run through the owner's authorisation or the installer's account?
5. What are the call limits, history depth and backfill rules?
6. What do your terms say about storing data and producing reports the owner shares with an installer or insurer?
7. What happens to read access when the battery joins a VPP?
8. Is the reported capacity the nameplate figure or a measured one?
9. How much notice do you give before changing or retiring an API?
10. May SunLedger keep data after a connection ends, and use it to tune its own models or build de-identified benchmarks?
11. Does a read-only meter, or a read-only local connection to the inverter (Modbus or local API), affect the warranty? Will you confirm in writing which local registers we may read?

**CDR partners**

1. What does a representative arrangement cost for energy, and is there a minimum volume?
2. Is the DER endpoint populated for recent battery installs, with a storage capacity?

## 9. Sources

All accessed 21–22 December 2026. Dates are publication dates where shown.

**Market**
- RenewEconomy, [Sigenergy crowned top home battery supplier in Australia][re-sig], 21 Jan 2026 (SunWiz: ~25% in 2025).
- One Step Off The Grid, [Australia's new top-selling home battery brand][osotg], 29 Apr 2025 (SunWiz, Mar 2025 shares).
- RenewEconomy, [2025 goes down as the year home batteries went mainstream][re-2025], Jul 2026 (SunWiz: Fox ESS ~10%; Tesla and BYD falling).
- pv magazine Australia, [GoodWe powers ahead as Australia's No.1 home battery brand][goodwe], 25 May 2026 (company release citing SunWiz).
- GoodWe, [Joint No.1 ESS market share as installations surpass 487,000][goodwe-q2], 31 Jul 2026 (company release citing SunWiz Q2 2026: 23%).
- ESS News, [SolarEdge exits Australian market][se-exit], 9 Nov 2026.
- SolarQuotes, [Vale SMA: the solar inverter king is leaving Australia][sma-exit], 2026 (undated).
- Energy Matters, [What Sonnen battery owners should do now][sonnen], 30 Nov 2026.
- Clean Energy Regulator, [Changes announced to Cheaper Home Batteries Program][cer-dec], 11 Dec 2026; [Battery eligibility][cer-bat], updated 18 Dec 2026; [Virtual power plants][cer-vpp], updated 14 Jul 2026.

**Manufacturer APIs**
- paulczar/sigen-mcp, [SigenCloud API notes][sig-mcp] (community, 2026); TypQxQ, [Sigenergy Local Modbus][sig-modbus] (community).
- ZenovaConnect, [PV inverter cloud APIs ranked by integration difficulty][zen], 26 May 2026.
- SmartgridOne, [iSolarCloud Open API guide][eniris]; Home Assistant community, [Sungrow iSolarCloud integration][sg-ha], 18 Jul 2026.
- CharlesGillanders, [alphaess-openAPI][aess-gh] and [homeassistant-alphaESS][aess-ha] (community; installed capacity sensor).
- Check My Solar, [How to get your Fox ESS API key][fox].
- Solytic, [GoodWe API access][gw-solytic]; [Huawei FusionSolar API key][hw].
- Tesla, [Fleet API docs][tesla]; Teslemetry, [Tesla blocked Teslemetry][teslemetry], 25 Apr 2026; Home Assistant community, [Powerwall 3 firmware removes local API][pw3], 17 Sep 2026.
- Enphase, [Developer plans][en-plans].
- Fronius, [Solar.web Query API access][fronius].
- Solarman, [Open API FAQ][solarman].
- Enode, [Supported brands][enode]; Amber, [Building the bring-your-own-battery future][amber], 6 Oct 2025.
- SolarQuotes, [Beyond the battery install: who has remote access?][sq-access], 2026 (undated).
- Solar Analytics, [Sungrow site transfer to a new owner][sg-transfer]; [Pricing][sa].

**Owned data: hardware, rules and analogues**
- Sigenergy local Modbus, as above; senalse, [AlphaESS local Modbus integration][aess-modbus] (community); evcc, [Sungrow SH hybrid inverter][sg-local]; Home Assistant, [GoodWe integration][gw-local]; nathanmarlor, [foxess_modbus][fox-local] (community, not endorsed by Fox ESS).
- Energy Matters, [Best home energy monitors in Australia][em-monitors], 17 Nov 2026; OzSmartThings, [Shelly Pro 3EM listing][shelly], checked 22 Dec 2026.
- Energy Safe Victoria, [Prescribed and non-prescribed work][esv]; EESS, [Level 1 equipment][eess].
- Fox ESS Australia, [Inverter warranty v4.0][fox-warranty], 1 Apr 2026.
- Clean Energy Council, [Battery system commissioning checklist][cec-check] (undated).
- Latitude Media, [Is the era of direct-to-consumer energy hardware coming to a close?][sense], 3 Nov 2025 (Sense); ARENA, [Wattwatchers My Energy Marketplace final report][ww-arena] (project Oct 2019 to Jun 2023).
- Tesla, [Fleet API Agreement][tesla-agreement] (updated 21 Mar 2025), §5.6.21, §9.3.7, §10.3.6; Enphase, [API License Agreement][en-licence] (dated 29 Apr 2014).

**Privacy**
- OAIC, [New AI transparency rule][oaic-adm], 10 Dec 2026; [De-identification and the Privacy Act][oaic-deid] (updated 9 Jul 2025); [Report into preliminary inquiries of I-MED][oaic-imed], 31 Jul 2025; [Small business][oaic-sb]; [Trading in personal information][oaic-trade].
- King & Wood Mallesons, [Consumer energy resources data and privacy][kwm], 20 Jun 2024.

**Regulation and market bodies**
- Ausgrid, [Request meter data][ausgrid-md] (customer and authorised third-party requests).
- CDR, [Energy sector rollout][cdr-energy]; Consumer Data Standards, [Energy API schema v1.35 (DER record)][cds-der]; Data Standards Body, [CX guideline on consent duration (rule 4.12)][cdr-12m]; InnovationAus, [CDR energy rule changes][cdr-nem], 12 Nov 2024.
- AEMC, [Final rule on real-time data for consumers][aemc-rtd] (final determination Dec 2025); [Accelerating smart meter deployment][aemc-sm] (Nov 2024).
- Energy Innovation Toolkit, [Flexible trading final rule][flex].
- AEMO, [CER Data Exchange][cdx] (project concluded 16 Oct 2026); [DER Register FAQ][der-faq].
- Australian Energy Council, [Unlocking CER: data sharing barriers][aec], 14 Aug 2025.
- SolarQuotes, [Dynamic solar connections explained][csip] (undated).
- Energy and Water Ombudsman NSW, [VPP complaints, FY26][ewon].
- RenewEconomy, [Home battery boom risks locking households into closed ecosystems][lockin], 13 Feb 2026.

**Not verified:** whether Sigenergy's developer app can onboard other people's systems for a commercial service (the largest single risk); Tesla's, Huawei's, Enphase's and SolaX's current shares; whether GoodWe's 23% counts inverters or batteries; whether Sigenergy's cloud API or Fox ESS expose state of health, and whether Alpha ESS's capacity is nameplate or measured; Sungrow's health field beyond one community integration; Tesla's 1 request per site per 5 minutes limit (reported, not on Tesla's limits page); any brand's commercial terms; CDR partner prices; whether SolarEdge's and SMA's APIs keep serving Australian systems after their exits; how many retailer-supplied batteries keep the account with the retailer; every cost and time in section 6 (meter fitting time, test duration, gateway and 4G costs); the RCM status of any specific meter; whether any maker allows training models on its API data; local state-of-health registers beyond community integrations.

[re-sig]: https://reneweconomy.com.au/sigenergy-crowned-top-home-battery-supplier-in-australia-trumping-tesla-and-sungrow/
[osotg]: https://onestepoffthegrid.com.au/australias-new-top-selling-home-battery-brand-is-one-youve-never-heard-of/
[re-2025]: https://reneweconomy.com.au/boom-far-from-over-but-2025-goes-down-in-history-as-the-year-home-batteries-went-mainstream/
[goodwe]: https://www.pv-magazine-australia.com/?p=16029
[goodwe-q2]: https://en.goodwe.com/au/goodwe-powers-australia-battery-storage-boom-achieving-joint-no1-ess-market-share-as-installations-surpass-487000
[aess-ha]: https://www.github.com/CharlesGillanders/homeassistant-alphaESS
[ausgrid-md]: https://www.ausgrid.com.au/your-energy-use/your-meter-and-supply/access-your-meter-data
[se-exit]: https://www.ess-news.com/2026/11/09/solaredge-exits-australian-market/
[sma-exit]: https://www.solarquotes.com.au/blog/vale-sma-australia-leaving-australia/
[sonnen]: https://www.energymatters.com.au/renewable-news/sonnen-australia-administration-what-to-do/
[cer-dec]: https://cer.gov.au/news-and-media/news/2026/december/changes-announced-to-cheaper-home-batteries-program
[cer-bat]: https://cer.gov.au/batteries
[cer-vpp]: https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/solar-batteries/virtual-power-plants
[sig-mcp]: https://github.com/paulczar/sigen-mcp/blob/main/docs/sigencloud-api.md
[sig-modbus]: https://github.com/TypQxQ/Sigenergy-Local-Modbus
[zen]: https://iot.z-energy.tech/en/resources/vendor-api-difficulty-ranking
[eniris]: https://docs.eniris.be/ar/Controller/Devices/Cloud/ISolarCloud
[sg-ha]: https://community.home-assistant.io/t/sungrow-isolarcloud-integration-custom-hacs-sensors-optional-charge-discharge-control/1017858
[aess-gh]: https://github.com/CharlesGillanders/alphaess-openAPI
[fox]: https://checkmysolar-public-docs.pages.dev/getting-started/get-api-fox-ess-cloud-key/
[gw-solytic]: https://kb.solytic.com/en/knowledge/set-up-api-access-goodwe-api
[hw]: https://kb.solytic.com/en/knowledge/set-up-api-key-huawei-fusionsolar
[tesla]: https://developer.tesla.com/docs/fleet-api
[teslemetry]: https://teslemetry.com/blog/tesla-blocked-teslemetry
[pw3]: https://community.home-assistant.io/t/recent-tesla-powerall-3-firmwares-remove-local-api-support/1025423
[en-plans]: https://developer-v4.enphase.com/developer-plans
[fronius]: https://www.fronius.com/en/solarweb-query-api/api-access
[solarman]: https://helpcenter.solarmanpv.com/portal/en/kb/articles/open-api-faq-summary
[enode]: https://platform.enode.com/brands
[amber]: https://www.amber.com.au/blog/building-the-bring-your-own-battery-energy-future
[sq-access]: https://www.solarquotes.com.au/blog/?p=102562
[sg-transfer]: https://info.solaranalytics.com/solar-analytics-installers-resellers/oem-integrations/sungrow-with-solar-analytics/sungrow-site-transfer-to-new-owner/
[sa]: https://www.solaranalytics.com.au/pricing
[cdr-energy]: https://cdr.gov.au/rollout/cdr-energy-sector
[cds-der]: https://consumerdatastandardsaustralia.github.io/standards-archives/standards-1.35.0/includes/swagger/cds_energy_sdh.yaml
[cdr-12m]: https://cx.dsb.gov.au/overview/cx-checklist/cx-guidelines/01-amending-data-and-duration-3
[cdr-nem]: https://innovationaus.com/?p=64472
[aemc-rtd]: https://www.aemc.gov.au/news-centre/media-releases/aemcs-final-rule-gives-consumers-smarter-data-options
[aemc-sm]: https://aemc.gov.au/news-centre/media-releases/aemc-finalises-landmark-reform-accelerate-smart-meter-rollout
[flex]: https://www.energyinnovationtoolkit.gov.au/article/regulatory-changes/unlocking-cer-benefits-through-flexible-trading-rule-change-final
[cdx]: https://www.aemo.com.au/Initiatives/Major-programs/NEM-Reform-Program/NEM-Reform-Program-Initiatives/Consumer-Energy-Resources-Data-Exchange
[der-faq]: https://aemo.com.au/energy-systems/electricity/der-register/der-register-faq
[aec]: https://www.energycouncil.com.au/analysis/unlocking-consumer-energy-resources-addressing-data-sharing-barriers-with-retailer-participation
[csip]: https://www.solarquotes.com.au/blog/dynamic-solar-connections-explained/
[ewon]: https://www.ewon.com.au/page/publications-and-submissions/reports/EWON-Insights/ewon-insights-apr-jun-2026/virtual-power-plants/
[lockin]: https://reneweconomy.com.au/australias-home-battery-boom-risks-locking-households-into-closed-ecosystems/amp/?nb=1
[tesla-agreement]: https://digitalassets.tesla.com/tesla-contents/image/upload/Fleet-API-Agreement-EN.pdf
[en-licence]: https://enphase.com/legal/api-license-agreement
[sense]: https://latitudemedia.com/news/is-the-era-of-direct-to-consumer-energy-hardware-coming-to-a-close
[ww-arena]: https://arena.gov.au/knowledge-bank/wattwatchers-my-energy-marketplace-final-knowledge-sharing-report
[aess-modbus]: https://github.com/senalse/ha-alphaess-modbus
[sg-local]: https://docs.evcc.io/en/meters/sungrow-sh-series-hybrid-inverter
[gw-local]: https://www.home-assistant.io/integrations/goodwe/
[fox-local]: https://github.com/nathanmarlor/foxess_modbus
[cec-check]: https://assets.cleanenergycouncil.org.au/documents/myCEC/Battery-System-Commissioning-Checklist.pdf
[em-monitors]: https://www.energymatters.com.au/renewable-news/best-home-energy-monitor-australia-2026/
[shelly]: https://www.ozsmartthings.com.au/products/shelly-pro-3em-3ct63
[esv]: https://www.energysafe.vic.gov.au/certificates-electrical-safety/obligations-and-guidelines/prescribed-and-non-prescribed-work
[eess]: https://www.eess.gov.au/registration/registration-in-scope-electrical-equipment/level-1/
[fox-warranty]: https://www.solarquotes.com.au/wp-content/uploads/2026/01/INVERTER-WARRANTY-AU-NZ-20261112-1.pdf
[kwm]: https://www.mallesons.com/au/en/insights/latest-thinking/consumer-energy-resources-data-and-privacy.html
[oaic-deid]: https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/de-identification-and-the-privacy-act
[oaic-imed]: https://www.oaic.gov.au/privacy/privacy-assessments-and-decisions/privacy-decisions/Investigation-inquiry-reports/report-into-preliminary-inquiries-of-i-med
[oaic-adm]: https://www.oaic.gov.au/news/media-centre/new-ai-transparency-rule-gives-australians-greater-control-over-their-data
[oaic-sb]: https://www.oaic.gov.au/privacy/privacy-for-organisations/small-business
[oaic-trade]: https://www.oaic.gov.au/privacy/privacy-for-organisations/trading-in-personal-information
