import json
from datetime import date
from pathlib import Path

import pytest

from sunledger.catalog import LOCALITIES
from sunledger.synth.weather import irradiance_by_postcode

WEB = Path(__file__).parents[1] / "src" / "sunledger" / "web"


def test_every_demo_location_has_real_sunlight() -> None:
    sunlight = irradiance_by_postcode(date(2025, 8, 1), date(2026, 11, 19))
    assert {loc.postcode for loc in LOCALITIES} == set(sunlight)
    for series in sunlight.values():
        assert len(series) == 476
        assert all(0 < v < 10 for v in series.values())


def test_dates_without_sunlight_data_are_refused() -> None:
    with pytest.raises(ValueError, match="covers 2025-08-01"):
        irradiance_by_postcode(date(2024, 1, 1), date(2024, 2, 1))


def test_real_homes_are_whole_days_with_no_customer_number() -> None:
    for home in json.loads((WEB / "real_homes.json").read_text(encoding="utf-8")):
        assert set(home) == {"home", "about", "first_day", "net_kwh"}
        assert len(home["net_kwh"]) == 5 * 48
