# mcp-sf-express

**順豐開放平台（SF Express Open Platform）** 的 MCP 伺服器，提供可立即驗證的最小整合：**OAuth2 存取權杖** 申請（對沙箱或正式環境的真實 Token 端點，採 `application/x-www-form-urlencoded`）。

[English](README.md)

## 功能

- **stdio MCP** — 透過 FastMCP / JSON-RPC 於標準輸入輸出運作
- **真實 OAuth2** — 以 `partnerID`、`secret`、`grantType=password` 向順豐 Token URL 發送 `POST`
- **預設沙箱** — `SF_ENV` 預設為 `sandbox`（`https://sfapi-sbox.sf-express.com/oauth2/accessToken`）
- **測試** — pytest 單元測試（Mock HTTP）；連線腳本會呼叫實際沙箱端點

## 需求

- Python 3.10+
- 建議使用 [uv](https://docs.astral.sh/uv/)

## 快速開始

```bash
git clone https://github.com/asgard-ai-platform/mcp-sf-express.git
cd mcp-sf-express
uv sync
cp .env.example .env
# 編輯 .env：SF_PARTNER_ID、SF_SECRET

# 驗證沙箱 OAuth（即使憑證錯誤也會得到結構化 JSON）
uv run python scripts/auth/test_connection.py

# 啟動伺服器
uv run --env-file .env python mcp_server.py
```

## 環境變數

| 變數 | 是否必填 | 說明 |
|------|----------|------|
| `SF_PARTNER_ID` | 取得真實 token 時需要 | 顧客編號（`partnerID`） |
| `SF_SECRET` | 取得真實 token 時需要 | 檢驗碼（`secret`） |
| `SF_ENV` | 否 | `sandbox`（預設）或 `prod` |
| `SF_HTTP_TIMEOUT_SECONDS` | 否 | HTTP 逾時秒數（預設 `30`） |
| `SF_OAUTH_URL` | 否 | 自訂 Token URL |
| `SF_STD_SERVICE_URL` | 否 | std/service 閘道基底 URL（預留未來工具使用） |

請勿將憑證提交至版本庫；本地使用 `.env`，自動化流程請用 CI 秘密變數。

## MCP 工具

### `sf_request_access_token`

向順豐申請 OAuth2 存取權杖。若呼叫時未傳參數，會依序採用 `SF_PARTNER_ID`、`SF_SECRET`、`SF_ENV`。

回傳順豐 JSON 欄位（如 `apiResultCode`、`accessToken`、`expiresIn`、`apiErrorMsg` 等），並附帶 `_summary`（`success`、`has_access_token` 等）。

## 開發

```bash
uv sync --extra dev
uv run pytest tests/ -q
uv run python tests/test_all_tools.py
```

## Claude / Cursor

請參考 `.mcp.json` 中的 `mcpServers` 範例（`uv run mcp-sf-express`）。

## 授權

MIT — 見 [LICENSE](LICENSE)。

## Asgard 生態系

[Asgard AI Platform](https://github.com/asgard-ai-platform) — 連結 AI 與真實世界 API 的 MCP 伺服器集合。
