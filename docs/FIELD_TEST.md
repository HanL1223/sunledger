# SunLedger field test kit

For the first calls and tests. The go or stop rules are in the [business review](BUSINESS_REVIEW.md#go-or-stop). Before anyone pays, test one battery whose real capacity is known, and get an ABN, an insurance quote and a lawyer's check of section 2.

## 1. Calls first (15 minutes each)

Five home battery installers and five people who bought a battery in the last year. Count the two groups separately.

**Installer**

1. How much power do your customers use after midnight, how much may they send to the street, and how big is the usual battery? (The battery must empty in 3 hours, or 4 at most.)
2. How many batteries do you fit a month? How many of those would empty in 3 hours? In 4?
3. Can you set a battery to empty at midnight from the maker's app, without a visit?
4. When did a customer last question the capacity? What did it cost you?
5. "Tests are A$100 each, in a pack of 10, paid up front. The owner sees every result. You get a copy only if the owner agrees. Do you want a pack?"

**Owner**

1. How much power do you use after midnight, and how big is your battery?
2. How would you know if it held 20% less than the quote?
3. "A test is A$150 in total, paid up front. Do you want one?"

Only a payment counts as a yes. If the result is "unclear", offer one free repeat or a refund. "Meets", "close" and "short" are answers, so they are not refunded.

**GST:** charge none until registered. After that, installers pay A$100 plus GST, and owners see one total price: A$165.

## 2. Consent, before any file

Plain wording to start from, not legal advice.

> I own this battery, or can speak for its owner. SunLedger may use my smart meter file and battery details to test my battery and send me the result. It will delete the meter file within 90 days and will not sell or share it. If my installer paid for this test, SunLedger has told me so. My battery will be emptied on three nights. I will have no battery backup until it recharges, and refilling it may cost me a little.
>
> Optional. My result is the same either way:
>
> ☐ SunLedger may send a copy of my result to the installer that paid for the test.
>
> ☐ SunLedger may keep my test result, battery details, state, how I heard about the test, the shape of the test, and what happened afterwards. It will not keep my name, address, meter number, test date or meter file with them.
>
> ☐ SunLedger may count my result in group results and may be paid for them, only when the group has 10 or more different owners. I will not be paid.
>
> ☐ SunLedger may keep my name, contact details and receipt number in a separate list, only to ask me what happened next. It deletes them once I have answered, or sooner if I ask.
>
> I can change my mind at any time with my receipt. SunLedger then deletes every result from my site and keeps only a scrambled code, so it is not added again by mistake. Group results already shared cannot be taken back. A copy already sent to my installer cannot be taken back. My own data stays mine to use anywhere.

Keep the signed copy. The third and fourth choices need the second. An installer cannot sign this for its customer.

## 3. Home test

**Leave out** homes on life support, on a plan that bars sending battery power out, or in a virtual power plant (where a power company can control the battery) that has not agreed. The battery's kWh must be under about 3 times the power in kW that the home may send out plus use at night (4 times if you start an hour earlier, but fewer of those tests give a clear answer). For the free tests, **do not only ask people who are already unhappy.**

> Hi [name], I'm testing a simple way to check whether a home battery holds what was quoted. You charge it full, let it empty to the street after midnight on three nights, then send me your smart meter file. It takes about 20 minutes of your time, and you get your result free. The battery will be empty overnight on those nights. Would you like to try it?

1. Turn off night timers: hot water, pool pump and car charger. These are the main cause of a wrong "short" result.
2. Charge to 100%, set the battery not to power the house, and take a photo of the app before bed.
3. Set the app to send its power to the street from midnight (1 am in summer time) until it stops, by 3 am (4 am in summer time). Leave it idle for one hour before and one hour after.
4. Write down anything large that switches on or off, and sign the note.
5. Do this on three nights; at least two must agree. **If the result is "short", ask about timers and repeat the test before anyone acts on it.** Then ask for the detailed (NEM12) file. It can take 10 business days.

## 4. Business test (on request)

Same clock times, limits and three nights. The command below needs AEST (Brisbane time): in summer time, take one hour off. If the site cannot send power out, its battery must hold less than about 4 times the power it uses at night. A 40 kWh battery needs over 10 kW. Do not test a battery that backs up anything critical. The person testing writes down the start and stop times, and the site signs a log of large equipment.

```
uv run sunledger meter-test site.csv --quoted 40 --start "2026-12-08 00:00" --end "2026-12-08 02:00" --start "2026-12-09 00:00" --end "2026-12-09 02:00" --start "2026-12-10 00:00" --end "2026-12-10 02:00" --started-full
```

## 5. Keep the results

Keep one row per site in `field-test/tests.csv`. The columns are in the [data plan](DATA_PLAN.md#using-the-register).

```
uv run sunledger meter-study field-test/tests.csv    # results, and whether 22 of the first 30 homes are usable
uv run sunledger register add field-test/tests.csv   # keeps consented results and prints each receipt
```

**Deleting:**

1. Note the day each meter file arrives. Run `meter-study` and `register add` first, and save the tally.
2. Within 90 days, delete the file everywhere (`field-test/`, email and backups) and delete its row from `field-test/tests.csv`.
3. If an owner withdraws, run `uv run sunledger register withdraw <receipt>`. Then delete the site's row, meter file and contact details if we still have them.

**Never commit real meter files:** they show when people are home. Git ignores the `field-test/` folder.
