# Oracle Fusion Cloud (OIC) & Oracle EBS Connector

Connect Oracle Fusion Cloud Procurement (via Oracle Integration Cloud Gen 2 / OIC 3) or Oracle E-Business Suite (via PL/SQL or the closed-firewall on-premise gateway) to **RhinoTenders Sourcing Connect**.

- **API Base URL:** `https://api.rhinotenders.com/api/v1/connect`
- **OpenAPI 3.0.3 (direct import in OIC REST Adapter):** [`../../openapi/openapi.json`](../../openapi/openapi.json)
- **Postman Collection v2.1:** [`../../postman/rhinotenders-sourcing-connect.postman_collection.json`](../../postman/rhinotenders-sourcing-connect.postman_collection.json)
- **Documentation & Architecture Overview:** https://sourcing.rhinotenders.com/integration

## Option A: Oracle Fusion Cloud + Oracle Integration Cloud (OIC Gen 2 / OIC 3)

1. In **RhinoTenders Sourcing > Integrations** (`https://sourcing.rhinotenders.com/integrations`), create a scoped **Connect API key** with the **Oracle Fusion / OIC** profile.
2. In OIC, create a **REST Adapter** connection and import [`../../openapi/openapi.json`](../../openapi/openapi.json) (strict OpenAPI 3.0.3 with `operationId` on every route and slash-safe external reference handling).
3. Configure outbound authentication with `Authorization: Bearer <YOUR_RHINO_CONNECT_KEY>` and pass a deterministic `Idempotency-Key` header on `POST /purchase-requests` and `POST /purchase-orders/sync`.
4. Configure an outbound webhook in RhinoTenders using payload format **`oracle_oic_json`** with **OAuth 2.0 Client Credentials** (Oracle IDCS) or **Basic Auth**.
5. For staging or spreadsheet-assisted PO import, `GET /consultations/{tenderId}/award-package.csv?preset=oracle_fbdi` outputs a unified staging CSV aligned with `PO_HEADERS_INTERFACE` / `PO_LINES_INTERFACE` column names (intended for OIC / ETL / `POPurchaseOrderImportTemplate.xlsm`; do not submit directly as a multi-file UCM FBDI ZIP archive).

## Option B: Oracle EBS / Closed Firewall (No Inbound Port)

1. Deploy the zero-dependency Python/Docker gateway in [`../onprem-gateway`](../onprem-gateway/) (outbound HTTPS polling only via `GET /events?after_id=...`).
2. Or poll directly from Oracle PL/SQL using [`oracle-ebs-plsql-example.sql`](./oracle-ebs-plsql-example.sql) (`APEX_WEB_SERVICE` / `UTL_HTTP`) with your API key stored in Oracle Wallet.

## Included Files

- [`oracle-oic-mapping.json`](./oracle-oic-mapping.json) — Canonical field mapping for suppliers, requisitions, award-to-PO sync, and blanket purchase agreements (BPA).
- [`oracle-ebs-plsql-example.sql`](./oracle-ebs-plsql-example.sql) — Outbound HTTPS cursor-polling example for Oracle EBS / APEX.
