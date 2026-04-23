# Changelog

## [0.2.0] - 2026-04-23

### Added

- `sf_call_std_service` — generic `std/service` form POST with `accessToken` or `msgDigest` (or auto-digest from `SF_SECRET`)
- `sf_create_order` / `sf_query_order` — thin wrappers with default `serviceCode` values and JSON `msgData` handling
- `connectors/sf_std_service.py` — request ID + timestamp helpers, form builder, `msgDigest` helper, std/service result normalization
- `call_std_service()` in `connectors/sf_express_client.py`
- Tests: `tests/test_sf_std_service.py`; expanded `tests/test_tools.py` and client tests

### Documentation

- README / README.zh-TW / CLAUDE — expanded tool list, service-code and digest caveats

## [0.1.0] - 2026-04-23

### Added

- SF Express Open Platform MCP server (`mcp-sf-express`)
- OAuth2 token tool `sf_request_access_token` (form-encoded `partnerID` / `secret` / `grantType`)
- Connector `connectors/sf_express_client.py` and env-driven URLs in `config/settings.py`
- `scripts/auth/test_connection.py` — live sandbox OAuth POST with JSON output
- Pytest suite (`tests/test_sf_express_client.py`, `tests/test_tools.py`) and tool registration smoke script

### Removed

- Generic template connectors (REST/RSS/scraper/MQTT/GraphQL) and pluggable `auth/` modules not used by this integration
