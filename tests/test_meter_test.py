from datetime import datetime, timedelta
from pathlib import Path

import pytest

from sunledger import meter_test

EXAMPLES = Path(__file__).parents[1] / "examples"
QUOTE = 13.5


def nem12(*gave_kwh: float, load_kw: float = 0.4) -> list[str]:
    """A made-up home with steady power use. Each night from midnight the battery gives this much, at 5 kW."""
    days = len(gave_kwh) + 2
    slots = 48 * days
    use, out = [load_kw / 2] * slots, [0.0] * slots
    for night, left in enumerate(gave_kwh, 1):
        slot = night * 48
        while left > 1e-9:
            step = min(left, 2.5)
            use[slot], out[slot] = max(load_kw / 2 - step, 0), max(step - load_kw / 2, 0)
            left, slot = left - step, slot + 1
    rows = ["100,NEM12,202601010000,TEST,TEST"]
    for name, reads in (("E1", use), ("B1", out)):
        rows.append(f"200,TEST,E1B1,1,{name},,METER,KWH,30,")
        for day in range(days):
            values = ",".join(f"{v:.3f}" for v in reads[day * 48 : day * 48 + 48])
            rows.append(f"300,2026120{day + 1},{values},A,,,20261210000000,")
    return [*rows, "900"]


@pytest.mark.parametrize(("share", "verdict"), [(1.0, "meets"), (0.9, "close"), (0.7, "short"), (1.3, "unclear")])
def test_verdict_follows_what_the_battery_gave(share: float, verdict: str) -> None:
    result = meter_test.assess(nem12(*[QUOTE * share] * 3), QUOTE, started_full=True)
    assert result.verdict == verdict
    assert result.ratio == pytest.approx(share, abs=0.015)


def test_one_night_is_never_enough() -> None:
    assert meter_test.assess(nem12(QUOTE), QUOTE, started_full=True).verdict == "unclear"


def test_one_odd_night_is_left_out() -> None:
    result = meter_test.assess(nem12(QUOTE, 9, QUOTE), QUOTE, started_full=True)
    assert (result.verdict, result.repeats) == ("meets", 1)


def test_three_different_nights_give_no_answer() -> None:
    assert meter_test.assess(nem12(13, 11, 9), QUOTE, started_full=True).verdict == "unclear"


def test_short_needs_proof_of_a_full_start() -> None:
    result = meter_test.assess(nem12(*[QUOTE * 0.7] * 3), QUOTE, started_full=False)
    assert result.verdict == "unclear"
    assert meter_test.NOTE_FULL in result.notes


def test_a_repeated_day_replaces_the_first_copy() -> None:
    lines = nem12(QUOTE)
    assert meter_test.read_nem12(lines + lines)[1] == meter_test.read_nem12(lines)[1]


def test_a_day_with_no_export_reading_is_not_treated_as_zero() -> None:
    lines = nem12(QUOTE)
    lines.pop(-2)  # the last day of the export channel
    assert meter_test.read_nem12(lines)[2]


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ([], "No interval readings"),
        ([line for i, line in enumerate(nem12(QUOTE)) if i not in range(1, 5)], "no main grid-use"),
        ([line[:60] if line.startswith("300") else line for line in nem12(QUOTE)], "damaged"),
        (nem12(QUOTE) + [line.replace("TEST", "OTHER") for line in nem12(QUOTE)], "more than one meter"),
    ],
)
def test_unusable_files_say_why(lines: list[str], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        meter_test.read_nem12(lines)


def test_business_sample_with_given_times() -> None:
    lines = (EXAMPLES / "business-test-sample.csv").read_text().splitlines()
    first = datetime(2026, 12, 8, tzinfo=meter_test.AEST)
    windows = [(first + timedelta(days=d), first + timedelta(days=d, hours=2)) for d in range(3)]
    assert meter_test.assess(lines, 40, started_full=True, windows=windows).verdict == "meets"
