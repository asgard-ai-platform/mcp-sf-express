# mcp-sf-express

MCP server for **SF Express Open Platform** with a minimal, verifiable integration: **OAuth2 access token** requests against the real sandbox or production token endpoint (`application/x-www-form-urlencoded`).

[繁體中文](README.zh-TW.md)

## Features

- **stdio MCP** — FastMCP / JSON-RPC over stdio
- **Real OAuth2** — `POST` to SF token URL with `partnerID`, `secret`, `grantType=password`
- **Sandbox-first** — default `SF_ENV=sandbox` (`https://sfapi-sbox.sf-express.com/oauth2/accessToken`)
- **Tests** — pytest unit tests with mocked HTTP; connection script hits the live sandbox

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) recommended

## Quick start

```bash
git clone https://github.com/asgard-ai-platform/mcp-sf-express.git
cd mcp-sf-express
uv sync
cp .env.example .env
# Edit .env: SF_PARTNER_ID, SF_SECRET

# Verify sandbox OAuth (structured JSON even on auth errors)
uv run python scripts/auth/test_connection.py

# Run server
uv run --env-file .env python mcp_server.py
```

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SF_PARTNER_ID` | For real tokens | Customer code (`partnerID`) |
| `SF_SECRET` | For real tokens | Check word (`secret`) |
| `SF_ENV` | No | `sandbox` (default) or `prod` |
| `SF_HTTP_TIMEOUT_SECONDS` | No | HTTP timeout (default `30`) |
| `SF_OAUTH_URL` | No | Override token URL |
| `SF_STD_SERVICE_URL` | No | std/service base URL (reserved for future tools) |

Never commit secrets; use `.env` locally and CI secrets in automation.

## MCP tools

### `sf_request_access_token`

Requests an OAuth2 access token. Parameters default from `SF_PARTNER_ID` / `SF_SECRET` / `SF_ENV` when omitted.

Returns SF JSON fields (`apiResultCode`, `accessToken`, `expiresIn`, `apiErrorMsg`, …) plus `_summary` (`success`, `has_access_token`, …).

## Development

```bash
uv sync --extra dev
uv run pytest tests/ -q
uv run python tests/test_all_tools.py
```

## Claude / Cursor

See `.mcp.json` for a sample `mcpServers` entry using `uv run mcp-sf-express`.

## License

MIT — see [LICENSE](LICENSE).

## Asgard ecosystem

[Asgard AI Platform](https://github.com/asgard-ai-platform) — MCP servers connecting AI to real-world APIs.
