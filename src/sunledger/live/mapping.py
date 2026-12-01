"""Reshape live API responses into the payload shapes the dbt staging models already read.
Each reshaped body keeps the untouched response under "verbatim", so raw payloads stay replayable."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

AEST_S = 10 * 3600  # staging decodes Enphase epochs with a fixed +10:00 offset
WH_PER_UNIT = {"WH": 1.0, "KWH": 1_000.0, "MWH": 1_000_000.0}
MIN_SOE_FOR_CAPACITY = 20.0  # remaining / SoE is too noisy near empty to report pack capacity


def to_local(timestamp: str, tz: ZoneInfo) -> datetime:
    """V2 timestamps may be UTC ("Z", parsed natively on 3.11+) or offset; naive ones are site-local."""
    dt = datetime.fromisoformat(timestamp)
    return dt.astimezone(tz) if dt.tzinfo else dt.replace(tzinfo=tz)


def _series(metric: dict[str, Any] | None, tz: ZoneInfo) -> dict[datetime, float]:
    if not metric:
        return {}
    factor = WH_PER_UNIT.get(str(metric.get("unit", "")).upper(), 1.0)
    return {to_local(v["timestamp"], tz): v["value"] * factor
            for v in metric.get("values") or [] if v.get("value") is not None}


# SolarEdge Monitoring API v2 -> v1-shaped energyDetails / storageData --------------------------


def solaredge_energy_details(energy: dict[str, Any], meters: dict[str, Any], tz: ZoneInfo) -> dict[str, Any]:
    """Site production (/energy) plus grid meters (/meters/telemetry), DAY resolution, in Wh."""
    daily: dict[str, dict[date, float]] = defaultdict(lambda: defaultdict(float))
    for t, wh in _series(energy, tz).items():
        daily["Production"][t.date()] += wh
    for meter in (meters.get("meters") or {}).values():
        for v1_name, v2_name in (("Purchased", "importEnergy"), ("FeedIn", "exportEnergy"),
                                 ("Consumption", "consumptionEnergy")):
            for t, wh in _series(meter.get(v2_name), tz).items():
                daily[v1_name][t.date()] += wh
    days = sorted({d for series in daily.values() for d in series})
    return {
        "energyDetails": {"timeUnit": "DAY", "unit": "Wh", "meters": [
            {"type": name, "values": [
                {"date": f"{d} 00:00:00", **({"value": round(series[d], 1)} if d in series else {})} for d in days
            ]} for name, series in daily.items()
        ]},
        "verbatim": {"energy": energy, "meters": meters},
    }


@dataclass
class _Hour:
    charge_wh: float = 0.0
    discharge_wh: float = 0.0
    remaining_wh: float = 0.0
    capacity_wh: float | None = 0.0  # None once any battery's capacity is unknown this hour
    soe_pct: list[float] = field(default_factory=list)


@dataclass
class Counters:
    """Running charge/discharge totals: storageData's lifetime counters, rebuilt from hourly energy."""
    charged_wh: float = 0.0
    discharged_wh: float = 0.0


def _storage_hours(responses: Iterable[dict[str, Any]], tz: ZoneInfo) -> tuple[dict[datetime, _Hour], list[str]]:
    hours: dict[datetime, _Hour] = defaultdict(_Hour)
    serials: list[str] = []
    for resp in responses:
        for serial, battery in (resp.get("storage") or {}).items():
            serials += [serial] if serial not in serials else []
            remaining = _series(battery.get("remainingEnergy"), tz)
            for t, wh in _series(battery.get("chargeEnergy"), tz).items():
                hours[t].charge_wh += wh
            for t, wh in _series(battery.get("dischargeEnergy"), tz).items():
                hours[t].discharge_wh += wh
            for t, pct in _series(battery.get("stateOfEnergy"), tz).items():
                h = hours[t]
                h.soe_pct.append(pct)
                if h.capacity_wh is not None and t in remaining and pct >= MIN_SOE_FOR_CAPACITY:
                    h.remaining_wh += remaining[t]
                    h.capacity_wh += remaining[t] / (pct / 100)
                else:
                    h.capacity_wh = None
    return hours, serials


def solaredge_storage_data(responses: list[dict[str, Any]], tz: ZoneInfo, counters: Counters) -> dict[str, Any]:
    """HOUR storage telemetry -> the 06:00 / 15:00 samples int_solaredge__daily expects.
    Counters are read at the start of each sampled hour and must run across the whole backfill."""
    hours, serials = _storage_hours(responses, tz)
    telemetries = []
    for t in sorted(hours):
        h = hours[t]
        if t.hour in (6, 15) and h.soe_pct:
            sample: dict[str, Any] = {
                "timeStamp": f"{t:%Y-%m-%d %H}:00:00",
                "stateOfCharge": round(h.remaining_wh / h.capacity_wh * 100 if h.capacity_wh
                                       else sum(h.soe_pct) / len(h.soe_pct), 1),
                "lifeTimeEnergyCharged": round(counters.charged_wh),
                "lifeTimeEnergyDischarged": round(counters.discharged_wh),
            }
            if h.capacity_wh:
                sample["fullPackEnergyAvailable"] = round(h.capacity_wh)
            telemetries.append(sample)
        counters.charged_wh += h.charge_wh
        counters.discharged_wh += h.discharge_wh
    return {
        "storageData": {"batteryCount": len(serials), "batteries": [{
            "serialNumber": ",".join(serials), "telemetryCount": len(telemetries), "telemetries": telemetries,
        }] if serials else []},
        "verbatim": responses,
    }


# Enphase API v4 /telemetry/battery -> two windows a day ------------------------------------------


def _window_end(end_at: int) -> int:
    """Window an interval belongs to, in fixed AEST: (06:00, 15:00] charge, (15:00, 06:00] discharge."""
    day, second = divmod(end_at + AEST_S, 86_400)
    if second <= 6 * 3600:
        boundary = 6 * 3600
    elif second <= 15 * 3600:
        boundary = 15 * 3600
    else:
        boundary = 86_400 + 6 * 3600
    return day * 86_400 + boundary - AEST_S


def enphase_battery_windows(body: dict[str, Any]) -> dict[str, Any]:
    """5/15-minute intervals -> one interval ending 15:00 and one ending 06:00 (int_enphase__daily)."""
    windows: dict[int, dict[str, Any]] = {}
    for item in sorted(body.get("intervals") or [], key=lambda i: i["end_at"]):
        w = windows.setdefault(_window_end(item["end_at"]), {"charge": 0.0, "discharge": 0.0, "soc": None,
                                                              "devices": None})
        w["charge"] += (item.get("charge") or {}).get("enwh") or 0
        w["discharge"] += (item.get("discharge") or {}).get("enwh") or 0
        soc = item.get("soc") or {}
        if soc.get("percent") is not None:
            w["soc"] = soc["percent"]  # sorted, so the window ends on its last reading
        devices = soc.get("devices_reporting")
        if devices is not None:
            w["devices"] = devices if w["devices"] is None else min(w["devices"], devices)
    intervals = [{
        "end_at": end, "charge": {"enwh": round(w["charge"]), "devices_reporting": w["devices"]},
        "discharge": {"enwh": round(w["discharge"]), "devices_reporting": w["devices"]},
        "soc": {"percent": w["soc"], "devices_reporting": w["devices"]},
    } for end, w in sorted(windows.items())]
    return {**{k: v for k, v in body.items() if k != "intervals"}, "intervals": intervals, "verbatim": body}


# Tesla Fleet API live_status -> archived capture ----------------------------------------------


def tesla_capture(body: dict[str, Any], tz: ZoneInfo, now: datetime) -> dict[str, Any]:
    """live_status has no history: each poll becomes one capture in site-local time."""
    response = body.get("response") or {}
    stamp = to_local(response["timestamp"], tz) if response.get("timestamp") else now.astimezone(tz)
    return {"captures": [{"captured_at": stamp.isoformat(timespec="seconds"), "response": response}]}
