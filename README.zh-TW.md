# mcp-sf-express

**順豐開放平台（SF Express Open Platform）** 的 MCP 伺服器，提供 **OAuth2 存取權杖** 與 **`std/service`** 表單式業務閘道呼叫（沙箱或正式環境）。

[English](README.md)

## 功能

- **stdio MCP** — 透過 FastMCP / JSON-RPC 於標準輸入輸出運作
- **OAuth2** — 以 `partnerID`、`secret`、`grantType=password` 向 Token URL 發送 `POST`
- **std/service** — 通用閘道呼叫，以及下單、查單包裝工具
- **預設沙箱** — `SF_ENV` 預設為 `sandbox`
- **測試** — pytest 單元測試（Mock HTTP）；連線腳本會呼叫實際沙箱 **OAuth** 端點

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
| `SF_PARTNER_ID` | 實際呼叫時需要 | 顧客編號（`partnerID`） |
| `SF_SECRET` | OAuth / 簽名時需要 | 檢驗碼（`secret` / check word） |
| `SF_ENV` | 否 | `sandbox`（預設）或 `prod` |
| `SF_HTTP_TIMEOUT_SECONDS` | 否 | HTTP 逾時秒數（預設 `30`） |
| `SF_OAUTH_URL` | 否 | 自訂 Token URL |
| `SF_STD_SERVICE_URL` | 否 | 自訂 std/service URL |

請勿將憑證提交至版本庫；本地使用 `.env`，自動化流程請用 CI 秘密變數。

## MCP 工具

### `sf_request_access_token`

申請 OAuth2 存取權杖。未傳參數時預設採用 `SF_PARTNER_ID`、`SF_SECRET`、`SF_ENV`。

回傳順豐 JSON 與 `_summary`。

### `sf_call_std_service`

通用 `std/service` `POST`。需提供 `service_code` 與 `msg_data`（JSON 字串）。驗證方式：傳 `access_token`，或傳 `msg_digest`，或兩者皆不傳而改用 `check_word` / `SF_SECRET` 自動計算 `msgDigest`（演算法請見下方說明）。

回傳順豐 JSON、`_summary`，以及 `_request`（服務代碼、requestID、時間戳、驗證模式）。

### `sf_create_order`

包一層 `sf_call_std_service`，`msg_data` 可為 JSON 物件或字串。預設 `service_code`：**`FOP_RECE_TL_CREATE_ORDER`**（來自專案擷取之公開文件線索）。若您的合約為其他代碼（例如國內件 **`EXP_RECE_CREATE_ORDER`**），請自行覆寫。

### `sf_query_order`

訂單結果／狀態查詢包裝。預設 `service_code`：**`EXP_RECE_SEARCH_ORDER_RESP`**（公開 API 目錄中的訂單結果查詢）。`msgData` 欄位依合約與介面而定，請以順豐文件為準。

### 服務代碼與簽名注意

預設服務代碼係依公開文件整理，**實際以簽約與產品線為準**。

自動 `msgDigest` 採**社群常見**流程（將 `msgData+timestamp+checkWord` 做 URL 編碼後 MD5 再 Base64）。官方文件若規定不同前處理，請使用 `digest_url_encode_first=false` 或直接傳入 `msg_digest` 做除錯。

本版本**不以**沙箱業務 API 成功回應作為發布條件；請搭配順豐文件以回應內容做整合除錯。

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
