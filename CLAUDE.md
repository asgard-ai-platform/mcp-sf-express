# MCP Server — SF Express

## Overview

MCP (Model Context Protocol) server exposing SF Express Open Platform tools over stdio (JSON-RPC 2.0). Integrations:

- **OAuth2** access token (`grantType=password`, form-encoded)
- **`std/service`** business gateway (form-encoded `partnerID`, `requestID`, `serviceCode`, `timestamp`, `msgData`, and `accessToken` **or** `msgDigest`)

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
        → connectors/sf_express_client.py (HTTP: OAuth + std/service)
        → connectors/sf_std_service.py (request IDs, timestamps, msgDigest, form build, normalization)
          → config/settings.py (SF_ENV, URLs, timeouts)
```

### Environment variables

| Variable | Purpose |
|----------|---------|
| `SF_ENV` | `sandbox` (default) or `prod` |
| `SF_PARTNER_ID` | OAuth `partnerID` and default std/service partner |
| `SF_SECRET` | OAuth `secret` (check word) and default digest input for std/service |
| `SF_HTTP_TIMEOUT_SECONDS` | Request timeout (default 30) |
| `SF_OAUTH_URL` | Optional override for token endpoint |
| `SF_STD_SERVICE_URL` | Optional override for std/service URL |

### Conventions

- English for code, docstrings, and tool descriptions
- Tools return `dict` (raw SF JSON plus `_summary`, and `_request` meta for std/service calls)
- Use `connectors/sf_express_client.py` for HTTP — do not call `requests` directly from tools
- Pure request shaping lives in `connectors/sf_std_service.py`

### Adding a tool

1. Extend `connectors/sf_express_client.py` or `connectors/sf_std_service.py`
2. Add `@mcp.tool()` in `tools/sf_express_tools.py` (or a new module under `tools/`)
3. Import the new module from `mcp_server.py`
4. Add unit tests under `tests/`

### Digest caveat

`msgDigest` auto-computation follows commonly published SF steps (concatenate `msgData` + `timestamp` + check word, URL-encode, MD5, Base64). **Confirm against the official integration PDF for your account**; use `digest_url_encode_first=false` or pass a precomputed `msg_digest` if your contract differs.
