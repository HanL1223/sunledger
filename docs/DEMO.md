# The SunLedger demo, step by step

[Back to the README](../README.md). All people, companies, battery brands and battery results here are made up. Daily sunlight is real (NASA POWER), and so is the power use on the *Test a battery* page (Ausgrid, CC BY 3.0 AU).

Download [`demo/index.html`](../demo/index.html) and open it in any browser (GitHub shows its source, not the page). It is one self-contained file and works offline. The story below follows the first demo owner. The second, Priya N., shows a battery fading below its warranty curve.

The demo shows the API route (Mei connects her Tesla account). The demo opens on *Test a battery*, the check that needs no API and the one we want to sell. Start there:

1. Pick **Home A** and slide the pretend battery down from 13.5 to 10 kWh. The result changes from "Holds what was quoted" to "Looks short".
2. Pick **Home D**, where power use jumps around. The test says "Not clear yet" instead of guessing.
3. Pick **Home E** at 13.5 kWh. Something there switches on at midnight every night, so the test is fooled and says "Looks short". That is why timers must be off and a short result is repeated.
4. Choose **Business** for a made-up site that cannot send power out, or load your own meter file.
5. Choose **Print or save report**. This report is what a customer pays for. Reports from the demo homes are marked DEMO.
6. Choose **Will it work at my place?** to see if a battery can empty in time.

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

1. **Pick the platform.** Under *Later ideas*, choose **Owner journey**. Mei L. is selected: an Ondelle battery (fictional brand), 14.8 kWh usable on the quote, installed by Varrowen Solar. Click **Tesla** ("Owner OAuth": Mei signs in with her own account). SunLedger only asks for read-only access.
2. **Choose what to share.** Each purpose is a separate consent that Mei can revoke at any time. Sharing with her installer and smart-meter data are on. Turn on **Share a health certificate with my insurer or lender**: it goes to GreenNest Lending only.
3. **See quoted vs measured.** Click **Authorise & connect** (23 weeks of history are imported). Mei's battery held **12.4 kWh in its first 60 days: 84.0% of the 14.8 kWh on the quote**, below the 95% handover threshold. Health score 64/100, grade C. Short of the quote: 2.4 kWh. Round-trip efficiency: 90.0%.

   ![Health dashboard: 12.4 of 14.8 kWh quoted in the first 60 days](images/walkthrough/step-03.jpg)

4. **See why the quote matters.** Under **Your quote and the rebate tiers**, Mei's 14.8 kWh quote sits 14 kWh in the 100% band and 0.8 kWh in the 60% band. The measured 12.4 kWh is marked on the same bar: the price and rebate were based on 14.8 kWh, but the battery has delivered 12.4 kWh.
5. **Read the alert.** "Battery holds less than the quoted capacity": Critical, since 16 June 2026, routed to Varrowen Solar. Why it goes to the installer: the shortfall shows from day one (not wear), the battery reports its own capacity, and export matches the retailer's smart meter within 0.2% over 121 days.
6. **Get the evidence pack.** "Battery handover capacity evidence pack" (SLP-9F0F9C9B5850, site S0221), addressed to Varrowen Solar. It holds the findings, the monthly capacity record, the smart-meter check, a rights summary and a draft message. **Send to Varrowen Solar** is demo only and sends nothing.

   ![Evidence pack addressed to the installer](images/walkthrough/step-06.jpg)

7. **Switch to the installer.** Click **See it in Varrowen Solar's triage**. Varrowen Solar has 34 shared sites, 11 of them P1 (act now). Mei's site is P1 and arrives selected. Another site in the fleet, Sam S. in Bendigo, has a similar shortfall and is also offline, so it ranks first. Mei's handover performance record shows 3 of 4 checks pass: array sizing, solar output and monitoring uptime pass; battery capacity fails (12.4 of 14.8 kWh).

   ![Installer triage with the handover performance record](images/walkthrough/step-07.jpg)

8. **Verify the certificate (Phase 2).** Back in the Owner journey, click **See GreenNest Lending's certificate check**. Certificate SLC-A64F-6423-016F-BB4C-3577-5A28 is Valid until 17 Feb 2027. Only the named lender sees the contents: handover capacity 12.4 of 14.8 kWh (84.0%), state of health 83.6% of quoted, 64/100, grade C. Valid means authentic and unaltered, not an endorsement of the battery. A tamper test and an owner revocation are one click each.

   ![Certificate check by the named lender](images/walkthrough/step-08.jpg)

Also in the demo: **How it works** (sources, pipeline and buyers, with this build's access mix), **Why SunLedger** (market facts, who pays, how it compares), a **Configuration** menu (light or dark theme, and the owner's live consents) and **Export** (print or save the battery report or the evidence pack as PDF; this works when the file is opened locally).

**The web page.** GitHub Pages serves the `gh-pages` branch, which holds only `demo/index.html`. After a change to the demo is merged, publish it with `git subtree push --prefix demo origin gh-pages`. Never publish a demo built with `pull-live`: it can hold real data. The page asks search engines not to list it, and a browser rule stops it from sending anything out.
