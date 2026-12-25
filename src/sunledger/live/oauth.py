"""OAuth 2.0 authorization-code flow with refresh, for owner-consented OEM APIs.
Secrets come from environment variables; rotated tokens are saved under data/tokens (git-ignored)."""

from __future__ import annotations

import base64
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

TESLA_FLEET = "https://fleet-api.prd.na.vn.cloud.tesla.com"  # NA region also serves Asia-Pacific (incl. AU)


@dataclass(frozen=True)
class Provider:
    name: str
    authorize_url: str
    token_url: str
    scopes: tuple[str, ...] = ()
    authorize_params: dict[str, str] = field(default_factory=dict)
    exchange_params: dict[str, str] = field(default_factory=dict)  # extra fields on the code exchange only
    encoding: Literal["form", "json", "query"] = "form"
    basic_auth: bool = False  # client ID and secret in an HTTP Basic header instead of the body


PROVIDERS: dict[str, Provider] = {
    # https://api-docs.solaredge.com (Monitoring API v2, OAuth "Site Access"); token calls take a JSON body
    "solaredge": Provider("solaredge", "https://connect.solaredge.com/authorize",
                          "https://monitoringapi.solaredge.com/v2/oauth2/token", ("SITE_DATA", "DEVICE_DATA"),
                          encoding="json"),
    # https://developer-v4.enphase.com/docs/quickstart.html: parameters in the query, Basic client auth
    "enphase": Provider("enphase", "https://api.enphaseenergy.com/oauth/authorize",
                        "https://api.enphaseenergy.com/oauth/token", authorize_params={"response_type": "code"},
                        encoding="query", basic_auth=True),
    # https://developer.tesla.com/docs/fleet-api/authentication/third-party-tokens (read-only energy scope)
    "tesla": Provider("tesla", "https://auth.tesla.com/oauth2/v3/authorize",
                      "https://fleet-auth.prd.vn.cloud.tesla.com/oauth2/v3/token",
                      ("openid", "offline_access", "energy_device_data"), {"response_type": "code"},
                      {"audience": TESLA_FLEET}),
    # https://developer.sma.de/api-access-control (offline_access gives a persistent refresh token)
    "sma": Provider("sma", "https://auth.smaapis.de/oauth2/auth", "https://auth.smaapis.de/oauth2/token",
                    ("offline_access",), {"response_type": "code"}),
}


def require_env(name: str) -> str:
    if value := os.getenv(name):
        return value
    raise SystemExit(f"Missing environment variable {name}: copy .env.example to .env and fill it in")


class OAuthSession:
    """Holds one provider's tokens; refreshes before expiry and persists rotated refresh tokens."""

    LEEWAY_S = 120

    def __init__(self, provider: Provider, tokens_dir: Path) -> None:
        self.provider = provider
        prefix = provider.name.upper()
        self.client_id = require_env(f"{prefix}_CLIENT_ID")
        self.client_secret = require_env(f"{prefix}_CLIENT_SECRET")
        self.redirect_uri = require_env(f"{prefix}_REDIRECT_URI")
        self.store = tokens_dir / f"{provider.name}.json"

    def authorize_url(self, state: str) -> str:
        params = {"client_id": self.client_id, "redirect_uri": self.redirect_uri, "state": state,
                  **self.provider.authorize_params}
        if self.provider.scopes:
            params["scope"] = " ".join(self.provider.scopes)
        return f"{self.provider.authorize_url}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}"

    def exchange(self, pasted: str, state: str) -> None:
        """Swap the code from the pasted redirect URL (or the bare code) for tokens."""
        query = urllib.parse.parse_qs(urllib.parse.urlparse(pasted.strip()).query)
        if "error" in query:
            raise SystemExit(f"Authorisation refused: {query['error'][0]}")
        if query.get("state", [state])[0] != state:  # SolarEdge omits state; others must echo it
            raise SystemExit("State mismatch: start the connect step again")
        code = query["code"][0] if "code" in query else pasted.strip()
        self._token_request({"grant_type": "authorization_code", "code": code, "redirect_uri": self.redirect_uri,
                             **self.provider.exchange_params})

    def headers(self) -> dict[str, str]:
        tokens = self._load()
        if tokens.get("expires_at", 0) - self.LEEWAY_S < time.time():
            tokens = self.refresh()
        return {"Authorization": f"Bearer {tokens['access_token']}"}

    def refresh(self) -> dict[str, Any]:
        refresh_token = self._load().get("refresh_token")
        if not refresh_token:
            raise SystemExit(f"No refresh token for {self.provider.name}: run `sunledger connect` again")
        return self._token_request({"grant_type": "refresh_token", "refresh_token": refresh_token})

    def _token_request(self, fields: dict[str, str]) -> dict[str, Any]:
        p = self.provider
        headers = {"Accept": "application/json"}
        if p.basic_auth:
            pair = f"{self.client_id}:{self.client_secret}".encode()
            headers["Authorization"] = f"Basic {base64.b64encode(pair).decode()}"
        else:
            fields = {**fields, "client_id": self.client_id, "client_secret": self.client_secret}
        url, data = p.token_url, b""
        if p.encoding == "query":
            url = f"{url}?{urllib.parse.urlencode(fields)}"
        elif p.encoding == "json":
            data, headers["Content-Type"] = json.dumps(fields).encode(), "application/json"
        else:
            data, headers["Content-Type"] = urllib.parse.urlencode(fields).encode(), "application/x-www-form-urlencoded"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method="POST"),
                                        timeout=30) as resp:
                body = json.load(resp)
        except urllib.error.HTTPError as err:
            raise SystemExit(f"{p.name} token request failed ({err.code}): "
                             f"{err.read().decode('utf-8', 'replace')[:300]}") from err
        tokens = {
            "access_token": body["access_token"],
            # Refresh tokens rotate (SolarEdge, Tesla, Enphase): keep the newest, else the one we had.
            "refresh_token": body.get("refresh_token") or self._stored().get("refresh_token"),
            "expires_at": time.time() + float(body.get("expires_in") or 3600),
        }
        self._save(tokens)
        return tokens

    def _stored(self) -> dict[str, Any]:
        return json.loads(self.store.read_text(encoding="utf-8")) if self.store.exists() else {}

    def _load(self) -> dict[str, Any]:
        if not self.store.exists():
            raise SystemExit(f"Not connected to {self.provider.name}: run `sunledger connect {self.provider.name}`")
        return self._stored()

    def _save(self, tokens: dict[str, Any]) -> None:
        self.store.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.store.with_suffix(".tmp")
        tmp.touch(mode=0o600)  # tokens open the owner's account: this user only
        tmp.write_text(json.dumps(tokens), encoding="utf-8")
        tmp.replace(self.store)  # atomic on Windows too: a lost rotated token means re-consent


def new_state() -> str:
    return secrets.token_urlsafe(16)
