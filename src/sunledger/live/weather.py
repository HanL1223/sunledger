"""Real daily plane-of-array irradiance from Open-Meteo (free, no key; non-commercial use, CC BY 4.0).
Historical Forecast API: https://open-meteo.com/en/docs/historical-forecast-api (2022 onwards, up to today)."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Any

from sunledger.adapters import ApiRequest
from sunledger.adapters.transport import HttpTransport

OPEN_METEO = "https://historical-forecast-api.open-meteo.com"


def poa_request(lat: float, lon: float, tz: str, start: date, end: date, tilt: float, azimuth: float) -> ApiRequest:
    """Hourly global tilted irradiance (W/m2, mean of the preceding hour). Azimuth: 0 = S, 180 = N."""
    return ApiRequest("weather", "/v1/forecast", {
        "latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}", "timezone": tz,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "hourly": "global_tilted_irradiance", "tilt": f"{tilt:g}", "azimuth": f"{azimuth:g}",
    })


def daily_poa(body: dict[str, Any], postcode: str) -> list[dict[str, Any]]:
    """Sum complete days of hourly W/m2 into kWh/m2/day, the shape of raw.weather_daily."""
    hourly = body.get("hourly") or {}
    totals: dict[str, list[float]] = defaultdict(list)
    for stamp, value in zip(hourly.get("time") or [], hourly.get("global_tilted_irradiance") or [], strict=True):
        if value is not None:
            totals[stamp[:10]].append(value)
    return [{"postcode": postcode, "date": day, "irradiance_kwh_m2": round(sum(vals) / 1000, 3)}
            for day, vals in sorted(totals.items()) if len(vals) >= 23]  # 23: DST days are an hour short


def fetch_poa(lat: float, lon: float, tz: str, start: date, end: date, tilt: float, azimuth: float,
              postcode: str) -> list[dict[str, Any]]:
    transport = HttpTransport(OPEN_METEO, dict, min_interval=0.2)
    return daily_poa(transport.get(poa_request(lat, lon, tz, start, end, tilt, azimuth)), postcode)
