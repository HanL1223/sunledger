# SunLedger data access review

**Can SunLedger actually get the battery data it needs in Australia?** This review checks the plan against public sources, checked 21 and 22 December 2026. It is written for a founder or investor and says plainly where the plan is weak. Items marked **(unverified)** could not be confirmed from a primary source.

**Contents:** [Summary](#1-summary) · [Who holds the data](#2-who-holds-the-data) · [Brand coverage](#3-brand-coverage) · [Regulated routes](#4-regulated-and-meter-routes) · [Strategy](#5-access-strategy-ranked) · [Edge cases](#6-edge-cases) · [Open questions](#7-open-questions-for-installer-and-oem-calls) · [Sources](#8-sources)

---

## 1. Summary

**The challenge.** "The data is held by the power company and there is no open API. Does our API list support the project? Is it feasible? Have we covered every data access issue and edge case?"

**Short answer: partly right, partly wrong.**

- **Wrong about who holds battery data.** A home battery's own data (charge level, charge and discharge, faults, sometimes capacity) goes from the battery to its **manufacturer's cloud**, not only to the power company (a VPP operator also gets a copy for the batteries it runs). Most of the leading brands, including Sigenergy, Sungrow and Alpha ESS, have an official API; so do Fox ESS and Tesla. GoodWe opens its API after a non-disclosure agreement.
- **Right that it is not "open".** No brand offers a simple, standard, self-serve API. Each one is different, most need an approval step, data comes in 5-minute steps at best, the terms for a business like SunLedger are mostly unpublished, and only a few report battery health directly.
- **Right about meter data.** The power company (retailer), the metering provider and AEMO hold the smart-meter data. Owners can download their own interval data, or authorise someone to request it, from the retailer or network (for example [Ausgrid][ausgrid-md]: up to two years, within 10 business days). For automated, ongoing access SunLedger needs the Consumer Data Right (CDR), which needs an accredited partner, covers only the eastern market (not WA or NT), lasts at most 12 months per consent, and does not cover retailers with fewer than 10,000 customers unless they opt in. Neither route **contains battery data**, so neither can replace a battery connection.
- **Partly right about control.** When a battery joins a virtual power plant (VPP), the retailer or VPP operator controls it. That is a minority of batteries: about 24% by the ACCC's estimate, and 4 to 10% in a household survey. The data usually still sits in the manufacturer's cloud, but settings can be locked and dispatch changes how the battery cycles.
- **Missed: the installer is often the real gatekeeper.** Installers commission the system, often create the monitoring account, and keep remote access. On some platforms (for example Huawei) only the installer's company account can create API access.
- **Missed: the market moved.** SolarEdge and SMA left the Australian home market in 2026, and Sonnen Australia went into administration in October 2026. Of the four battery platforms SunLedger has built, two (SolarEdge and SMA) have left, and a third (Enphase) has a small battery share **(unverified)**. Only Tesla is a large brand, and its share is falling.

**Verdict: feasible with changes.** The core check (does the battery hold the usable kWh on the quote?) can be done for most new installs, but not through the "any owner connects any brand alone" route the plan assumed. It works if SunLedger connects through installers at handover, builds the top brands first, and runs a defined capacity test at handover instead of relying only on estimates.

**Decisions this implies**

1. **Onboard through the installer at handover.** The installer has the account and the relationship. The owner still gives consent (recorded by SunLedger) and still pays nothing. Owner self-sign-in stays as a second route.
2. **Build the brands people are buying.** In week one, apply to Sigenergy and Sungrow and start GoodWe's NDA. Sigenergy (~25% of 2025 installs) and GoodWe (23% in Q2 2026, joint No.1 with Sigenergy) are the two leaders; Sungrow had 17.1% in March 2025. These figures come from different periods, so they cannot simply be added. Then Fox ESS and Alpha ESS. Keep Tesla and Enphase (already built). Stop new work on SolarEdge and SMA.
3. **Make the handover check a defined test.** At commissioning, the installer charges the battery full and SunLedger records a full discharge through the API. Battery-reported capacity is used where the brand exposes it; the passive estimate is the fallback and is labelled as an estimate.
4. **Use the CDR as a cross-check only, and later.** It can confirm exports and the registered battery model, never battery health. Defer it until installers are paying, because it needs an accredited partner.
5. **Get written API terms before charging anyone.** Every brand's terms on commercial use, storing data and producing reports for the owner must be confirmed in writing. Budget for approval delays and per-call costs.

**Reachable share of new installs.** Most new installs are on a brand with an official API route SunLedger can apply for: Sigenergy, GoodWe (after an NDA), Sungrow, Alpha ESS, Fox ESS and Tesla. The share figures mix periods and metrics (see [section 3](#3-brand-coverage)), so no precise total can be given. Through the cloud, health or capacity is reported by Sungrow (some models), Tesla, SolarEdge and, for capacity only, Alpha ESS. Sigenergy reports health over a local connection the installer must enable. No reliable share of installs can be given. For the rest, SunLedger depends on its own estimate or the handover test.

**Largest single risk.** It is not confirmed that Sigenergy's developer app can onboard other people's systems for a commercial service; the community notes found may describe owners accessing their own systems. If it cannot, the No.1 brand is reachable only through local hardware or a partner deal. This is the first question for Sigenergy.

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

| Rank | Route | Rely on it for | Why |
|---|---|---|---|
| 1 | **Installer-led connection at handover**, through the manufacturer's official API | Every new install on a supported brand | The installer has the account and is on site. The owner's consent is recorded by SunLedger. The commissioning snapshot is saved as evidence |
| 2 | **Owner self-sign-in** where the brand supports it (Tesla, Enphase, SolarEdge; Sigenergy's owner authorisation) | Existing systems and owners who come direct | Works without the installer, which matters when the installer is the party at fault |
| 3 | **Defined handover capacity test** | The handover verdict | A full charge, then a full discharge recorded through the API. Stronger evidence than a passive estimate, and works even where the brand does not report health. Must respect warranty and reserve settings |
| 4 | **Passive capacity estimate** (already built) | Health over time on brands without reported capacity | Labelled as an estimate; accuracy (about ±3 points) not yet tested |
| 5 | **Local gateway** (Modbus or local API) | Disputes, or brands with no cloud API | Needs hardware on site and the installer to enable it. Not for the first pilot |
| 6 | **Owner's meter data file** (retailer or network, on request) | Cross-check in a dispute | Free and needs no accreditation, but one-off and slow. Cannot see the battery |
| 7 | **CDR meter and DER Register data** | Automated cross-check | Cannot see the battery. Add once installers pay |
| 8 | **Sub-meter hardware** (current clamps such as Wattwatchers or Shelly) | Rare cases only | Cannot separate a DC-coupled battery from solar and cannot read charge level. Solar Analytics stopped new Wattwatchers installs from 1 July 2026 ([pricing][sa]) |

**What changes in the product**

- **Onboarding:** "the owner connects for free" becomes "the installer connects the system at handover and the owner consents for free". The owner can still connect directly.
- **Integration order:** Sigenergy, GoodWe (NDA started in week one) and Sungrow, then Fox ESS and Alpha ESS. Tesla and Enphase stay. SolarEdge and SMA stay for existing systems only.
- **Handover check:** add a short test protocol for installers.
- **Meter data:** described as a cross-check, never as a fallback for battery data. Owner-requested files cover disputes until a CDR partner is in place.
- **Security:** never store owner passwords. Where a brand only offers password login (GoodWe, Sigenergy's end-user API), ask for a token or partner route first.

**Where the plan is still weak**

- **Installer conflict of interest.** SunLedger routes handover shortfalls to the installer, yet relies on the installer to connect. Some installers will not want that. Mitigation: the owner holds the consent, the handover record cannot be deleted by the installer, and the owner can connect directly. Whether installers accept this is the biggest open question.
- **Battery health is not exposed by most brands.** Without the handover test, most verdicts rest on SunLedger's estimate.
- **Sigenergy third-party onboarding is unconfirmed.** This is the largest single feasibility risk: if its developer app only covers an owner's own systems, the No.1 brand needs a partner deal or local hardware.
- **Terms are unknown.** No brand's terms for a business like SunLedger were found in public. One refusal from Sigenergy, GoodWe or Sungrow would remove a large share of the market.
- **Shrinking rebate.** On 11 December 2026 the government announced smaller rebates from March 2027 and an earlier end on 31 December 2029, subject to regulations ([CER][cer-dec]). Fewer new installs means a smaller handover market.

## 6. Edge cases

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

## 7. Open questions for installer and OEM calls

**Installers**

1. Who creates the monitoring account at commissioning, you or the owner? For what share of jobs?
2. Would you add SunLedger to each new job if the owner agrees? What would stop you?
3. Do you test capacity at handover today? Would you run a two to three hour test if it protected you in disputes?
4. Which brands did you install most in the last 12 months?
5. How often do owners lose app access or Wi-Fi?
6. Would you accept a record that can show your own install fell short? On what terms?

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

**CDR partners**

1. What does a representative arrangement cost for energy, and is there a minimum volume?
2. Is the DER endpoint populated for recent battery installs, with a storage capacity?

## 8. Sources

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

**Not verified:** whether Sigenergy's developer app can onboard other people's systems for a commercial service (the largest single risk); Tesla's, Huawei's, Enphase's and SolaX's current shares; whether GoodWe's 23% counts inverters or batteries; whether Sigenergy's cloud API or Fox ESS expose state of health, and whether Alpha ESS's capacity is nameplate or measured; Sungrow's health field beyond one community integration; Tesla's 1 request per site per 5 minutes limit (reported, not on Tesla's limits page); any brand's commercial terms; CDR partner prices; whether SolarEdge's and SMA's APIs keep serving Australian systems after their exits; how many retailer-supplied batteries keep the account with the retailer.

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
