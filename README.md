# RhinoTenders Sourcing Connect (ERP Connectors, OpenAPI, cXML & MCP Server)

[![Official Integration Guide](https://img.shields.io/badge/Guide-sourcing.rhinotenders.com%2Fintegration-2563eb)](https://sourcing.rhinotenders.com/integration)
[![OpenAPI 3.0.3](https://img.shields.io/badge/OpenAPI-3.0.3-059669)](./openapi/openapi.json)
[![MCP Protocol](https://img.shields.io/badge/MCP-Streamable%20HTTP%202025--06--18-6d28d9)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

Official open-source **ERP connectors, automation templates, OpenAPI 3.0.3 specification, Postman v2.1 collection, cXML 1.2 samples, webhook signature verifiers, and Model Context Protocol (MCP) server manifest** for **[RhinoTenders Sourcing](https://sourcing.rhinotenders.com/integration)**, the enterprise Source-to-Contract procurement platform built by SARL Merid Technology.

> **Version française (résumé) :** Ce dépôt public regroupe les connecteurs ERP prêts à l'emploi (**Oracle Fusion / OIC & EBS**, **SAP S/4HANA / Ariba & Ivalua cXML 1.2**, **Odoo 16/17/18**, **Passerelle Docker réseau fermé**, **n8n / Make / Power Automate**), la spécification **OpenAPI 3.0.3**, la collection **Postman v2.1**, les vérificateurs de signature **HMAC-SHA256** et la configuration du serveur **MCP Sourcing** (mode *Draft-by-Default*). Voir le guide complet sur https://sourcing.rhinotenders.com/integration.

- **Public Integration Overview & Architecture:** https://sourcing.rhinotenders.com/integration
- **Interactive Sourcing Product Guide:** https://sourcing.rhinotenders.com/guide
- **Canonical OpenAPI 3.0.3 Spec (bundled):** [`openapi/openapi.json`](./openapi/openapi.json) (`https://raw.githubusercontent.com/Meridtechnology/rhinotenders-sourcing-connect/main/openapi/openapi.json`)
- **Postman Collection v2.1 (bundled):** [`postman/rhinotenders-sourcing-connect.postman_collection.json`](./postman/rhinotenders-sourcing-connect.postman_collection.json)
- **RhinoTenders Sourcing Landing Page:** https://rhinotenders.com/sourcing
- **Related Ecosystem Repos:** [RhinoTenders Data MCP (`rhinotenders-mcp`)](https://github.com/Meridtechnology/rhinotenders-mcp) · [RhinoBid Connect (`rhinobid-connect`)](https://github.com/Meridtechnology/rhinobid-connect)

---

## Repository Contents

| Directory / File | Description |
| --- | --- |
| [`openapi/openapi.json`](./openapi/openapi.json) | Canonical **OpenAPI 3.0.3** specification (15 paths, 14 fine-grained scopes, `operationId` on every route, slash-safe references). |
| [`postman/`](./postman/rhinotenders-sourcing-connect.postman_collection.json) | **Postman v2.1** collection (17 preconfigured requests covering suppliers, KYB compliance, purchase requests, award packages, PO sync, contracts, cXML 1.2, events, and MCP). |
| [`connectors/oracle/`](./connectors/oracle/) | **Oracle Fusion Cloud (OIC Gen 2 / OIC 3)** field mapping & **Oracle EBS** PL/SQL outbound cursor polling example. |
| [`connectors/sap-ivalua/`](./connectors/sap-ivalua/) | **SAP S/4HANA (CPI / Ariba) & Ivalua** field mapping (`LIFNR`, `BANFN`, `EBELN`, `EVRTN`) and inbound **cXML 1.2** `RequisitionRequest` & `OrderRequest` samples. |
| [`connectors/odoo/`](./connectors/odoo/) | Installable **Odoo 16 / 17 / 18** module (`rhinotenders_sourcing_connect`, LGPL-3) for connection test, batch supplier panel sync, and event polling. |
| [`connectors/onprem-gateway/`](./connectors/onprem-gateway/) | Zero-dependency **Python 3 / Docker** closed-firewall outbound HTTPS polling gateway (no inbound firewall port required). |
| [`connectors/automation/`](./connectors/automation/) | 3 importable **n8n / Make / Power Automate** workflow templates (suppliers batch, PR to sourcing, award to ERP PO). |
| [`webhooks/`](./webhooks/) | Constant-time **HMAC-SHA256** (`X-Rhino-Signature-256`) + replay-window verifier implementations in Node.js and Python. |
| [`mcp/`](./mcp/) & [`server.json`](./server.json) | **RhinoTenders Sourcing MCP** (`com.rhinotenders/sourcing-mcp`) Streamable HTTP manifest & client configurations for Claude Code, Cursor, VS Code Copilot, OpenAI Codex, Antigravity, and Claude Desktop. |

---

## Hosted MCP Server (`com.rhinotenders/sourcing-mcp`)

Connect enterprise AI agents directly to your buyer workspace over stateless **Streamable HTTP** (`2025-06-18`, `2025-03-26`, `2024-11-05`):

| Endpoint | URL | Auth |
| --- | --- | --- |
| **Primary API Endpoint** | `POST https://api.rhinotenders.com/api/v1/connect/mcp` | `Authorization: Bearer <RHINO_CONNECT_KEY>` |
| **Dedicated Subdomain Alias** | `POST https://mcp.rhinotenders.com/sourcing` | `Authorization: Bearer <RHINO_CONNECT_KEY>` |

Generate scoped API keys in **RhinoTenders Sourcing > Integrations** (`https://sourcing.rhinotenders.com/integrations`).

### Quick Setup (Claude Code)

```bash
claude mcp add --transport http rhinotenders-sourcing \
  https://mcp.rhinotenders.com/sourcing \
  --header "Authorization: Bearer ${RHINO_CONNECT_KEY}"
```

See [`mcp/`](./mcp/) for ready-to-paste configs for **Cursor**, **VS Code Copilot**, **OpenAI Codex**, **Antigravity**, and **Claude Desktop**.

### Available MCP Tools (13 Tools: 10 Read-Only + 3 Draft-by-Default Write)

| Tool | Required Scope | Mode | Description |
| --- | --- | --- | --- |
| `sourcing_get_workspace_status` | *(any valid key)* | Read | Return buyer organization identity, granted scopes, open draft count, and app URL. |
| `sourcing_list_suppliers` | `suppliers:read` | Read | Search and filter suppliers in your buyer panel by name, external ref, RC, NIF, or status. |
| `sourcing_get_supplier_compliance` | `compliance:read` | Read | Retrieve verified legal entity compliance (CNRC status, sanctions, SCF financial grade, risk level). |
| `sourcing_discover_directory_suppliers` | `suppliers:read` | Read | Discover qualified suppliers in the RhinoTenders directory based on similar public contract awards (never exposes raw emails). |
| `sourcing_list_purchase_requests` | `purchase_requests:read` | Read | List internal or ERP-imported purchase requests. |
| `sourcing_list_consultations` | `consultations:read` | Read | List RFI/RFQ/RFP consultations (draft, active, closed, awarded) without exposing sealed bid prices. |
| `sourcing_get_consultation_detail` | `consultations:read` | Read | Retrieve consultation specifications, lots, price schedule items, and invitation counts. |
| `sourcing_get_award_package` | `awards:read` | Read | Retrieve the validated award package for an awarded consultation (enforces sealed-bid lock `423`). |
| `sourcing_list_contracts` | `contracts:read` | Read | List framework agreements, ceilings, and consumed amounts. |
| `sourcing_read_company_document` | `library:read` | Read | Read extracted text (up to 9,000 chars) of an active document in your shared company procurement library. |
| `sourcing_add_supplier_to_panel` | `suppliers:write` | Write (Draft) | Add a sourced supplier to your panel as `candidate` (to qualify). Never un-blacklists or overwrites ERP links. |
| `sourcing_create_purchase_request` | `purchase_requests:write` | Write (Draft) | Create an internal purchase request with line items and optional conversion into a private consultation draft. |
| `sourcing_create_consultation_draft` | `consultations:write` | Write (Draft) | Create a **private draft** RFI/RFQ/RFP with lots, line items, and pre-selected suppliers (zero emails sent). Returns `review_and_publish_url`. |

### Resources & Prompts

- **Resources:** `rhinotenders-sourcing://guide` (`text/markdown`), `rhinotenders-sourcing://library/index` (`application/json`, requires `library:read`)
- **Prompts:** `prepare_rfp_draft`, `audit_supplier_panel`, `prepare_award_for_erp`

---

## Security & Enterprise Governance

- **Draft-by-Default / Human-in-the-Loop:** AI agents can prepare consultations and candidate suppliers, but only an authorized human buyer can publish a consultation, invite suppliers, unseal bids, or award a contract.
- **Strict Tenant Isolation & Scopes:** Every API key is bound to one buyer organization with least-privilege scopes (`14` granular scopes) and key rotation without downtime.
- **Idempotency Everywhere:** All write endpoints and MCP write tools support deterministic idempotency keys (`Idempotency-Key` / `idempotency_key` / `cXML@payloadID`).
- **Signed Webhooks & Closed-Firewall Polling:** Real-time webhooks signed with `X-Rhino-Signature-256` (HMAC-SHA256) or outbound-only polling via `GET /events?after_id=...`.

---

## Running Local Validation

```bash
node --test tests/validate.mjs
python3 -m py_compile connectors/onprem-gateway/rhinotenders-connect-agent.py connectors/odoo/rhinotenders_sourcing_connect/models/rhino_connect_config.py webhooks/verify_webhook.py
```

---

## License

MIT License for the repository, templates, gateway, and documentation. See [LICENSE](./LICENSE).
The Odoo addon inside [`connectors/odoo/rhinotenders_sourcing_connect`](./connectors/odoo/rhinotenders_sourcing_connect/) is licensed under **GNU LGPL-3.0**. See [its LICENSE](./connectors/odoo/rhinotenders_sourcing_connect/LICENSE).
