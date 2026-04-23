"""SF Express Open Platform — environment URLs and HTTP settings."""

import os
from typing import Literal

SFEnv = Literal["sandbox", "prod"]

DEFAULT_OAUTH_URLS: dict[SFEnv, str] = {
    "sandbox": "https://sfapi-sbox.sf-express.com/oauth2/accessToken",
    "prod": "https://sfapi.sf-express.com/oauth2/accessToken",
}

DEFAULT_STD_SERVICE_URLS: dict[SFEnv, str] = {
    "sandbox": "https://sfapi-sbox.sf-express.com/std/service",
    "prod": "https://sfapi.sf-express.com/std/service",
}


def get_sf_env() -> SFEnv:
    raw = (os.environ.get("SF_ENV") or "sandbox").strip().lower()
    if raw in ("production", "prod", "live"):
        return "prod"
    return "sandbox"


def http_timeout_seconds() -> float:
    raw = os.environ.get("SF_HTTP_TIMEOUT_SECONDS", "30")
    try:
        return max(1.0, float(raw))
    except ValueError:
        return 30.0


def oauth_token_url(env: SFEnv | None = None) -> str:
    override = (os.environ.get("SF_OAUTH_URL") or "").strip()
    if override:
        return override
    e = env or get_sf_env()
    return DEFAULT_OAUTH_URLS[e]


def std_service_url(env: SFEnv | None = None) -> str:
    override = (os.environ.get("SF_STD_SERVICE_URL") or "").strip()
    if override:
        return override
    e = env or get_sf_env()
    return DEFAULT_STD_SERVICE_URLS[e]
