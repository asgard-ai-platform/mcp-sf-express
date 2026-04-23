"""HTTP client for SF Express Open Platform (OAuth2 and std/service calls)."""

from __future__ import annotations

import json
from typing import Any

import requests

from config.settings import SFEnv, get_sf_env, http_timeout_seconds, oauth_token_url, std_service_url

OAUTH_CONTENT_TYPE = "application/x-www-form-urlencoded;charset=UTF-8"


def request_oauth_access_token(
    partner_id: str,
    secret: str,
    *,
    grant_type: str = "password",
    env: SFEnv | None = None,
    timeout: float | None = None,
) -> dict[str, Any]:
    """Request an OAuth2 access token (SF `grantType=password` flow).

    POST form fields: partnerID, secret, grantType.

    Returns the parsed JSON body (success or SF error shape with apiResultCode).
    """
    e = env or get_sf_env()
    url = oauth_token_url(e)
    t = timeout if timeout is not None else http_timeout_seconds()
    data = {
        "partnerID": partner_id,
        "secret": secret,
        "grantType": grant_type,
    }
    response = requests.post(
        url,
        data=data,
        headers={"Content-Type": OAUTH_CONTENT_TYPE},
        timeout=t,
    )
    text = response.text.strip()
    try:
        body: dict[str, Any] = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"SF OAuth response is not JSON (HTTP {response.status_code}): {text[:500]}"
        ) from exc
    return body


def normalize_oauth_result(body: dict[str, Any]) -> dict[str, Any]:
    """Attach a small summary for MCP consumers without dropping raw fields."""
    code = body.get("apiResultCode")
    token = body.get("accessToken")
    return {
        **body,
        "_summary": {
            "success": bool(token),
            "api_result_code": code,
            "has_access_token": bool(token),
            "expires_in": body.get("expiresIn"),
        },
    }


def call_std_service(
    form: dict[str, str],
    *,
    env: SFEnv | None = None,
    timeout: float | None = None,
) -> dict[str, Any]:
    """POST form-encoded body to SF ``/std/service`` gateway.

    ``form`` must include ``partnerID``, ``requestID``, ``serviceCode``, ``timestamp``,
    ``msgData``, and either ``accessToken`` or ``msgDigest``.
    """
    e = env or get_sf_env()
    url = std_service_url(e)
    t = timeout if timeout is not None else http_timeout_seconds()
    response = requests.post(
        url,
        data=form,
        headers={"Content-Type": OAUTH_CONTENT_TYPE},
        timeout=t,
    )
    text = response.text.strip()
    try:
        body: dict[str, Any] = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"SF std/service response is not JSON (HTTP {response.status_code}): {text[:500]}"
        ) from exc
    return body
