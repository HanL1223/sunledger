# SunLedger field test kit

For the first calls and tests. The go or stop rules are in the [business review](BUSINESS_REVIEW.md#go-or-stop).

## 1. Calls first (15 minutes each)

Five commercial battery installers and five businesses that bought a 20–200 kWh battery.

**Installer**

1. How do you show the customer the battery holds what you quoted?
2. When did a customer last question it? What did it cost you?
3. Show the business result page. Who would want this: you or your customer?
4. "A test is A$290, paid up front. Do you want one for your next handover?"

**Business owner**

1. What did you check before you made the last payment?
2. How would you know if it held 20% less than the quote?
3. "A test is A$290, paid up front. Do you want one?"

Only a payment counts as a yes.

## 2. Consent, before any file

Plain wording to start from, not legal advice. Have a privacy lawyer check it first.

> I own this battery, or can speak for its owner. SunLedger may use my smart meter file and battery details to test my battery and send me the result. It will delete the meter file within 90 days and will not sell or share it.
>
> Optional. My result is the same either way:
>
> ☐ SunLedger may keep my test result, battery details, state and the shape of the test. It will not keep my name, address, meter number, test date or meter file with them.
>
> ☐ SunLedger may count my result in shared totals, only in groups of 10 or more tests.
>
> I can withdraw at any time with my receipt, and my record will be deleted. Totals already shared cannot be recalled. My own data stays mine to use anywhere.

An installer cannot sign this for its customer.

## 3. Business test

1. Record the usable kWh on the quote, brand, model, year installed and any reserve setting.
2. Pick a night when the site runs steadily. Do not test a battery that backs up anything critical.
3. Charge to 100% and take a photo of the screen.
4. From 8 pm AEST, keep the battery idle for two hours.
5. The installer discharges it until it stops, and writes down the start and end times.
6. Keep it idle for two more hours. Finish by 4 am AEST.
7. Download the detailed (NEM12) file.

```
uv run sunledger meter-test site.csv --quoted 40 --start "2026-12-08 22:00" --end "2026-12-08 23:45" --started-full
```

## 4. Home test

Free. Leave out homes on life support, on a plan that bars battery exports, or in a virtual power plant that has not agreed. **Do not only ask people who are already unhappy.**

> Hi [name], I'm testing a simple way to check whether a home battery holds what was quoted. You charge it full, let it empty to the grid after dark on two nights, then send me your smart meter file. It takes about 20 minutes of your time, and you get your result free. The battery will be empty overnight on both nights. Would you like to try it?

1. Charge to 100% and take a photo of the app.
2. After 8 pm AEST, discharge to the grid until it stops, then leave the battery off for two hours.
3. Repeat on a second night, then download the detailed (NEM12) file.

## 5. Keep the results

Keep one row per site in `field-test/tests.csv`. The columns are in the [data plan](DATA_PLAN.md#using-the-register).

```
uv run sunledger meter-study field-test/tests.csv    # results; the go or stop tally is for home tests
uv run sunledger register add field-test/tests.csv   # keeps consented results and prints each receipt
```

**Never commit real meter files:** they show when people are home. Git ignores the `field-test/` folder.
