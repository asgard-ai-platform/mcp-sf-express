"""Unit tests for SF Express connector and config (no live network)."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from config import settings
from connectors.sf_express_client import (
    call_std_service,
    normalize_oauth_result,
    request_oauth_access_token,
)


def test_oauth_url_sandbox(monkeypatch):
    monkeypatch.delenv("SF_OAUTH_URL", raising=False)
    monkeypatch.setenv("SF_ENV", "sandbox")
    assert "sfapi-sbox" in settings.oauth_token_url()


def test_oauth_url_override(monkeypatch):
    monkeypatch.setenv("SF_OAUTH_URL", "https://example.test/oauth")
    assert settings.oauth_token_url() == "https://example.test/oauth"


def test_http_timeout_seconds(monkeypatch):
    monkeypatch.setenv("SF_HTTP_TIMEOUT_SECONDS", "12.5")
    assert settings.http_timeout_seconds() == 12.5


def test_http_timeout_seconds_invalid_fallback(monkeypatch):
    monkeypatch.setenv("SF_HTTP_TIMEOUT_SECONDS", "not-a-number")
    assert settings.http_timeout_seconds() == 30.0


def test_normalize_oauth_result_success():
    body = {
        "apiResultCode": "A1000",
        "accessToken": "tok",
        "expiresIn": 660,
    }
    out = normalize_oauth_result(body)
    assert out["_summary"]["success"] is True
    assert out["_summary"]["has_access_token"] is True
    assert out["accessToken"] == "tok"


def test_normalize_oauth_result_auth_error_shape():
    body = {
        "apiResultCode": "A1011",
        "apiErrorMsg": "auth_error:partner_is_not_exist or secret_is_error",
        "apiResponseID": "00019DB9D977B93FE2275D761144693F",
        "accessToken": None,
        "expiresIn": None,
    }
    out = normalize_oauth_result(body)
    assert out["_summary"]["success"] is False
    assert out["_summary"]["api_result_code"] == "A1011"


@patch("connectors.sf_express_client.requests.post")
def test_request_oauth_access_token_parses_json(mock_post):
    mock_resp = MagicMock()
    mock_resp.text = json.dumps(
        {"apiResultCode": "A1011", "accessToken": None, "expiresIn": None}
    )
    mock_post.return_value = mock_resp

    body = request_oauth_access_token("p", "s", env="sandbox")
    assert body["apiResultCode"] == "A1011"
    call_kw = mock_post.call_args.kwargs
    assert call_kw["data"]["partnerID"] == "p"
    assert call_kw["data"]["secret"] == "s"
    assert call_kw["data"]["grantType"] == "password"


@patch("connectors.sf_express_client.requests.post")
def test_request_oauth_non_json_raises(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.text = "not json"
    mock_post.return_value = mock_resp

    with pytest.raises(ValueError, match="not JSON"):
        request_oauth_access_token("p", "s")


@patch("connectors.sf_express_client.requests.post")
def test_call_std_service_parses_json(mock_post):
    mock_resp = MagicMock()
    mock_resp.text = '{"apiResultCode":"A1000"}'
    mock_post.return_value = mock_resp

    body = call_std_service(
        {
            "partnerID": "p",
            "requestID": "r",
            "serviceCode": "S",
            "timestamp": "1",
            "msgData": "{}",
            "accessToken": "t",
        },
        env="sandbox",
    )
    assert body["apiResultCode"] == "A1000"
    kw = mock_post.call_args.kwargs
    assert kw["data"]["serviceCode"] == "S"
    posted_url = mock_post.call_args[0][0]
    assert "sfapi-sbox" in posted_url


@patch("connectors.sf_express_client.requests.post")
def test_call_std_service_non_json_raises(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.text = "not json"
    mock_post.return_value = mock_resp

    with pytest.raises(ValueError, match="std/service"):
        call_std_service(
            {
                "partnerID": "p",
                "requestID": "r",
                "serviceCode": "S",
                "timestamp": "1",
                "msgData": "{}",
                "msgDigest": "d",
            }
        )
