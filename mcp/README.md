# RhinoTenders Sourcing MCP — Client Configuration Examples

Connect **Claude Code**, **Cursor**, **VS Code Copilot**, **OpenAI Codex**, **Antigravity**, or **Claude Desktop** to the hosted **RhinoTenders Sourcing MCP** server (`Streamable HTTP`, protocol `2025-06-18`).

## Hosted Endpoints

- **Primary Endpoint (OAuth 2.1 + PKCE S256 + DCR or Bearer Connect Key):** `https://mcp.rhinotenders.com/sourcing`
- **OAuth 2.1 Discovery (RFC 9728 / RFC 8414):** `https://mcp.rhinotenders.com/.well-known/oauth-protected-resource/sourcing`
- **24h Self-Serve Synthetic Sandbox (zero production mutations):** `https://mcp.rhinotenders.com/sourcing/sandbox`
- **Direct API Endpoint:** `https://api.rhinotenders.com/api/v1/connect/mcp`

Connect with 1-click **OAuth 2.1** (Claude.ai, ChatGPT Connectors, Cursor, VS Code) or generate a scoped Connect API key in **RhinoTenders Sourcing > Integrations** (`https://sourcing.rhinotenders.com/integrations`).

## Included Client Config Templates

- [`claude-code.sh`](./claude-code.sh) — Claude Code CLI (`claude mcp add`)
- [`cursor-mcp.json`](./cursor-mcp.json) — Cursor (`.cursor/mcp.json`)
- [`vscode-mcp.json`](./vscode-mcp.json) — VS Code Copilot (`.vscode/mcp.json`)
- [`codex-config.toml`](./codex-config.toml) — OpenAI Codex (`~/.codex/config.toml`)
- [`antigravity-mcp.json`](./antigravity-mcp.json) — Antigravity (`mcp_config.json`)
- [`claude-desktop.json`](./claude-desktop.json) — Claude Desktop (`claude_desktop_config.json` via `mcp-remote`)

## Draft-by-Default Policy

All write tools (`sourcing_create_consultation_draft`, `sourcing_create_purchase_request`, `sourcing_add_supplier_to_panel`) strictly create **private drafts** or `candidate` suppliers. They never publish consultations, never send supplier emails, and never award contracts. Every draft returns a `review_and_publish_url` for human buyer review.
