"""Pure helpers for SF Express `std/service` form requests (no HTTP)."""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
from typing import Any, Mapping
from urllib.parse import quote_plus

# Documented / commonly used service codes (verify against your SF contract).
DEFAULT_CREATE_ORDER_SERVICE_CODE = "FOP_RECE_TL_CREATE_ORDER"
DEFAULT_QUERY_ORDER_SERVICE_CODE = "EXP_RECE_SEARCH_ORDER_RESP"


def new_request_id() -> str:
    """Return a new `requestID` (32 hex chars, uppercase), suitable for SF examples."""
    return secrets.token_hex(16).upper()


def timestamp_ms_string(now: float | None = None) -> str:
    """Return millisecond epoch as a decimal string (typical SF `timestamp` style)."""
    t = time.time() if now is None else now
    return str(int(t * 1000))


def compute_msg_digest(
    msg_data: str,
    timestamp: str,
    check_word: str,
    *,
    url_encode_first: bool = True,
) -> str:
    """Compute `msgDigest` for std/service when not using `accessToken`.

    Community-documented flow (confirm with your SF integration guide): concatenate
    ``msgData + timestamp + checkWord``, optionally URL-encode like Java
    ``URLEncoder.encode(..., UTF-8)``, MD5 the UTF-8 bytes, then Base64-encode the digest.

    If your account documentation specifies a different pre-hash encoding, pass
    ``url_encode_first=False`` or supply a precomputed ``msgDigest`` via the generic tool.
    """
    raw = f"{msg_data}{timestamp}{check_word}"
    to_hash = quote_plus(raw, safe="", encoding="utf-8") if url_encode_first else raw
    md5_bytes = hashlib.md5(to_hash.encode("utf-8")).digest()
    return base64.b64encode(md5_bytes).decode("ascii")


def build_std_service_form(
    *,
    partner_id: str,
    request_id: str,
    service_code: str,
    timestamp: str,
    msg_data: str,
    access_token: str | None = None,
    msg_digest: str | None = None,
) -> dict[str, str]:
    """Build flat form fields for POST ``application/x-www-form-urlencoded``."""
    if bool(access_token) == bool(msg_digest):
        raise ValueError("Provide exactly one of access_token or msg_digest (non-empty).")
    row: dict[str, str] = {
        "partnerID": partner_id,
        "requestID": request_id,
        "serviceCode": service_code,
        "timestamp": timestamp,
        "msgData": msg_data,
    }
    if access_token:
        row["accessToken"] = access_token
    else:
        row["msgDigest"] = msg_digest or ""
    return row


def normalize_std_service_result(body: dict[str, Any]) -> dict[str, Any]:
    """Attach `_summary` for MCP consumers; keep raw SF fields."""
    code = body.get("apiResultCode")
    code_s = str(code) if code is not None else ""
    success = code_s.upper() == "A1000"
    return {
        **body,
        "_summary": {
            "success": success,
            "api_result_code": code,
            "api_response_id": body.get("apiResponseID"),
        },
    }


def parse_json_object(text: str) -> dict[str, Any]:
    """Parse JSON object from SF `msgData` or HTTP body string."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object at the top level.")
    return data


def msg_data_from_mapping_or_str(msg_data: Mapping[str, Any] | str) -> str:
    """Serialize business payload to the string placed in form field `msgData`."""
    if isinstance(msg_data, str):
        return msg_data
    return json.dumps(msg_data, ensure_ascii=False, separators=(",", ":"))
