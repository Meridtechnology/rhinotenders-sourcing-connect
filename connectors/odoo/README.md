# Odoo Connector (Odoo 16 / 17 / 18)

Official open-source Odoo addon for **RhinoTenders Sourcing Connect ERP**.

## Installation

1. Copy [`rhinotenders_sourcing_connect/`](./rhinotenders_sourcing_connect/) into your Odoo `addons/` directory.
2. Enable Developer Mode in Odoo, click **Update Apps List**, and install **RhinoTenders Sourcing Connect**.
3. Open **Purchases > Configuration > RhinoTenders Connect** (restricted to `purchase.group_purchase_manager`).
4. Enter the API URL (`https://api.rhinotenders.com/api/v1/connect`) and your scoped RhinoTenders Connect API key, then click **Tester la connexion** or **Synchroniser les fournisseurs**.

## Capabilities

- **Connection Verification (`GET /ping`)**: validates HTTPS, API key, and organization scoping with redirects strictly blocked (`allow_redirects=False`).
- **Batch Supplier Panel Sync (`POST /suppliers/batch`)**: pushes up to 200 Odoo suppliers (`res.partner` with `supplier_rank > 0`) with deterministic idempotency keys.
- **Cursor Event Polling (`GET /events?after_id=...`)**: pulls procurement events (`consultation.awarded`, `po.issued`, `contract.created`) without requiring any inbound firewall port.

## License

The Odoo addon in `rhinotenders_sourcing_connect/` is licensed under **GNU LGPL-3.0** in accordance with Odoo Apps Store guidelines. See [LICENSE](./rhinotenders_sourcing_connect/LICENSE).
