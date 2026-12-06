"""Live variants of the source adapters: real endpoints, auth and pacing, same raw payload contract.
Where a real response differs from what staging reads, the adapter reshapes it (see mapping.py)."""

from __future__ import annotations

import os
import ssl
import uuid
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any, ClassVar
from zoneinfo import ZoneInfo

from sunledger.adapters import ApiRequest, Connection, RawPayload, SourceAdapter
from sunledger.adapters.base import month_windows, week_windows
from sunledger.adapters.cdr import CdrEnergyAdapter
from sunledger.adapters.enphase import EnphaseAdapter
from sunledger.adapters.sma import SmaAdapter
from sunledger.adapters.solaredge import SolarEdgeAdapter
from sunledger.adapters.tesla import TeslaAdapter
from sunledger.adapters.transport import ApiError, HttpTransport
from sunledger.live import mapping
from sunledger.live.oauth import PROVIDERS, OAuthSession, require_env

AEST = timedelta(hours=10)


class LiveMixin:
    append_only: ClassVar[frozenset[str]] = frozenset()  # endpoints whose history only exists in our archive


class SolarEdgeV2Adapter(LiveMixin, SolarEdgeAdapter):
    """Monitoring API v2 (V1 and its site API keys were retired on 3 Nov 2026).
    Endpoints and limits: https://api-docs.solaredge.com (DAY = 1 month per call, HOUR = 24 h, last 12 months)."""

    base_url = "https://monitoringapi.solaredge.com/v2"

    def plan(self, conn: Connection, start: date, end: date) -> Iterator[ApiRequest]:
        site, tz = conn.external_id, ZoneInfo(conn.timezone)
        yield ApiRequest("details", f"/sites/{site}")
        for lo, hi in month_windows(start, end):
            span = _span(lo, hi, tz)
            yield ApiRequest("energy", f"/sites/{site}/energy", {"resolution": "DAY", "unit": "WH", **span})
            yield ApiRequest("meters", f"/sites/{site}/meters/telemetry", {"resolution": "DAY", **span})
        day = max(start, end - timedelta(days=364))
        while day <= end:
            yield ApiRequest("storage", f"/sites/{site}/storage/telemetry", {"resolution": "HOUR", **_span(day, day, tz)})
            day += timedelta(days=1)

    def extract(self, conn: Connection, start: date, end: date) -> Iterator[RawPayload]:
        tz = ZoneInfo(conn.timezone)
        got: dict[str, list[tuple[ApiRequest, dict[str, Any]]]] = defaultdict(list)
        for request in self.plan(conn, start, end):
            try:
                got[request.endpoint].append((request, self.transport.get(request)))
            except ApiError as err:  # storage calls come last; a PV-only site or no DEVICE_DATA scope ends here
                if request.endpoint != "storage" or err.status not in (403, 404):
                    raise
                print(f"      battery data refused ({err.status}): landing solar and meter data only")
                break
        yield _payload(self, conn, "details", {}, got["details"][0][1])
        for (req, energy), (_, meters) in zip(got["energy"], got["meters"], strict=True):
            yield _payload(self, conn, "energy_details", req.params, mapping.solaredge_energy_details(energy, meters, tz))
        by_day = {date.fromisoformat(req.params["from"][:10]): body for req, body in got["storage"]}
        counters = mapping.Counters()
        for lo, hi in week_windows(min(by_day, default=end), end):
            if days := [by_day[d] for d in sorted(by_day) if lo <= d <= hi]:
                yield _payload(self, conn, "storage_data", {"from": lo.isoformat(), "to": hi.isoformat()},
                               mapping.solaredge_storage_data(days, tz, counters))


class EnphaseLiveAdapter(LiveMixin, EnphaseAdapter):
    """Enphase API v4: https://developer-v4.enphase.com/docs.html (battery telemetry: max one week per call)."""

    def plan(self, conn: Connection, start: date, end: date) -> Iterator[ApiRequest]:
        for request in super().plan(conn, start, end):
            if request.endpoint == "battery_telemetry":  # start weeks at 15:00 AEST so no window is split
                lo = datetime.fromtimestamp(int(request.params["start_at"]), UTC).date()
                start_at = int((datetime.combine(lo, time(15), tzinfo=UTC) - AEST).timestamp())
                request = replace(request, params={**request.params, "start_at": str(start_at)})
            yield request

    def extract(self, conn: Connection, start: date, end: date) -> Iterator[RawPayload]:
        for request in self.plan(conn, start, end):
            try:
                body = self.transport.get(request)
            except ApiError as err:  # battery telemetry may sit outside the free Watt plan
                if request.endpoint == "battery_telemetry" and err.status in (401, 403):
                    print(f"      battery telemetry refused ({err.status}): landing energy only, no SoH")
                    return
                raise
            if request.endpoint == "battery_telemetry":
                body = mapping.enphase_battery_windows(body)
            yield _payload(self, conn, request.endpoint, request.params, body)


class TeslaLiveAdapter(LiveMixin, TeslaAdapter):
    """Fleet API energy endpoints: https://developer.tesla.com/docs/fleet-api/endpoints/energy.
    live_status is a snapshot, so each run archives one capture (poll at 06:00 and 15:00 for SoH)."""

    append_only = frozenset({"live_status"})

    def plan(self, conn: Connection, start: date, end: date) -> Iterator[ApiRequest]:
        for request in super().plan(conn, start, end):
            if request.endpoint != "live_status":
                yield request
        yield ApiRequest("live_status", f"/api/1/energy_sites/{conn.external_id}/live_status")

    def extract(self, conn: Connection, start: date, end: date) -> Iterator[RawPayload]:
        for payload in super().extract(conn, start, end):
            if payload.endpoint == "live_status":
                body = mapping.tesla_capture(payload.body, ZoneInfo(conn.timezone), payload.fetched_at)
                payload = replace(payload, body=body, params={"captured_at": body["captures"][0]["captured_at"]})
            yield payload


class SmaLiveAdapter(LiveMixin, SmaAdapter):
    """SMA Monitoring API. Set and period names follow the synthetic model and are NOT yet checked
    against SMA's Swagger (https://sandbox.smaapis.de/monitoring/index.html): verify in the sandbox first."""


class CdrLiveAdapter(LiveMixin, CdrEnergyAdapter):
    """CDS 'Get Usage For Service Point', called through an accredited CDR provider; follows meta.totalPages."""

    def extract(self, conn: Connection, start: date, end: date) -> Iterator[RawPayload]:
        for first in super().extract(conn, start, end):
            yield first
            pages = int((first.body.get("meta") or {}).get("totalPages") or 1)
            for page in range(2, pages + 1):
                request = ApiRequest(first.endpoint, f"/energy/electricity/servicepoints/{conn.external_id}/usage",
                                     {**first.params, "page": str(page)})
                yield replace(first, params=request.params, body=self.transport.get(request),
                              fetched_at=datetime.now(UTC))


def _span(lo: date, hi: date, tz: ZoneInfo) -> dict[str, str]:
    """Site-local day bounds with offset (v2 rejects date-times without a time zone)."""
    start = datetime.combine(lo, time(0), tzinfo=tz)
    end = datetime.combine(hi, time(23, 59, 59), tzinfo=tz)
    return {"from": start.isoformat(), "to": end.isoformat()}


def _payload(adapter: SourceAdapter, conn: Connection, endpoint: str, params: dict[str, str],
             body: dict[str, Any]) -> RawPayload:
    return RawPayload(source=adapter.source, connection_id=conn.connection_id, site_id=conn.site_id,
                      endpoint=endpoint, params=params, fetched_at=datetime.now(UTC), body=body)


# Seconds between calls: SolarEdge free tier and Enphase Watt allow 10/min; Tesla energy data is
# capped at 1 request per site per 5 min; SMA throttles per 5-minute window without Retry-After.
DEFAULT_PACE_S = {"solaredge": 6.5, "enphase": 6.5, "tesla": 300.0, "sma": 3.0, "cdr": 1.0}
LIVE_ADAPTERS: dict[str, type[SourceAdapter]] = {
    "solaredge": SolarEdgeV2Adapter, "enphase": EnphaseLiveAdapter, "tesla": TeslaLiveAdapter, "sma": SmaLiveAdapter,
}


def live_adapter(source: str, tokens_dir: Path) -> SourceAdapter:
    """Adapter wired to the real API with its documented auth and pacing."""
    pace = float(os.getenv(f"{source.upper()}_MIN_INTERVAL_S") or DEFAULT_PACE_S.get(source, 1.0))
    if source == "cdr":
        return CdrLiveAdapter(_cdr_transport(pace))
    if source not in LIVE_ADAPTERS:
        raise SystemExit(f"No live API for '{source}' yet (partner-gated or developer review): see docs/REAL_DATA.md")
    session = OAuthSession(PROVIDERS[source], tokens_dir)
    if not session.store.exists():
        raise SystemExit(f"Not connected to {source}: run `uv run --env-file .env sunledger connect {source}` first")
    extra = {"key": require_env("ENPHASE_API_KEY")} if source == "enphase" else {}  # v4 app key on every call
    adapter_cls = LIVE_ADAPTERS[source]
    return adapter_cls(HttpTransport(adapter_cls.base_url, lambda: {**session.headers(), **extra},
                                     min_interval=pace, on_unauthorized=session.refresh))


def _cdr_transport(pace: float) -> HttpTransport:
    """CDR calls go to a data holder over mutual TLS with the accredited person's certificate."""
    token, version = require_env("CDR_ACCESS_TOKEN"), os.getenv("CDR_USAGE_VERSION", "1")
    context = ssl.create_default_context()
    if cert := os.getenv("CDR_CLIENT_CERT"):
        context.load_cert_chain(cert, os.getenv("CDR_CLIENT_KEY") or None)

    def headers() -> dict[str, str]:
        return {"Authorization": f"Bearer {token}", "x-v": version, "x-fapi-interaction-id": str(uuid.uuid4())}

    return HttpTransport(require_env("CDR_BASE_URL"), headers, min_interval=pace, context=context)
