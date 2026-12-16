# On-Premise Closed-Firewall Gateway

Lightweight outbound-only HTTPS event polling gateway (Python 3 stdlib, zero external dependencies). Designed for enterprise ERPs behind strict firewalls (Oracle EBS, SAP PI/PO, Sage, Dynamics) where opening an inbound webhook port is not permitted.

## Quick Start

1. Copy `.env.example` to `.env` and set your scoped `RHINO_CONNECT_KEY` (scope: `events:read`).
2. Start with Docker Compose:
   ```bash
   docker compose up -d
   ```
   Or run directly with Python 3.10+:
   ```bash
   RHINO_CONNECT_KEY="<your-key>" python3 rhinotenders-connect-agent.py
   ```
3. Each event (`consultation.awarded`, `po.issued`, `contract.created`, etc.) is atomically written to `./data/outbox/000000000001_<uuid>.json` for ingestion by your ERP (`UTL_FILE`, SAP PI/PO file adapter, Sage, custom ETL).

## Security Properties

- **Outbound HTTPS only** — no inbound port required.
- **No Redirects** — `NoRedirectHandler` blocks all HTTP 30x redirects so Bearer tokens can never leak.
- **Atomic Cursor & Event Writes** — `0o600` permissions, `fsync`, `os.replace`, path-traversal guard, and 10 MB response cap.
- **Non-Root Container** — runs as unprivileged `appuser` inside `python:3.12-slim`.
