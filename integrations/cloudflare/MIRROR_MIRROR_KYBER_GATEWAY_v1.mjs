/**
 * TDOC — MIRROR × MIRROR / GAIA-NEXUS / KYBER CRYSTAL
 * VERSION: 1.0.0 — 2026-10-10 — PRIVATE REVIEW CANDIDATE
 *
 * TARGET: Cloudflare Workers (module syntax). This is NOT deployed by this commit.
 * SOURCE CLASSIFICATION: PRIVATE. Do not publish this file or source documents.
 *
 * Referenced source designs, not imported executable authorities:
 *  - "Dual Kyber Crystalline Matrix Core Engine" (Google Doc, 2026-10-10)
 *  - "HyperTerminal Polyglot OS - Sovereign Sovereign Matrix Console" (2026-10-10)
 *  - "GAIA-NEXUS // 4D Spatial Audio-Visual Pipeline Runtime" (2026-10-06)
 *  - "binary architecture security matrix" — pending exact source identification
 *
 * PURPOSE: real, bounded SHA-256 byte-integrity verification against an
 * operator-pinned trusted digest. The application intentionally DOES NOT
 * implement, emulate, or certify ML-KEM/Kyber, QKD, cryptographic key
 * exchange, lattice security, TLS, or post-quantum encryption.
 *
 * Deployment gates:
 *  1. Review private source, dependency provenance and secure configuration.
 *  2. Disable public workers.dev, preview, and custom-domain exposure OR
 *     enforce Cloudflare Access over every URL; validate JWT when required.
 *  3. Configure GAIA_MIRROR_RELEASE="approved_private" only after access checks.
 *  4. Provision a >=32-character random GAIA_MIRROR_HMAC_SECRET as a secret.
 *  5. Provision trusted 64-character hex SHA-256 pins for each approved source,
 *     as secrets/environment bindings. Never pin unreviewed source revisions.
 *  6. No automatic GitHub Pages/public mirror or publishing.
 *  7. Verify runtime behavior and retain a redacted evidence receipt.
 *
 * Request to POST /v1/verify: JSON
 *   {"schema":"gaia.mirror.verify/v1",
 *    "artifact":"kyber-crystal"|"hyperterminal"|"gaia-nexus"|"binary-security-matrix",
 *    "sha256":"<64-hex>", "data_base64":"<base64 bytes>"}
 * Authentication:
 *   X-Gaia-Timestamp: Unix milliseconds (decimal)
 *   X-Gaia-Signature: hex(HMAC-SHA256(secret, timestamp + "\n" + RAW_JSON_BODY))
 *   no CORS, no cookies, no query-string credentials.
 * The response is a byte-integrity result ONLY, not cryptographic certification.
 */

const CONFIG = Object.freeze({
  schema: "gaia.mirror.verify/v1",
  maxRequestBytes: 262144,
  maxArtifactBytes: 180000,
  maxTimestampSkewMs: 300000,
  digestPattern: /^[0-9a-f]{64}$/i,
  signaturePattern: /^[0-9a-f]{64}$/i,
  pins: Object.freeze({
    "kyber-crystal": "GAIA_SHA256_KYBER",
    "hyperterminal": "GAIA_SHA256_HYPERTERMINAL",
    "gaia-nexus": "GAIA_SHA256_NEXUS",
    "binary-security-matrix": "GAIA_SHA256_BINARY_SECURITY_MATRIX"
  })
});
const te = new TextEncoder();
const td = new TextDecoder("utf-8", { fatal: true });

function response(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store, private, max-age=0",
      "X-Content-Type-Options": "nosniff",
      "X-Frame-Options": "DENY",
      "Referrer-Policy": "no-referrer",
      "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
      "Cross-Origin-Resource-Policy": "same-origin",
      "Permissions-Policy": "camera=(), microphone=(), geolocation=()"
    }
  });
}
function hex(bytes) {
  return [...bytes].map(b => b.toString(16).padStart(2, "0")).join("");
}
function equalHex(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== 64 || b.length !== 64) return false;
  let difference = 0;
  for (let i = 0; i < 64; i++) difference |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return difference === 0;
}
async function readBounded(body, limit) {
  if (!body) return new Uint8Array();
  const reader = body.getReader();
  const chunks = [];
  let total = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      total += value.byteLength;
      if (total > limit) throw new RangeError("request exceeded byte limit");
      chunks.push(value);
    }
  } finally { reader.releaseLock(); }
  const out = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) { out.set(chunk, offset); offset += chunk.byteLength; }
  return out;
}
async function isAuthorized(request, rawBody, env) {
  const secret = env.GAIA_MIRROR_HMAC_SECRET;
  if (typeof secret !== "string" || secret.length < 32) return false;
  const timestamp = request.headers.get("X-Gaia-Timestamp") || "";
  const signature = request.headers.get("X-Gaia-Signature") || "";
  if (!/^[1-9][0-9]{12}$/.test(timestamp) || !CONFIG.signaturePattern.test(signature)) return false;
  const t = Number(timestamp);
  if (!Number.isSafeInteger(t) || Math.abs(Date.now() - t) > CONFIG.maxTimestampSkewMs) return false;
  const key = await crypto.subtle.importKey(
    "raw", te.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const signatureBytes = await crypto.subtle.sign(
    "HMAC", key, te.encode(timestamp + "\n" + rawBody));
  return equalHex(hex(new Uint8Array(signatureBytes)), signature.toLowerCase());
}
async function verifyArtifact(obj, env) {
  if (!obj || obj.schema !== CONFIG.schema || typeof obj.artifact !== "string" ||
      !Object.prototype.hasOwnProperty.call(CONFIG.pins, obj.artifact) ||
      typeof obj.sha256 !== "string" || !CONFIG.digestPattern.test(obj.sha256) ||
      typeof obj.data_base64 !== "string") {
    return response(400, { schema: CONFIG.schema, verified: false, reason: "invalid_request" });
  }
  const pinned = env[CONFIG.pins[obj.artifact]];
  if (typeof pinned !== "string" || !CONFIG.digestPattern.test(pinned)) {
    return response(503, { schema: CONFIG.schema, verified: false, reason: "trusted_pin_not_configured" });
  }
  const encoded = obj.data_base64;
  if (encoded.length > Math.ceil(CONFIG.maxArtifactBytes / 3) * 4 + 4 ||
      !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(encoded)) {
    return response(400, { schema: CONFIG.schema, verified: false, reason: "invalid_base64_or_size" });
  }
  let bytes;
  try { bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0)); }
  catch { return response(400, { schema: CONFIG.schema, verified: false, reason: "invalid_base64" }); }
  if (bytes.byteLength > CONFIG.maxArtifactBytes) {
    return response(413, { schema: CONFIG.schema, verified: false, reason: "artifact_too_large" });
  }
  const digest = hex(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)));
  const verified = equalHex(digest, obj.sha256.toLowerCase()) &&
                   equalHex(digest, pinned.toLowerCase());
  return response(verified ? 200 : 422, {
    schema: CONFIG.schema,
    artifact: obj.artifact,
    verified,
    scope: "sha256_byte_integrity_against_operator_pinned_digest",
    size_bytes: bytes.byteLength,
    observed_sha256: digest,
    post_quantum_cryptography_verified: false,
    source_provenance_verified: false,
    production_ready: false
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/v1/verify" || request.method !== "POST") {
      return response(404, { error: "not_found" });
    }
    // Private release lock. Do not route this Worker publicly without Access.
    if (env.GAIA_MIRROR_RELEASE !== "approved_private") {
      return response(503, { error: "release_locked" });
    }
    if ((request.headers.get("Content-Type") || "").split(";")[0].trim().toLowerCase() !== "application/json") {
      return response(415, { error: "unsupported_media_type" });
    }
    const advertised = request.headers.get("Content-Length");
    if (advertised !== null && Number(advertised) > CONFIG.maxRequestBytes) {
      return response(413, { error: "request_too_large" });
    }
    let raw;
    try { raw = td.decode(await readBounded(request.body, CONFIG.maxRequestBytes)); }
    catch { return response(413, { error: "invalid_request_encoding_or_size" }); }
    if (!(await isAuthorized(request, raw, env))) {
      return response(401, { error: "unauthorized" });
    }
    let parsed;
    try { parsed = JSON.parse(raw); }
    catch { return response(400, { error: "invalid_json" }); }
    return verifyArtifact(parsed, env);
  }
};
