"""Unit tests for std/service helpers (no HTTP)."""

from __future__ import annotations

import pytest

from connectors.sf_std_service import (
    build_std_service_form,
    compute_msg_digest,
    msg_data_from_mapping_or_str,
    normalize_std_service_result,
    parse_json_object,
    timestamp_ms_string,
)


def test_timestamp_ms_string_deterministic():
    assert timestamp_ms_string(0.0) == "0"
    assert timestamp_ms_string(1.234) == "1234"


def test_compute_msg_digest_stable():
    d = compute_msg_digest('{"a":1}', "1234567890", "secret", url_encode_first=True)
    assert len(d) > 8
    d2 = compute_msg_digest('{"a":1}', "1234567890", "secret", url_encode_first=True)
    assert d == d2
    d3 = compute_msg_digest('{"a":1}', "1234567890", "secret", url_encode_first=False)
    assert d3 != d


def test_build_std_service_form_token():
    f = build_std_service_form(
        partner_id="P",
        request_id="R",
        service_code="SVC",
        timestamp="T",
        msg_data="{}",
        access_token="tok",
        msg_digest=None,
    )
    assert f["accessToken"] == "tok"
    assert "msgDigest" not in f


def test_build_std_service_form_digest():
    f = build_std_service_form(
        partner_id="P",
        request_id="R",
        service_code="SVC",
        timestamp="T",
        msg_data="{}",
        access_token=None,
        msg_digest="digest",
    )
    assert f["msgDigest"] == "digest"


def test_build_std_service_form_rejects_both_auth():
    with pytest.raises(ValueError, match="exactly one"):
        build_std_service_form(
            partner_id="P",
            request_id="R",
            service_code="SVC",
            timestamp="T",
            msg_data="{}",
            access_token="a",
            msg_digest="b",
        )


def test_build_std_service_form_rejects_neither_auth():
    with pytest.raises(ValueError, match="exactly one"):
        build_std_service_form(
            partner_id="P",
            request_id="R",
            service_code="SVC",
            timestamp="T",
            msg_data="{}",
            access_token=None,
            msg_digest=None,
        )


def test_normalize_std_service_result():
    body = {"apiResultCode": "A1000", "apiResponseID": "x"}
    out = normalize_std_service_result(body)
    assert out["_summary"]["success"] is True


def test_msg_data_from_mapping_or_str():
    assert msg_data_from_mapping_or_str('{"k":"v"}') == '{"k":"v"}'
    s = msg_data_from_mapping_or_str({"k": "v"})
    assert '"k":"v"' in s


def test_parse_json_object():
    assert parse_json_object('{"a": 1}') == {"a": 1}


def test_parse_json_object_rejects_array():
    with pytest.raises(ValueError, match="JSON object"):
        parse_json_object("[1]")
