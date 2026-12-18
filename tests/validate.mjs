import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { signRhinoWebhook, verifyRhinoWebhook } from '../webhooks/verify-webhook.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');

function walkFiles(dir) {
  const results = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === '.git' || entry.name === 'node_modules' || entry.name === '__pycache__') continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...walkFiles(full));
    } else {
      results.push(full);
    }
  }
  return results;
}

const ALL_FILES = walkFiles(ROOT);

test('all JSON files parse cleanly', () => {
  const jsonFiles = ALL_FILES.filter((f) => f.endsWith('.json'));
  assert.ok(jsonFiles.length >= 10, `Expected at least 10 JSON files, got ${jsonFiles.length}`);
  for (const file of jsonFiles) {
    const raw = fs.readFileSync(file, 'utf8');
    assert.doesNotThrow(() => JSON.parse(raw), `Invalid JSON in ${path.relative(ROOT, file)}`);
  }
});

test('server.json conforms to MCP Registry 2025-12-11 requirements', () => {
  const srv = JSON.parse(fs.readFileSync(path.join(ROOT, 'server.json'), 'utf8'));
  assert.equal(srv.$schema, 'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json');
  assert.equal(srv.name, 'com.rhinotenders/sourcing-mcp');
  assert.ok(srv.description.length <= 100, `Description too long (${srv.description.length} > 100)`);
  assert.equal(srv.websiteUrl, 'https://sourcing.rhinotenders.com/integration');
  assert.equal(srv.repository.source, 'github');
  assert.ok(Array.isArray(srv.remotes) && srv.remotes.length >= 2);
  assert.equal(srv.remotes[0].url, 'https://mcp.rhinotenders.com/sourcing');
  for (const remote of srv.remotes) {
    assert.equal(remote.type, 'streamable-http');
    assert.ok(remote.url.startsWith('https://'));
  }
});

test('glama.json declares schema and maintainer', () => {
  const glama = JSON.parse(fs.readFileSync(path.join(ROOT, 'glama.json'), 'utf8'));
  assert.equal(glama.$schema, 'https://glama.ai/mcp/schemas/server.json');
  assert.ok(Array.isArray(glama.maintainers) && glama.maintainers.length > 0);
});

test('OpenAPI 3.0.3 and Postman v2.1 collections contain expected routes', () => {
  const oa = JSON.parse(fs.readFileSync(path.join(ROOT, 'openapi/openapi.json'), 'utf8'));
  assert.equal(oa.openapi, '3.0.3');
  assert.ok(Object.keys(oa.paths).length >= 15);
  assert.ok('/mcp' in oa.paths);

  const pm = JSON.parse(fs.readFileSync(path.join(ROOT, 'postman/rhinotenders-sourcing-connect.postman_collection.json'), 'utf8'));
  assert.ok(Array.isArray(pm.item) && pm.item.length >= 17);
});

test('webhook HMAC-SHA256 verifier accepts valid delivery and rejects tampered/expired ones', () => {
  const secret = 'whsec_test_only_not_real';
  const body = JSON.stringify({ event: 'consultation.awarded', data: { tender_id: 42 } });
  const now = 1765872000;
  const sig = signRhinoWebhook(body, secret);

  assert.equal(verifyRhinoWebhook({ rawBody: body, signatureHeader: sig, timestampHeader: String(now), secret, nowEpochSeconds: now }).valid, true);
  assert.equal(verifyRhinoWebhook({ rawBody: body + ' ', signatureHeader: sig, timestampHeader: String(now), secret, nowEpochSeconds: now }).valid, false);
  assert.equal(verifyRhinoWebhook({ rawBody: body, signatureHeader: sig, timestampHeader: String(now - 600), secret, nowEpochSeconds: now }).valid, false);
  assert.equal(verifyRhinoWebhook({ rawBody: body, signatureHeader: sig, timestampHeader: `${now}abc`, secret, nowEpochSeconds: now }).valid, false);
  assert.equal(verifyRhinoWebhook({ rawBody: body, signatureHeader: 'invalid', timestampHeader: String(now), secret, nowEpochSeconds: now }).valid, false);
});

test('zero secrets, zero real API keys, and zero customer-specific references in public repo', () => {
  const forbiddenPatterns = [
    { name: 'client name GEAT', re: /\bgeat\b/i },
    { name: 'staging or preprod URL', re: /(preprod\.rhinotenders\.com|staging-bid\.rhinotenders\.com|urkuad1xz3)/i },
    { name: 'live connect key', re: /\brt_conn_live_[0-9a-f]{24,}/i },
    { name: 'live bearer token', re: /\brt_(live|prod)_[a-zA-Z0-9]{16,}/ },
    { name: 'rhinobid live agent token', re: /\brb_agt_[0-9a-f]{24,}/i },
    { name: 'live webhook secret', re: /\bwhsec_[A-Za-z0-9]{32,}\b/ },
    { name: 'JWT token', re: /\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/ },
    { name: 'private key block', re: /-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----/ },
    { name: 'AWS access key', re: /\bAKIA[0-9A-Z]{16}\b/ },
    { name: 'AI signature', re: /Co-Authored-By:\s*(Claude|Gemini|Antigravity|OpenAI)/i },
  ];

  for (const file of ALL_FILES) {
    if (file === path.join(ROOT, 'tests', 'validate.mjs')) continue;
    const raw = fs.readFileSync(file, 'utf8');
    for (const { name, re } of forbiddenPatterns) {
      assert.equal(re.test(raw), false, `Forbidden pattern (${name}) found in ${path.relative(ROOT, file)}`);
    }
  }
});
