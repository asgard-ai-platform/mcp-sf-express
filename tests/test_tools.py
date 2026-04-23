"""MCP tool wiring tests (mocked HTTP)."""

from __future__ import annotations

from unittest.mock import patch

import tools.sf_express_tools  # noqa: F401
from tools.sf_express_tools import sf_request_access_token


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
