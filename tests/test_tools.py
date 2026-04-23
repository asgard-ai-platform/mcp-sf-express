"""MCP tool wiring tests (mocked HTTP)."""

from __future__ import annotations

from unittest.mock import patch

import tools.sf_express_tools  # noqa: F401
from tools.sf_express_tools import (
    sf_call_std_service,
    sf_create_order,
    sf_query_order,
    sf_request_access_token,
)


@patch("tools.sf_express_tools.request_oauth_access_token")
def test_sf_request_access_token_tool(mock_req, monkeypatch):
    monkeypatch.setenv("SF_PARTNER_ID", "env-partner")
    monkeypatch.setenv("SF_SECRET", "env-secret")
    mock_req.return_value = {"apiResultCode": "A1000", "accessToken": "t1", "expiresIn": 60}

    out = sf_request_access_token()
    assert out["_summary"]["success"] is True
    mock_req.assert_called_once()
    kw = mock_req.call_args.kwargs
    assert kw["partner_id"] == "env-partner"
    assert kw["secret"] == "env-secret"


@patch("tools.sf_express_tools.call_std_service")
def test_sf_call_std_service_uses_token(mock_std, monkeypatch):
    monkeypatch.setenv("SF_PARTNER_ID", "P1")
    mock_std.return_value = {"apiResultCode": "A1000"}

    out = sf_call_std_service(
        service_code="SVC",
        msg_data="{}",
        access_token="tok",
    )
    assert out["_summary"]["success"] is True
    form = mock_std.call_args[0][0]
    assert form["accessToken"] == "tok"
    assert form["partnerID"] == "P1"


@patch("tools.sf_express_tools.call_std_service")
def test_sf_call_std_service_missing_partner(mock_std, monkeypatch):
    monkeypatch.delenv("SF_PARTNER_ID", raising=False)
    out = sf_call_std_service(service_code="SVC", msg_data="{}", access_token="t")
    assert "_error" in out
    mock_std.assert_not_called()


@patch("tools.sf_express_tools.call_std_service")
def test_sf_create_order_wraps(mock_std, monkeypatch):
    monkeypatch.setenv("SF_PARTNER_ID", "P1")
    monkeypatch.setenv("SF_SECRET", "sec")
    mock_std.return_value = {"apiResultCode": "A1000"}

    out = sf_create_order(msg_data={"orderId": "1"})
    assert out["_summary"]["success"] is True
    form = mock_std.call_args[0][0]
    assert form["serviceCode"] == "FOP_RECE_TL_CREATE_ORDER"


@patch("tools.sf_express_tools.call_std_service")
def test_sf_query_order_wraps(mock_std, monkeypatch):
    monkeypatch.setenv("SF_PARTNER_ID", "P1")
    monkeypatch.setenv("SF_SECRET", "sec")
    mock_std.return_value = {"apiResultCode": "A1000"}

    out = sf_query_order(msg_data={"waybillNo": "SF123"})
    assert out["_summary"]["success"] is True
    form = mock_std.call_args[0][0]
    assert form["serviceCode"] == "EXP_RECE_SEARCH_ORDER_RESP"
