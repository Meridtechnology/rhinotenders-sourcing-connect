# n8n, Make & Power Automate Templates

Importable workflow templates for **RhinoTenders Sourcing Connect**.

- **API Base URL:** `https://api.rhinotenders.com/api/v1/connect`
- **OpenAPI 3.0.3 (direct import in Power Automate Custom Connector):** [`../../openapi/openapi.json`](../../openapi/openapi.json)

## Included n8n Workflows (`Workflows > Import from File`)

1. [`01-sync-suppliers.json`](./01-sync-suppliers.json) — Batch upsert suppliers to `POST /suppliers/batch` with `Idempotency-Key`.
2. [`02-pr-to-sourcing.json`](./02-pr-to-sourcing.json) — Receive an ERP purchase requisition webhook and create a purchase request in RhinoTenders (`POST /purchase-requests`) with optional automatic RFQ draft creation.
3. [`03-award-to-erp-po.json`](./03-award-to-erp-po.json) — Receive `consultation.awarded` webhooks and fetch the full validated `/consultations/{tenderId}/award-package` ready for ERP purchase order creation.

## Configuration

Set the `RHINO_CONNECT_KEY` environment variable in n8n / Make / Power Automate (never hardcode API keys inside workflow JSON files). For webhook endpoints exposed to the public internet, verify `X-Rhino-Signature-256` using [`../../webhooks/`](../../webhooks/).
