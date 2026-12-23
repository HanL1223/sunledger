# SunLedger field test kit

Everything needed to test 30 real homes in six weeks. The go or stop rules are in the [business review](BUSINESS_REVIEW.md#the-test-six-weeks-under-a500).

## 1. Who to ask

- Homes with a battery, a smart meter and permission to export. Start in Victoria, where the meter download is easiest.
- Mix brands and installers. **Do not only ask people who are already unhappy**, or the result will look worse than it is. Record how you found each home.
- Leave out homes on life support, on a plan that bars battery exports, or in a virtual power plant that has not agreed.

## 2. Message to owners

> Hi [name], I'm testing a simple way to check whether a home battery holds what was quoted. You charge it full, let it empty to the grid after dark on two nights, then send me your smart meter file. It takes about 20 minutes of your time, and you get your result free. The battery will be empty overnight on both nights. Would you like to try it?

## 3. What the owner agrees to

Get a yes in writing before accepting a file. This is plain wording to start from, not legal advice.

> I agree that SunLedger may use my smart meter file and battery details to test my battery and send me the result. It may count my result, without my name, address or meter number, in totals across all homes. It will not sell my file or share it. I can ask for it to be deleted at any time.

## 4. Steps for each home

1. Record the brand, model, install date, **usable** kWh on the quote, any reserve setting, and how you found the home.
2. The owner charges to 100% and takes a photo of the app.
3. After 8 pm AEST, they discharge to the grid until it stops, then leave the battery off for two hours.
4. They repeat it on a second night.
5. They download the detailed (NEM12) file and send it.
6. Send them the summary from *Test a battery* in the demo.

## 5. Keep the tally

Keep one row per home in `field-test/homes.csv`, next to the files:

```csv
home,file,quoted_kwh,reserve_pct,started_full
Home 1,home-1.csv,13.5,0,yes
```

```
uv run sunledger meter-study field-test/homes.csv
```

It prints each home, the totals and the decision. Try it with `examples/meter-study-sample.csv`. **Never commit real meter files:** they show when people are home. Git ignores the `field-test/` folder.

## 6. Installer call (15 minutes)

1. When did a customer last say their battery holds less than promised? What did it cost you?
2. How did you settle it? What proof did you have?
3. Show the result page. What would you do with this?
4. "Twenty tests are A$20 each, paid up front. Do you want them?"

Only a payment counts as a yes.
