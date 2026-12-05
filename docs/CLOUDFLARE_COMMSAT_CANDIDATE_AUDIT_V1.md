# Cloudflare Read-Only COMMSAT Candidate Audit

**TDOC-COMMSAT-CLOUDFLARE-AUDIT-001 / v1.0.0**  
**Inspection date:** 2026-12-05  
**Method:** authenticated read-only Cloudflare API inventory, Worker settings read, static source indicator scan  
**Deployment or mutation:** none

## Account inventory

The authenticated Cloudflare profile is `machackabook@gmail.com`. The account inventory exposed a Cryptic resources account with 14 Worker scripts, six D1 databases, and one Durable Object namespace. The D1 metadata read returned `num_tables: 0` for each listed database at inspection time.

Relevant existing resources:
- Worker: `cryptic-message-bus`
- Worker: `gaia-genesis-device-relay`
- Worker: `nexus-penguin-relay-v1`
- Worker: `cryptic-sos-mesh`
- D1: `cryptic-sos-mesh`
- D1: `nexus-penguin-relay-v1`
- Durable Object namespace: `gaia-genesis-device-relay_GaiaRelay`

## Worker settings and source indicators

The following checks only searched retrieved Worker source text for selected implementation markers. They are not semantic code review, penetration testing, protocol validation, or proof that a feature works.

| Worker | Observed binding | Static indicators found | Initial disposition |
|---|---|---|---|
| `cryptic-message-bus` | Secret binding name `CRYPTIC_BUS_KEY` | Crypto-related primitives, origin/CORS text, TURN/STUN/ICE text. No WebSocket, auth-header, rate-limit, D1, or Durable Object marker detected by this scan. | Do not use as the COMMSAT signaling service without full review. |
| `gaia-genesis-device-relay` | Durable Object namespace `GAIA_RELAY` | WebSocket, authorization-header, Durable Object, and TURN/STUN/ICE markers. No crypto primitive, origin policy, rate-limit, or D1 marker detected by this scan. | Candidate for relay coordination research only; identity, cryptographic protection, abuse controls, and media boundary remain unverified. |
| `nexus-penguin-relay-v1` | D1 binding `RELAY_DB` | Authorization-header, crypto-related, rate-limit, D1, and TURN/STUN/ICE markers. No WebSocket or Durable Object marker detected by this scan. | Candidate for authenticated control/API work; not yet validated as real-time signaling or media transport. |

The API read of `cryptic-message-bus` settings exposed the binding name only; no secret value was retrieved or recorded.

## Decision

No existing Worker is promoted as the COMMSAT backend by this audit. Preserve all existing routes and production resources. Before any reuse:
1. Inspect complete source and dependency/build provenance.
2. Verify authentication, authorization, device binding, replay protection, origin policy, and rate limiting.
3. Review Durable Object and D1 schemas, migrations, and data retention.
4. Add negative and abuse tests.
5. Verify real signaling behavior and media routing separately.
6. Define rollback and observability.
7. Promote only through an approved pull request and deployment gate.

No D1 schema, Worker, route, DNS record, secret, R2 bucket, carrier connection, or satellite configuration was changed.
