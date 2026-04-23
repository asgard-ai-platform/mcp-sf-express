# Changelog

## [0.1.0] - 2026-04-23

### Added

- SF Express Open Platform MCP server (`mcp-sf-express`)
- OAuth2 token tool `sf_request_access_token` (form-encoded `partnerID` / `secret` / `grantType`)
- Connector `connectors/sf_express_client.py` and env-driven URLs in `config/settings.py`
- `scripts/auth/test_connection.py` — live sandbox OAuth POST with JSON output
- Pytest suite (`tests/test_sf_express_client.py`, `tests/test_tools.py`) and tool registration smoke script

### Removed

- Generic template connectors (REST/RSS/scraper/MQTT/GraphQL) and pluggable `auth/` modules not used by this integration
