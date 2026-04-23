# MCP Server — SF Express

## Overview

MCP (Model Context Protocol) server exposing SF Express Open Platform tools over stdio (JSON-RPC 2.0). Primary integration: **OAuth2 access token** acquisition against sandbox or production (`grantType=password`, form-encoded).

Part of the [Asgard AI Platform](https://github.com/asgard-ai-platform) ecosystem.

## Setup

```bash
uv sync
cp .env.example .env
# Set SF_PARTNER_ID and SF_SECRET in .env
```

## Run

```bash
uv run --env-file .env python mcp_server.py
# or
uv run --env-file .env mcp-sf-express
```

## Test

```bash
# Live sandbox OAuth2 POST + parsed JSON (works with placeholder creds)
uv run python scripts/auth/test_connection.py

# Unit tests (mocked HTTP)
uv run pytest tests/ -q

# Registered tools smoke list
uv run python tests/test_all_tools.py
```

## Architecture

```
stdio (JSON-RPC 2.0)
  → mcp_server.py (imports tools to register handlers)
    → app.py (FastMCP singleton: mcp-sf-express)
      → tools/sf_express_tools.py (@mcp.tool)
        → connectors/sf_express_client.py (requests, form POST)
          → config/settings.py (SF_ENV, URLs, timeouts)
```

### Environment variables

| Variable | Purpose |
|----------|---------|
| `SF_ENV` | `sandbox` (default) or `prod` |
| `SF_PARTNER_ID` | OAuth `partnerID` |
| `SF_SECRET` | OAuth `secret` (check word) |
| `SF_HTTP_TIMEOUT_SECONDS` | Request timeout (default 30) |
| `SF_OAUTH_URL` | Optional override for token endpoint |
| `SF_STD_SERVICE_URL` | Optional std/service base (for future use) |

### Conventions

- English for code, docstrings, and tool descriptions
- Tools return `dict` (including raw SF JSON plus `_summary` from `normalize_oauth_result`)
- Use `connectors/sf_express_client.py` — do not call `requests` directly from tools

### Adding a tool

1. Extend `connectors/sf_express_client.py` or add a focused helper
2. Add `@mcp.tool()` in `tools/sf_express_tools.py` (or a new module under `tools/`)
3. Import the new module from `mcp_server.py`
4. Add unit tests under `tests/`
