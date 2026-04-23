# Contributing

Thank you for contributing to **mcp-sf-express**.

## Setup

```bash
git clone https://github.com/asgard-ai-platform/mcp-sf-express.git
cd mcp-sf-express
uv sync --extra dev
cp .env.example .env
# Edit .env with SF_PARTNER_ID / SF_SECRET for live checks
```

## Adding a tool

1. Add HTTP or parsing logic in `connectors/sf_express_client.py` (or a new connector module if justified).
2. Expose an `@mcp.tool()` in `tools/sf_express_tools.py` (or a new `tools/*_tools.py` file).
3. Register the module in `mcp_server.py` with `import tools.your_module  # noqa: F401`.
4. Add tests under `tests/` (prefer mocks for HTTP).
5. Run `uv run pytest tests/ -q` and `uv run python scripts/auth/test_connection.py` when changing OAuth behavior.

## Conventions

- English for code, docstrings, and tool descriptions
- Tools return `dict`; keep SF API field names as returned by the platform
- Do not call `requests` directly from tool functions — use the connector layer
- Do not commit secrets (`.env` is gitignored)

## Pull requests

1. Fork and create a feature branch
2. Run tests
3. Open a PR with a clear description of behavior and any new env vars
