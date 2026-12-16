# Outbound Webhook Signature Verification

Every outbound webhook sent by **RhinoTenders Sourcing Connect** includes:

| Header | Example / Meaning |
| --- | --- |
| `X-Rhino-Event` | `consultation.awarded`, `po.issued`, `contract.created`, `purchase_request.created`, ... |
| `X-Rhino-Event-Id` | UUID v4 for idempotent processing on your side |
| `X-Rhino-Schema-Version` | Envelope schema version |
| `X-Rhino-Payload-Format` | `canonical_json`, `oracle_oic_json`, or `cxml_1_2` |
| `X-Rhino-Timestamp` | UTC Unix timestamp (seconds) |
| `X-Rhino-Signature-256` | `sha256=<HMAC_SHA256(rawBody, webhookSecret)>` (lowercase hex) |

## Best Practices

1. Compute the HMAC over the **exact raw HTTP request body bytes** (never re-serialized JSON/XML).
2. Use constant-time comparison (`crypto.timingSafeEqual` in Node.js, `hmac.compare_digest` in Python).
3. Reject deliveries whose `X-Rhino-Timestamp` is outside your replay window (recommended: `300` seconds).
4. Deduplicate deliveries using `X-Rhino-Event-Id` because retries are guaranteed at-least-once.

## Included Reference Implementations

- [`verify-webhook.mjs`](./verify-webhook.mjs) — Zero-dependency Node.js 20+ verifier module.
- [`verify_webhook.py`](./verify_webhook.py) — Zero-dependency Python 3 verifier module.
