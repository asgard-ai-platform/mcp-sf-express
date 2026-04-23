"""MCP tools for SF Express Open Platform."""

from __future__ import annotations

import os
from typing import Any, Optional, Union, cast

from pydantic import Field
from pydantic.fields import FieldInfo

from app import mcp
from config.settings import SFEnv
from connectors.sf_express_client import (
    call_std_service,
    normalize_oauth_result,
    request_oauth_access_token,
)
from connectors.sf_std_service import (
    DEFAULT_CREATE_ORDER_SERVICE_CODE,
    DEFAULT_QUERY_ORDER_SERVICE_CODE,
    build_std_service_form,
    compute_msg_digest,
    msg_data_from_mapping_or_str,
    new_request_id,
    normalize_std_service_result,
    timestamp_ms_string,
)


def _val(value: Any) -> Any:
    """Coerce Pydantic FieldInfo to default when tools are invoked directly (tests)."""
    if isinstance(value, FieldInfo):
        default = value.default
        return None if default is ... else default
    return value


def _parse_sf_env(env_raw: Optional[str]) -> SFEnv:
    s = (cast(Optional[str], _val(env_raw)) or os.environ.get("SF_ENV") or "sandbox")
    s = str(s).strip().lower()
    return "prod" if s in ("production", "prod", "live") else "sandbox"


def _std_auth_error(message: str) -> dict[str, Any]:
    return {
        "_error": {"code": "invalid_auth_params", "message": message},
        "_summary": {"success": False, "api_result_code": None},
    }


def _run_std_service(
    *,
    service_code: str,
    msg_data: str,
    partner_id: Optional[str],
    request_id: Optional[str],
    timestamp: Optional[str],
    access_token: Optional[str],
    msg_digest: Optional[str],
    check_word: Optional[str],
    digest_url_encode_first: bool,
    env: Optional[str],
) -> dict[str, Any]:
    pid = partner_id or os.environ.get("SF_PARTNER_ID", "")
    pid = str(pid).strip()
    if not pid:
        return _std_auth_error("partner_id is empty; set partner_id or SF_PARTNER_ID.")

    rid = (str(request_id).strip() if request_id else "") or new_request_id()
    ts = (str(timestamp).strip() if timestamp else "") or timestamp_ms_string()

    msg = str(msg_data)
    code = str(service_code).strip()
    if not code:
        return _std_auth_error("service_code is required.")

    tok = str(access_token).strip() if access_token else ""
    dig_in = str(msg_digest).strip() if msg_digest else ""
    cw = str(check_word).strip() if check_word else str(os.environ.get("SF_SECRET", "")).strip()

    sf_env = _parse_sf_env(env)

    access: str | None = None
    digest: str | None = None
    if tok:
        access = tok
    elif dig_in:
        digest = dig_in
    elif cw:
        digest = compute_msg_digest(msg, ts, cw, url_encode_first=digest_url_encode_first)
    else:
        return _std_auth_error(
            "Provide access_token, msg_digest, or check_word / SF_SECRET for std/service auth."
        )

    try:
        form = build_std_service_form(
            partner_id=pid,
            request_id=rid,
            service_code=code,
            timestamp=ts,
            msg_data=msg,
            access_token=access,
            msg_digest=digest,
        )
    except ValueError as exc:
        return _std_auth_error(str(exc))

    body = call_std_service(form, env=sf_env)
    out = normalize_std_service_result(body)
    out["_request"] = {
        "service_code": code,
        "request_id": rid,
        "timestamp": ts,
        "auth_mode": "accessToken" if access else "msgDigest",
        "digest_url_encode_first": digest_url_encode_first,
    }
    return out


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
    sf_env = _parse_sf_env(cast(Optional[str], _val(env)))

    body = request_oauth_access_token(
        partner_id=str(pid),
        secret=str(sec),
        grant_type=str(grant),
        env=sf_env,
    )
    return normalize_oauth_result(body)


@mcp.tool()
def sf_call_std_service(
    service_code: str = Field(description="SF API serviceCode for this call."),
    msg_data: str = Field(
        description="Business payload as JSON string for form field msgData.",
    ),
    partner_id: Optional[str] = Field(
        default=None,
        description="partnerID; defaults to SF_PARTNER_ID.",
    ),
    request_id: Optional[str] = Field(
        default=None,
        description="requestID; generated if omitted.",
    ),
    timestamp: Optional[str] = Field(
        default=None,
        description="Request timestamp string; defaults to millisecond epoch string.",
    ),
    access_token: Optional[str] = Field(
        default=None,
        description="OAuth accessToken for this call (mutually exclusive with msg_digest).",
    ),
    msg_digest: Optional[str] = Field(
        default=None,
        description="Precomputed msgDigest (mutually exclusive with access_token).",
    ),
    check_word: Optional[str] = Field(
        default=None,
        description="Check word for digest auth; defaults to SF_SECRET when access_token/msg_digest omitted.",
    ),
    digest_url_encode_first: bool = Field(
        default=True,
        description="If computing msgDigest, apply UTF-8 application/x-www-form-urlencoded style quoting before MD5+Base64 (community-documented; confirm with SF docs).",
    ),
    env: Optional[str] = Field(
        default=None,
        description="sandbox or prod; defaults to SF_ENV.",
    ),
) -> dict[str, Any]:
    """Generic SF Express `std/service` POST (form-encoded).

    Sends partnerID, requestID, serviceCode, timestamp, msgData, and either accessToken
    or msgDigest. If neither token nor digest is provided but check_word (or SF_SECRET)
    is available, msgDigest is computed from msgData, timestamp, and check_word.

    Returns parsed SF JSON plus `_summary`. This round does not guarantee business API
    success on sandbox; use responses for integration debugging.
    """
    return _run_std_service(
        service_code=str(cast(str, _val(service_code))),
        msg_data=str(cast(str, _val(msg_data))),
        partner_id=cast(Optional[str], _val(partner_id)),
        request_id=cast(Optional[str], _val(request_id)),
        timestamp=cast(Optional[str], _val(timestamp)),
        access_token=cast(Optional[str], _val(access_token)),
        msg_digest=cast(Optional[str], _val(msg_digest)),
        check_word=cast(Optional[str], _val(check_word)),
        digest_url_encode_first=bool(cast(bool, _val(digest_url_encode_first))),
        env=cast(Optional[str], _val(env)),
    )


@mcp.tool()
def sf_create_order(
    msg_data: Union[str, dict[str, Any]] = Field(
        description="Order payload: JSON object or JSON string for msgData.",
    ),
    service_code: str = Field(
        default=DEFAULT_CREATE_ORDER_SERVICE_CODE,
        description="Defaults to FOP_RECE_TL_CREATE_ORDER (from captured public docs); override if your contract uses another code (e.g. domestic EXP_RECE_CREATE_ORDER).",
    ),
    partner_id: Optional[str] = Field(default=None, description="Defaults to SF_PARTNER_ID."),
    request_id: Optional[str] = Field(default=None, description="Generated if omitted."),
    timestamp: Optional[str] = Field(default=None, description="Defaults to ms epoch string."),
    access_token: Optional[str] = Field(default=None),
    msg_digest: Optional[str] = Field(default=None),
    check_word: Optional[str] = Field(default=None, description="Defaults to SF_SECRET."),
    digest_url_encode_first: bool = Field(default=True),
    env: Optional[str] = Field(default=None),
) -> dict[str, Any]:
    """Create an order via `std/service` using the configured create-order serviceCode.

    Thin wrapper over `sf_call_std_service` with payload handling for msgData.
    """
    raw = _val(msg_data)
    body_str = msg_data_from_mapping_or_str(cast(Union[str, dict[str, Any]], raw))
    svc = str(cast(str, _val(service_code))).strip() or DEFAULT_CREATE_ORDER_SERVICE_CODE
    return _run_std_service(
        service_code=svc,
        msg_data=body_str,
        partner_id=cast(Optional[str], _val(partner_id)),
        request_id=cast(Optional[str], _val(request_id)),
        timestamp=cast(Optional[str], _val(timestamp)),
        access_token=cast(Optional[str], _val(access_token)),
        msg_digest=cast(Optional[str], _val(msg_digest)),
        check_word=cast(Optional[str], _val(check_word)),
        digest_url_encode_first=bool(cast(bool, _val(digest_url_encode_first))),
        env=cast(Optional[str], _val(env)),
    )


@mcp.tool()
def sf_query_order(
    msg_data: Union[str, dict[str, Any]] = Field(
        description="Query payload: JSON object or JSON string for msgData (per SF order-result query API).",
    ),
    service_code: str = Field(
        default=DEFAULT_QUERY_ORDER_SERVICE_CODE,
        description="Defaults to EXP_RECE_SEARCH_ORDER_RESP (顺丰订单结果查询); override if your contract names a different interface.",
    ),
    partner_id: Optional[str] = Field(default=None, description="Defaults to SF_PARTNER_ID."),
    request_id: Optional[str] = Field(default=None, description="Generated if omitted."),
    timestamp: Optional[str] = Field(default=None, description="Defaults to ms epoch string."),
    access_token: Optional[str] = Field(default=None),
    msg_digest: Optional[str] = Field(default=None),
    check_word: Optional[str] = Field(default=None, description="Defaults to SF_SECRET."),
    digest_url_encode_first: bool = Field(default=True),
    env: Optional[str] = Field(default=None),
) -> dict[str, Any]:
    """Query order status / result via `std/service` (default serviceCode: order-result query).

    Thin wrapper over `sf_call_std_service`. Exact msgData fields depend on your SF API doc.
    """
    raw = _val(msg_data)
    body_str = msg_data_from_mapping_or_str(cast(Union[str, dict[str, Any]], raw))
    svc = str(cast(str, _val(service_code))).strip() or DEFAULT_QUERY_ORDER_SERVICE_CODE
    return _run_std_service(
        service_code=svc,
        msg_data=body_str,
        partner_id=cast(Optional[str], _val(partner_id)),
        request_id=cast(Optional[str], _val(request_id)),
        timestamp=cast(Optional[str], _val(timestamp)),
        access_token=cast(Optional[str], _val(access_token)),
        msg_digest=cast(Optional[str], _val(msg_digest)),
        check_word=cast(Optional[str], _val(check_word)),
        digest_url_encode_first=bool(cast(bool, _val(digest_url_encode_first))),
        env=cast(Optional[str], _val(env)),
    )
