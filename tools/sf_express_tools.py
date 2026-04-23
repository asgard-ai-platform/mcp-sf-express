"""MCP tools for SF Express Open Platform."""

from __future__ import annotations

import os
from typing import Any, Optional, cast

from pydantic import Field
from pydantic.fields import FieldInfo

from app import mcp
from config.settings import SFEnv
from connectors.sf_express_client import normalize_oauth_result, request_oauth_access_token


def _val(value: Any) -> Any:
    """Coerce Pydantic FieldInfo to default when tools are invoked directly (tests)."""
    if isinstance(value, FieldInfo):
        default = value.default
        return None if default is ... else default
    return value


@mcp.tool()
def sf_request_access_token(
    partner_id: Optional[str] = Field(
        default=None,
        description="SF customer code (partnerID). Defaults to SF_PARTNER_ID env.",
    ),
    secret: Optional[str] = Field(
        default=None,
        description="SF check word (secret). Defaults to SF_SECRET env.",
    ),
    grant_type: str = Field(
        default="password",
        description="OAuth2 grant type for SF open platform (typically 'password').",
    ),
    env: Optional[str] = Field(
        default=None,
        description="Target environment: 'sandbox' or 'prod'. Defaults to SF_ENV (default sandbox).",
    ),
) -> dict[str, Any]:
    """Request an OAuth2 access token from SF Express (sandbox or production).

    Calls the real SF OAuth2 endpoint with application/x-www-form-urlencoded body.
    On invalid credentials the API still returns JSON with apiResultCode (e.g. A1011).
    """
    pid = cast(Optional[str], _val(partner_id)) or os.environ.get("SF_PARTNER_ID", "")
    sec = cast(Optional[str], _val(secret)) or os.environ.get("SF_SECRET", "")
    grant = cast(Optional[str], _val(grant_type)) or "password"
    env_raw = (
        cast(Optional[str], _val(env)) or os.environ.get("SF_ENV") or "sandbox"
    ).strip().lower()
    sf_env: SFEnv = "prod" if env_raw in ("production", "prod", "live") else "sandbox"

    body = request_oauth_access_token(
        partner_id=str(pid),
        secret=str(sec),
        grant_type=str(grant),
        env=sf_env,
    )
    return normalize_oauth_result(body)
