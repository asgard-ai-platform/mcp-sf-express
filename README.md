# MCP SF Express

[![PyPI version](https://img.shields.io/pypi/v/mcp-sf-express)](https://pypi.org/project/mcp-sf-express/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-sf-express)](https://pypi.org/project/mcp-sf-express/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/commits/main)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)

[繁體中文](README.zh-TW.md)

An MCP server for **SF Express Open Platform**, exposing OAuth2 token and `std/service` business gateway calls over [Model Context Protocol (MCP)](https://modelcontextprotocol.io/).

## What This Does

- **Four MCP tools** — OAuth2 token request, generic `std/service` call, create-order wrapper, and query-order wrapper
- **stdio JSON-RPC 2.0** — standard MCP transport protocol
- **`@mcp.tool()` decorator** — Pydantic-typed tool registration
- **Sandbox-first** — defaults to `SF_ENV=sandbox`
- **Two auth modes for `std/service`** — OAuth `accessToken` or signature-based `msgDigest`
- **Mocked tests plus live connection check** — unit tests stay offline; the connection script hits the real SF OAuth endpoint

## Status

- **Vendor test credentials pending** — this MCP is still waiting for vendor-issued test credentials and has not yet been fully tested end-to-end.

## Quick Start

### Install

This package is not yet published on PyPI, so the commands below install directly from GitHub.

**Requirements**

- Python `3.10+`
- One of: [`uv`](https://github.com/astral-sh/uv) (recommended) or `pip`
- SF Express Open Platform credentials for real calls (`SF_PARTNER_ID`, `SF_SECRET`)

#### Option 1 — `uvx` (no install, runs on demand)

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-sf-express.git mcp-sf-express
```

#### Option 2 — `pip` / `uv pip`

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-sf-express.git
# or
uv pip install git+https://github.com/asgard-ai-platform/mcp-sf-express.git
```

After install, the `mcp-sf-express` console script is available.

#### Option 3 — From source

```bash
git clone https://github.com/asgard-ai-platform/mcp-sf-express.git
cd mcp-sf-express
uv sync
cp .env.example .env
uv run --env-file .env mcp-sf-express
```

The server speaks MCP over stdio. Add it to your client of choice:

### Use with Claude Code

Add to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "sf-express": {
      "command": "uv",
      "args": ["run", "mcp-sf-express"],
      "cwd": "${PWD}",
      "env": {
        "PYTHONPATH": "${PWD}",
        "SF_ENV": "sandbox",
        "SF_PARTNER_ID": "your_partner_id",
        "SF_SECRET": "your_check_word",
        "SF_HTTP_TIMEOUT_SECONDS": "30"
      }
    }
  }
}
```

### Use with Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)
or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "sf-express": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-sf-express.git", "mcp-sf-express"],
      "env": {
        "SF_ENV": "sandbox",
        "SF_PARTNER_ID": "your_partner_id",
        "SF_SECRET": "your_check_word",
        "SF_HTTP_TIMEOUT_SECONDS": "30"
      }
    }
  }
}
```

### Use with Cursor

`~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "sf-express": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-sf-express.git", "mcp-sf-express"],
      "env": {
        "SF_ENV": "sandbox",
        "SF_PARTNER_ID": "your_partner_id",
        "SF_SECRET": "your_check_word"
      }
    }
  }
}
```

### Environment Variables

| Variable | Effect |
|---|---|
| `SF_ENV` | Target environment: `sandbox` (default) or `prod`. |
| `SF_PARTNER_ID` | SF customer code used as OAuth `partnerID` and default `std/service` `partnerID`. |
| `SF_SECRET` | SF check word / OAuth `secret`; also used as the default digest input when computing `msgDigest`. |
| `SF_HTTP_TIMEOUT_SECONDS` | HTTP timeout in seconds for requests. Defaults to `30`. |
| `SF_OAUTH_URL` | Optional override for the OAuth token endpoint. |
| `SF_STD_SERVICE_URL` | Optional override for the `std/service` gateway endpoint. |

MCP servers are launched by the MCP client (Claude Desktop, Claude Code, Cursor), not by your shell — exporting a variable in `~/.zshrc` or `~/.bashrc` **will not** reach the server. Set variables in the client config's `env` block:

```json
{
  "mcpServers": {
    "sf-express": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-sf-express.git", "mcp-sf-express"],
      "env": {
        "SF_ENV": "sandbox",
        "SF_PARTNER_ID": "your_partner_id",
        "SF_SECRET": "your_check_word"
      }
    }
  }
}
```

Apply this to whichever client config you use (`claude_desktop_config.json`, `.mcp.json`, or `~/.cursor/mcp.json`). Restart the client after editing.

## Tools (4)

| Tool | Description |
|---|---|
| `sf_request_access_token` | Request an OAuth2 access token from SF using `partner_id`, `secret`, and `grant_type=password`. Returns SF JSON plus `_summary`. |
| `sf_call_std_service` | Generic `std/service` POST. Accepts `service_code`, `msg_data`, and auth parameters (`access_token`, `msg_digest`, or `check_word`). Returns parsed SF JSON plus `_summary` and `_request` metadata. |
| `sf_create_order` | Wrapper around `sf_call_std_service` for create-order style integrations. Accepts `msg_data` as either a JSON object or JSON string. Defaults to `FOP_RECE_TL_CREATE_ORDER` unless overridden. |
| `sf_query_order` | Wrapper around `sf_call_std_service` for order-result or order-status queries. Accepts `msg_data` as a JSON object or JSON string. Defaults to `EXP_RECE_SEARCH_ORDER_RESP` unless overridden. |

## Example Tool Usage

> **You:** Check whether my SF sandbox credentials work.

**AI call:** `sf-express - sf_request_access_token (MCP)(partner_id: "your_partner_id", secret: "your_check_word", grant_type: "password")`

```json
{
  "apiResultCode": "A1000",
  "accessToken": "eyJ...",
  "expiresIn": 3600,
  "_summary": {
    "success": true,
    "api_result_code": "A1000"
  }
}
```

**Result:** The OAuth request succeeded and returned an access token. If the credentials are wrong, SF still usually returns structured JSON such as `A1011`, which is useful for debugging.

> **You:** Call an SF `std/service` API directly with an OAuth token.

**AI call:** `sf-express - sf_call_std_service (MCP)(service_code: "EXP_RECE_CREATE_ORDER", msg_data: "{\"orderId\":\"ORDER-1001\"}", access_token: "eyJ...", partner_id: "your_partner_id")`

```json
{
  "apiResultCode": "A1000",
  "_summary": {
    "success": true,
    "api_result_code": "A1000"
  },
  "_request": {
    "service_code": "EXP_RECE_CREATE_ORDER",
    "request_id": "202605041234560001",
    "timestamp": "1714824000000",
    "auth_mode": "accessToken",
    "digest_url_encode_first": true
  }
}
```

**Result:** The generic gateway call completed. Use this tool when you already know the exact `serviceCode` and `msgData` shape from your SF contract.

> **You:** Create an order using digest auth instead of OAuth.

**AI call:** `sf-express - sf_create_order (MCP)(msg_data: {"orderId": "ORDER-1001"}, check_word: "your_check_word", partner_id: "your_partner_id")`

```json
{
  "apiResultCode": "A1000",
  "_summary": {
    "success": true,
    "api_result_code": "A1000"
  },
  "_request": {
    "service_code": "FOP_RECE_TL_CREATE_ORDER",
    "auth_mode": "msgDigest"
  }
}
```

**Result:** The wrapper converted the object payload into `msgData` and used the default create-order `service_code`. Override the `service_code` if your SF product line uses a different one.

> **You:** Query an order result.

**AI call:** `sf-express - sf_query_order (MCP)(msg_data: {"waybillNo": "SF1234567890"}, partner_id: "your_partner_id", check_word: "your_check_word")`

```json
{
  "apiResultCode": "A1000",
  "_summary": {
    "success": true,
    "api_result_code": "A1000"
  },
  "_request": {
    "service_code": "EXP_RECE_SEARCH_ORDER_RESP",
    "auth_mode": "msgDigest"
  }
}
```

**Result:** The query wrapper is convenient for order-status or order-result APIs, but the exact `msgData` fields still depend on your SF documentation.

## Project Structure

```text
mcp-sf-express/
├── app.py                         # FastMCP singleton
├── mcp_server.py                  # Entry point (stdio transport)
├── config/settings.py             # Environment selection, URLs, timeouts
├── connectors/sf_express_client.py# OAuth and std/service HTTP helpers
├── connectors/sf_std_service.py   # requestID/timestamp/digest helpers
├── tools/sf_express_tools.py      # MCP tool definitions
├── scripts/auth/test_connection.py
└── tests/
    ├── test_sf_express_client.py
    ├── test_sf_std_service.py
    ├── test_tools.py
    └── test_all_tools.py
```

## Development

```bash
# Setup
uv sync
cp .env.example .env

# Connection check (structured JSON even with placeholder credentials)
uv run --env-file .env python scripts/auth/test_connection.py

# Run server locally
uv run --env-file .env mcp-sf-express

# Unit tests
uv sync --extra dev
uv run pytest tests/ -q

# Tool registration smoke test
uv run python tests/test_all_tools.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for adding new tools.

## License

MIT License — see [LICENSE](LICENSE) for details.

## SF Integration Notes & Disclaimer

This project targets the **SF Express Open Platform**, which is account-specific and contract-specific — **it is not a public, anonymous API**.

> **Please note:** `serviceCode`, `msgData` shape, and `msgDigest` behavior may vary by product line or by the integration PDF attached to your SF account. The defaults in this repo are practical starting points, not guarantees. Always confirm field definitions, service codes, and signing rules against SF's official documents for your tenant before going live.

The live connection check only verifies that the OAuth endpoint returns structured JSON. It does **not** guarantee that every business API will succeed in the sandbox.
