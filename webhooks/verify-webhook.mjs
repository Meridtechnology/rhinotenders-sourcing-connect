import crypto from 'node:crypto';

/**
 * Compute the X-Rhino-Signature-256 header value for a raw HTTP body.
 *
 * @param {string | Buffer} rawBody
 * @param {string} secret
 * @returns {string}
 */
export function signRhinoWebhook(rawBody, secret) {
  const digest = crypto
    .createHmac('sha256', secret)
    .update(rawBody)
    .digest('hex');
  return `sha256=${digest}`;
}

/**
 * Verify a RhinoTenders Sourcing Connect webhook delivery with constant-time
 * HMAC comparison and replay window enforcement on X-Rhino-Timestamp.
 *
 * @param {{
 *   rawBody: string | Buffer,
 *   signatureHeader: string | undefined | null,
 *   timestampHeader: string | undefined | null,
 *   secret: string,
 *   maxSkewSeconds?: number,
 *   nowEpochSeconds?: number,
 * }} params
 * @returns {{ valid: boolean, reason?: string }}
 */
export function verifyRhinoWebhook({
  rawBody,
  signatureHeader,
  timestampHeader,
  secret,
  maxSkewSeconds = 300,
  nowEpochSeconds = Math.floor(Date.now() / 1000),
}) {
  if (!secret || typeof secret !== 'string') {
    return { valid: false, reason: 'missing_secret' };
  }
  if (!signatureHeader || typeof signatureHeader !== 'string' || !signatureHeader.startsWith('sha256=')) {
    return { valid: false, reason: 'invalid_signature_format' };
  }
  const tsRaw = String(timestampHeader ?? '').trim();
  if (!/^[1-9]\d{9,11}$/.test(tsRaw)) {
    return { valid: false, reason: 'timestamp_out_of_window' };
  }
  const ts = Number(tsRaw);
  if (!Number.isSafeInteger(ts) || Math.abs(nowEpochSeconds - ts) > maxSkewSeconds) {
    return { valid: false, reason: 'timestamp_out_of_window' };
  }

  const expected = signRhinoWebhook(rawBody, secret);
  const expectedBuf = Buffer.from(expected, 'utf8');
  const providedBuf = Buffer.from(signatureHeader.trim(), 'utf8');

  if (expectedBuf.length !== providedBuf.length) {
    return { valid: false, reason: 'signature_mismatch' };
  }
  if (!crypto.timingSafeEqual(expectedBuf, providedBuf)) {
    return { valid: false, reason: 'signature_mismatch' };
  }

  return { valid: true };
}
