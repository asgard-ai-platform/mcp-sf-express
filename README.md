# mcp-sf-express

MCP server for **SF Express Open Platform**: **OAuth2** token requests and **`std/service`** form-encoded business calls (sandbox or production).

[繁體中文](README.zh-TW.md)

## Features

- **stdio MCP** — FastMCP / JSON-RPC over stdio
- **OAuth2** — `POST` to SF token URL with `partnerID`, `secret`, `grantType=password`
- **std/service** — generic gateway caller plus create-order and query-order wrappers
- **Sandbox-first** — default `SF_ENV=sandbox`
- **Tests** — pytest with mocked HTTP; OAuth connection script hits the live sandbox token endpoint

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
| `SF_PARTNER_ID` | For real calls | Customer code (`partnerID`) |
| `SF_SECRET` | For OAuth / digest | Check word (`secret`) |
| `SF_ENV` | No | `sandbox` (default) or `prod` |
| `SF_HTTP_TIMEOUT_SECONDS` | No | HTTP timeout (default `30`) |
| `SF_OAUTH_URL` | No | Override token URL |
| `SF_STD_SERVICE_URL` | No | Override std/service URL |

Never commit secrets; use `.env` locally and CI secrets in automation.

## MCP tools

### `sf_request_access_token`

Requests an OAuth2 access token. Parameters default from `SF_PARTNER_ID` / `SF_SECRET` / `SF_ENV` when omitted.

Returns SF JSON plus `_summary`.

### `sf_call_std_service`

Generic `std/service` POST. Supply `service_code` and `msg_data` (JSON string). Authentication: `access_token`, or `msg_digest`, or omit both and use `check_word` / `SF_SECRET` to compute `msgDigest` (see caveats below).

Returns SF JSON, `_summary`, and `_request` (service code, request id, timestamp, auth mode).

### `sf_create_order`

Wrapper around `sf_call_std_service` with payload handling (`msg_data` as JSON object or string). Default `service_code`: **`FOP_RECE_TL_CREATE_ORDER`** (from captured public doc id in repo notes). Override if your contract uses another code (e.g. domestic **`EXP_RECE_CREATE_ORDER`**).

### `sf_query_order`

Wrapper for order-result style queries. Default `service_code`: **`EXP_RECE_SEARCH_ORDER_RESP`** (顺丰订单结果查询 per public API catalog). Override if your integration uses a different interface. `msgData` shape is contract-specific.

### Service codes and digest caveat

Default service codes are chosen from public SF documentation snapshots; **your signed contract and product line may differ**. Always confirm `serviceCode` and `msgData` with SF.

Automatic `msgDigest` uses a **community-documented** flow (URL-encode `msgData+timestamp+checkWord`, MD5, Base64). Official PDFs may specify a different pre-hash step—use `digest_url_encode_first=false` or pass an explicit `msg_digest` when debugging.

This release **does not** assert successful sandbox business API outcomes; use responses for integration debugging alongside SF’s docs.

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
