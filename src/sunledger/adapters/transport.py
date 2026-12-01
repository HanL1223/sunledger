"""Transports: fixture files for the offline demo, HTTPS for live API calls."""

from __future__ import annotations

import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from email.message import Message
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

from sunledger.adapters.base import ApiRequest


class FixtureTransport:
    """Serves recorded (here: synthesised) API responses from disk."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def get(self, request: ApiRequest) -> dict[str, Any]:
        return json.loads((self.root / request.fixture_key).read_text(encoding="utf-8"))

    def put(self, request: ApiRequest, body: dict[str, Any]) -> None:
        path = self.root / request.fixture_key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(body, separators=(",", ":")), encoding="utf-8")


class ApiError(RuntimeError):
    def __init__(self, status: int, url: str, detail: str) -> None:
        super().__init__(f"HTTP {status} from {url.split('?')[0]}: {detail[:300]}")
        self.status = status


class HttpTransport:
    """HTTPS JSON client: pluggable auth headers, request pacing, back-off on 429/5xx, one refresh on 401."""

    RETRYABLE = frozenset({429, 500, 502, 503, 504})
    MAX_WAIT_S = 900  # a longer Retry-After means a quota is spent (e.g. monthly credits): stop, don't hang

    def __init__(self, base_url: str, auth: Callable[[], dict[str, str]], *, min_interval: float = 0.0,
                 retries: int = 5, on_unauthorized: Callable[[], object] | None = None,
                 context: ssl.SSLContext | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth = auth
        self.min_interval = min_interval
        self.retries = retries
        self.on_unauthorized = on_unauthorized
        self.context = context
        self._last = 0.0

    def get(self, request: ApiRequest) -> dict[str, Any]:
        query = urllib.parse.urlencode(request.params)
        url = f"{self.base_url}{request.path}" + (f"?{query}" if query else "")
        refreshed = False
        for attempt in range(self.retries):
            self._pace()
            req = urllib.request.Request(url, headers={"Accept": "application/json", **self.auth()})
            try:
                with urllib.request.urlopen(req, timeout=60, context=self.context) as resp:
                    return json.load(resp)
            except urllib.error.HTTPError as err:
                detail = err.read().decode("utf-8", "replace")
                if err.code == 401 and self.on_unauthorized and not refreshed:
                    self.on_unauthorized()
                    refreshed = True
                    continue
                wait = _retry_after(err.headers, attempt)
                if err.code not in self.RETRYABLE or attempt == self.retries - 1 or wait > self.MAX_WAIT_S:
                    raise ApiError(err.code, url, detail) from err
            except (urllib.error.URLError, TimeoutError) as err:
                if attempt == self.retries - 1:
                    raise
                wait = 2.0 ** attempt
                print(f"      network error ({err}); retrying in {wait:.0f}s")
            time.sleep(wait)
        raise RuntimeError(f"gave up after {self.retries} attempts: {url}")

    def _pace(self) -> None:
        delay = self._last + self.min_interval - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self._last = time.monotonic()


def _retry_after(headers: Message, attempt: int) -> float:
    """Seconds to wait: Retry-After (seconds or HTTP date), RateLimit-Reset, else exponential back-off."""
    for name in ("Retry-After", "RateLimit-Reset"):
        value = headers.get(name)
        if value and value.strip().isdigit():
            return float(value)
        if value:
            try:
                return max(0.0, (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds())
            except (TypeError, ValueError):
                pass
    return 2.0 ** (attempt + 1)
