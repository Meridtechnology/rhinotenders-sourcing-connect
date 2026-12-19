# ChatGPT Custom GPT & OpenAI Actions Kit (RhinoTenders Sourcing)

Connect **ChatGPT** (Custom GPTs / OpenAI Actions) directly to your **RhinoTenders Sourcing** buyer workspace in under 2 minutes.

> **Alternative (Zero-Setup MCP)**: If your ChatGPT plan supports remote MCP connectors, connect directly via **OAuth 2.1 + PKCE S256 + DCR** at `https://mcp.rhinotenders.com/sourcing` (or try the free 24h Sandbox at `https://mcp.rhinotenders.com/sourcing/sandbox`).

## Included Files

| File | Purpose |
| --- | --- |
| [`openapi-actions.json`](./openapi-actions.json) | Trimmed **OpenAPI 3.0.3** Actions schema (**16 operations**, strictly under OpenAI's 30-operation ceiling) with `x-openai-isConsequential` annotations. |
| [`instructions.md`](./instructions.md) | Ready-to-paste Custom GPT system prompt enforcing Draft-by-Default procurement governance and Sealed Bid compliance. |

## Setup in ChatGPT (2 Minutes)

1. Open [ChatGPT Explore GPTs -> Create](https://chatgpt.com/gpts/editor).
2. Name your GPT **RhinoTenders Sourcing Copilot** and paste the contents of [`instructions.md`](./instructions.md) into **Instructions**.
3. Add **Conversation starters**:
   - *"Check our approved suppliers for IT infrastructure and flag any compliance risks."*
   - *"Review pending purchase requests ready to convert into RFPs."*
   - *"Summarize our latest awarded consultation for Oracle/SAP Purchase Order creation."*
   - *"Audit our active framework agreements nearing their ceiling."*
4. Click **Create new action** -> **Import from URL**:
   ```text
   https://raw.githubusercontent.com/Meridtechnology/rhinotenders-sourcing-connect/main/chatgpt-gpt/openapi-actions.json
   ```
5. Under **Authentication**, choose **API Key** -> **Bearer** and paste a scoped key generated from **RhinoTenders Sourcing > Connectors Center** (`https://sourcing.rhinotenders.com/integrations`).
6. Set **Privacy Policy URL** to `https://rhinotenders.com/en/privacy-policy` and save.
