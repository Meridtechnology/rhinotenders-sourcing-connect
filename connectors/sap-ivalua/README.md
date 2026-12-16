# SAP S/4HANA (CPI / Ariba) & Ivalua Connector (cXML 1.2 & REST)

Connect **SAP S/4HANA**, **SAP Integration Suite (CPI)**, **SAP Ariba**, or **Ivalua** to **RhinoTenders Sourcing Connect** using native **cXML 1.2** or the canonical REST API.

- **API Base URL:** `https://api.rhinotenders.com/api/v1/connect`
- **Inbound cXML 1.2 Endpoint:** `POST https://api.rhinotenders.com/api/v1/connect/cxml` (`Content-Type: application/xml; charset=utf-8`, `Authorization: Bearer <YOUR_RHINO_CONNECT_KEY>`)
- **SAP MM Staging CSV Export:** `GET https://api.rhinotenders.com/api/v1/connect/consultations/{tenderId}/award-package.csv?preset=sap`

## Outbound cXML 1.2 Webhooks

In **RhinoTenders Sourcing > Integrations > Outbound Webhooks**, select payload format **`cxml_1_2`**:
- `po.issued` is emitted as `<Request><OrderRequest>` (`orderType="regular"`).
- `consultation.awarded` is emitted as `<Message><QuoteMessage>` conforming to `Quote.dtd`.
- All other procurement events are emitted as `<Request><StatusUpdateRequest>`.

## Inbound cXML 1.2 Payloads

- [`cxml-requisition-sample.xml`](./cxml-requisition-sample.xml) — Create a purchase request (`RequisitionRequest`, accepts both `<ItemIn>` and `<ItemOut>`).
- [`cxml-order-sample.xml`](./cxml-order-sample.xml) — Sync an ERP purchase order back to an awarded submission (`OrderRequest`).
- Deduplication runs automatically on `cXML@payloadID` (or via the HTTP `Idempotency-Key` header).

## Included Files

- [`sap-cpi-field-mapping.json`](./sap-cpi-field-mapping.json) — SAP MM (`LIFNR`, `BANFN`, `EBELN`, `EVRTN`) field mapping.
- [`cxml-requisition-sample.xml`](./cxml-requisition-sample.xml) — Valid cXML 1.2 `RequisitionRequest` sample.
- [`cxml-order-sample.xml`](./cxml-order-sample.xml) — Valid cXML 1.2 `OrderRequest` sample.
