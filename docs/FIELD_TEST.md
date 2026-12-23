# SunLedger field test kit

For the first calls and tests. The go or stop rules are in the [business review](BUSINESS_REVIEW.md#go-or-stop). Before anyone pays, test one battery whose real capacity is known, and get an ABN, an insurance quote and a lawyer's check of section 2.

## 1. Calls first (15 minutes each)

Five home battery installers and five people who bought a battery in the last year. Count the two groups separately.

**Installer**

1. How much power do your customers use at 11 pm, how much may they send to the street, and how big is the usual battery? (The battery must empty in 4 hours.)
2. Can you set a battery to empty at 10 pm from the maker's app, without a visit?
3. When did a customer last question the capacity? What did it cost you?
4. "Tests are A$100 each plus GST, in a pack of 10, paid up front. The owner sees every result. Do you want a pack?"

**Owner**

1. How much power do you use at 11 pm, and how big is your battery?
2. How would you know if it held 20% less than the quote?
3. "A test is A$150 plus GST, paid up front. Do you want one?"

Only a payment counts as a yes. Refund it if two tries give no clear answer.

## 2. Consent, before any file

Plain wording to start from, not legal advice.

> I own this battery, or can speak for its owner. SunLedger may use my smart meter file and battery details to test my battery and send me the result. It will delete the meter file within 90 days and will not sell or share it. If my installer paid for this test, SunLedger has told me so.
>
> Optional. My result is the same either way:
>
> ☐ SunLedger may send a copy of my result to the installer that paid for the test.
>
> ☐ SunLedger may keep my test result, battery details, state, how I heard about the test, the shape of the test, and what happened afterwards. It will not keep my name, address, meter number, test date or meter file with them.
>
> ☐ SunLedger may count my result in group results and may be paid for them, only when the group has 10 or more different owners. I will not be paid.
>
> I can change my mind at any time with my receipt. SunLedger then deletes every result from my site and keeps only a scrambled code, so it is not added again by mistake. Group results already shared cannot be taken back. My own data stays mine to use anywhere.

The third choice needs the second. An installer cannot sign this for its customer.

## 3. Home test

**Leave out** homes on life support, on a plan that bars sending battery power out, or in a virtual power plant (where a power company can control the battery) that has not agreed. The battery's kWh must be under about 4 times the power in kW that the home may send out plus use at night. For the free tests, **do not only ask people who are already unhappy.**

> Hi [name], I'm testing a simple way to check whether a home battery holds what was quoted. You charge it full, let it empty to the street after dark on two nights, then send me your smart meter file. It takes about 20 minutes of your time, and you get your result free. The battery will be empty overnight on both nights. Would you like to try it?

1. Charge to 100% and take a photo of the app.
2. From 8 pm AEST (Brisbane time), leave the battery idle for two hours.
3. At 10 pm AEST, send its power to the street until it stops, by 2 am. Then leave it idle for two more hours.
4. Write down anything large that switches on or off, and sign the note. Do not charge a car that night.
5. Repeat on a second night, then ask for the detailed (NEM12) file. It can take 10 business days.

## 4. Business test (on request)

Same times, limits and two nights. If the site cannot send power out, its battery must hold less than about 4 times the power it uses at 11 pm. A 40 kWh battery needs over 10 kW. Do not test a battery that backs up anything critical. The person testing writes down the start and stop times, and the site signs a log of large equipment.

```
uv run sunledger meter-test site.csv --quoted 40 --start "2026-12-08 22:00" --end "2026-12-08 23:45" --start "2026-12-09 22:00" --end "2026-12-09 23:45" --started-full
```

## 5. Keep the results

Keep one row per site in `field-test/tests.csv`. The columns are in the [data plan](DATA_PLAN.md#using-the-register).

```
uv run sunledger meter-study field-test/tests.csv    # results, and whether 25 of the first 30 homes are usable
uv run sunledger register add field-test/tests.csv   # keeps consented results and prints each receipt
```

**Never commit real meter files:** they show when people are home. Git ignores the `field-test/` folder.
