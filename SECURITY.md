# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in any RhinoTenders Sourcing Connect ERP connector, Odoo module, on-premise gateway, or the Sourcing MCP server, please report it responsibly by emailing **contact@rhinotenders.com** with `[Security Sourcing Connect]` in the subject line.

Please do not open public GitHub issues for undisclosed security vulnerabilities. We acknowledge reports within 48 business hours.

## Security Guarantees

- **Zero Secrets in Repository:** All API keys, OAuth2 credentials, and webhook secrets must be injected via environment variables or a secret vault (Oracle Wallet, HashiCorp Vault, Kubernetes Secrets, Odoo encrypted settings).
- **HTTPS Only & No Redirect Token Leakage:** Both the on-premise gateway and the Odoo connector enforce HTTPS and strictly block HTTP redirects to prevent Bearer token leakage.
- **Draft-by-Default MCP Governance:** Write tools exposed over the Sourcing MCP server only create private drafts or `candidate` suppliers. No consultation is ever published, no supplier email is ever sent, and no contract is ever awarded without explicit human buyer action.
- **Sealed Bids & Law 18-07:** Sealed bids remain strictly locked (`HTTP 423`), and directory supplier emails are never exposed to API or MCP callers.
