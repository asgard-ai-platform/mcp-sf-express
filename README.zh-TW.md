# MCP 順豐開放平台

[![PyPI version](https://img.shields.io/pypi/v/mcp-sf-express)](https://pypi.org/project/mcp-sf-express/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-sf-express)](https://pypi.org/project/mcp-sf-express/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-sf-express)](https://github.com/asgard-ai-platform/mcp-sf-express/commits/main)

順豐開放平台（SF Express Open Platform）的 MCP 伺服器，透過 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) 將 OAuth2 權杖申請與 `std/service` 業務閘道呼叫暴露為 AI 可呼叫的工具。

[English](README.md)

## 狀態

- **測試密鑰申請中** — 此 MCP 仍在向廠家申請測試密鑰，尚未完成端到端完整測試。

## 功能特色

- **四個 MCP 工具** — OAuth2 權杖申請、通用 `std/service` 呼叫、建立訂單包裝工具、查詢訂單包裝工具
- **stdio JSON-RPC 2.0** — 標準 MCP 傳輸協定
- **`@mcp.tool()` 裝飾器** — Pydantic 型別化工具註冊
- **預設沙箱** — 預設使用 `SF_ENV=sandbox`
- **兩種 `std/service` 驗證模式** — OAuth `accessToken` 或簽名式 `msgDigest`
- **離線單元測試 + 即時連線檢查** — 單元測試不打外網；連線腳本會呼叫真實 SF OAuth 端點

## 快速開始

### 安裝

本套件尚未發布到 PyPI，以下指令皆直接由 GitHub 安裝。

**環境需求**

- Python `3.10+`
- [`uv`](https://github.com/astral-sh/uv)（建議）或 `pip` 擇一
- 實際呼叫所需的順豐開放平台憑證（`SF_PARTNER_ID`、`SF_SECRET`）

#### 方式 1 — `uvx`（不安裝，按需執行）

```bash
uvx --from git+https://github.com/asgard-ai-platform/mcp-sf-express.git mcp-sf-express
```

#### 方式 2 — `pip` / `uv pip`

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-sf-express.git
# or
uv pip install git+https://github.com/asgard-ai-platform/mcp-sf-express.git
```

安裝後即可使用 `mcp-sf-express` 指令。

#### 方式 3 — 由原始碼安裝

```bash
git clone https://github.com/asgard-ai-platform/mcp-sf-express.git
cd mcp-sf-express
uv sync
cp .env.example .env
uv run --env-file .env mcp-sf-express
```

伺服器透過 stdio 走 MCP 協定，請依你使用的 client 加入設定：

### 搭配 Claude Code 使用

加入專案的 `.mcp.json`：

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

### 搭配 Claude Desktop 使用

`~/Library/Application Support/Claude/claude_desktop_config.json`（macOS）
或 `%APPDATA%\Claude\claude_desktop_config.json`（Windows）：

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

### 搭配 Cursor 使用

`~/.cursor/mcp.json`：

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

### 環境變數

| 變數 | 效果 |
|---|---|
| `SF_ENV` | 目標環境：`sandbox`（預設）或 `prod`。 |
| `SF_PARTNER_ID` | 順豐客戶編碼，作為 OAuth 的 `partnerID`，也是 `std/service` 預設的 `partnerID`。 |
| `SF_SECRET` | 順豐校驗碼 / OAuth `secret`；計算 `msgDigest` 時也作為預設的摘要輸入。 |
| `SF_HTTP_TIMEOUT_SECONDS` | 請求的 HTTP 逾時秒數，預設為 `30`。 |
| `SF_OAUTH_URL` | 選填，覆寫 OAuth token 端點。 |
| `SF_STD_SERVICE_URL` | 選填，覆寫 `std/service` 閘道端點。 |

MCP 伺服器是由 MCP client（Claude Desktop、Claude Code、Cursor）啟動，而不是由你的 shell 啟動；在 `~/.zshrc` 或 `~/.bashrc` 中 export 的變數**不會**傳給伺服器。請把變數放進 client 設定的 `env` 區塊：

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

請套用到你使用的 client 設定檔（`claude_desktop_config.json`、`.mcp.json` 或 `~/.cursor/mcp.json`），修改後重新啟動 client。

## 工具（4）

| 工具 | 說明 |
|---|---|
| `sf_request_access_token` | 以 `partner_id`、`secret` 與 `grant_type=password` 向順豐申請 OAuth2 access token。回傳順豐的 JSON 與 `_summary`。 |
| `sf_call_std_service` | 通用的 `std/service` POST。可傳入 `service_code`、`msg_data` 與驗證參數（`access_token`、`msg_digest` 或 `check_word`）。回傳解析後的順豐 JSON，以及 `_summary` 與 `_request` 中繼資料。 |
| `sf_create_order` | 包裝 `sf_call_std_service`，用於下單類的串接。`msg_data` 可為 JSON 物件或 JSON 字串。除非另行指定，預設使用 `FOP_RECE_TL_CREATE_ORDER`。 |
| `sf_query_order` | 包裝 `sf_call_std_service`，用於查詢訂單結果或訂單狀態。`msg_data` 可為 JSON 物件或 JSON 字串。除非另行指定，預設使用 `EXP_RECE_SEARCH_ORDER_RESP`。 |

## 工具使用範例

> **You：** 幫我確認 SF sandbox 帳密能不能拿到 token。

**AI call：** `sf-express - sf_request_access_token (MCP)(partner_id: "your_partner_id", secret: "your_check_word", grant_type: "password")`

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

**Result：** OAuth 申請成功並拿到 access token。若帳密不正確，SF 通常仍會回傳結構化 JSON（例如 `A1011`），這對整合除錯很有用。

> **You：** 直接用 OAuth token 呼叫一個 SF `std/service` API。

**AI call：** `sf-express - sf_call_std_service (MCP)(service_code: "EXP_RECE_CREATE_ORDER", msg_data: "{\"orderId\":\"ORDER-1001\"}", access_token: "eyJ...", partner_id: "your_partner_id")`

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

**Result：** 通用 gateway 呼叫成功。當你已經知道合約中的 `serviceCode` 與 `msgData` 結構時，這個 tool 最直接。

> **You：** 不走 OAuth，改用 digest auth 建一筆訂單。

**AI call：** `sf-express - sf_create_order (MCP)(msg_data: {"orderId": "ORDER-1001"}, check_word: "your_check_word", partner_id: "your_partner_id")`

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

**Result：** 這個 wrapper 會先把物件 payload 轉成 `msgData`，再用預設 create-order `service_code` 呼叫。若你的產品線使用不同代碼，請自行覆寫 `service_code`。

> **You：** 幫我查一筆訂單結果。

**AI call：** `sf-express - sf_query_order (MCP)(msg_data: {"waybillNo": "SF1234567890"}, partner_id: "your_partner_id", check_word: "your_check_word")`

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

**Result：** 查單 wrapper 適合 order-status / order-result 類介面，但 `msgData` 的實際欄位仍要以 SF 文件為準。

## 專案結構

```text
mcp-sf-express/
├── app.py                          # FastMCP 單例
├── mcp_server.py                   # 入口（stdio 傳輸）
├── config/settings.py              # 環境選擇、URL、timeout
├── connectors/sf_express_client.py # OAuth 與 std/service HTTP helper
├── connectors/sf_std_service.py    # requestID / timestamp / digest helper
├── tools/sf_express_tools.py       # MCP 工具定義
├── scripts/auth/test_connection.py
└── tests/
    ├── test_sf_express_client.py
    ├── test_sf_std_service.py
    ├── test_tools.py
    └── test_all_tools.py
```

## 開發

```bash
# 安裝依賴
uv sync
cp .env.example .env

# 連線檢查（即使用 placeholder 帳密也應得到結構化 JSON）
uv run --env-file .env python scripts/auth/test_connection.py

# 本地啟動伺服器
uv run --env-file .env mcp-sf-express

# 單元測試
uv sync --extra dev
uv run pytest tests/ -q

# Tool 註冊 smoke test
uv run python tests/test_all_tools.py
```

新增工具請見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 授權

MIT License — 詳見 [LICENSE](LICENSE)。

## 順豐整合注意事項與聲明

本專案對接的是 **順豐開放平台**，其整合方式與資料欄位具有帳號與合約差異——**不是公開匿名 API**。

> **請注意：** `serviceCode`、`msgData` 結構與 `msgDigest` 細節，可能隨產品線或貴司簽約文件而不同。repo 內預設值可作為實用起點，但不是保證。正式上線前，請務必依貴司 SF 官方文件確認欄位、服務代碼與簽名規則。

目前的 live connection check 只驗證 OAuth endpoint 會回傳結構化 JSON，**不代表**所有業務 API 在 sandbox 都一定成功。