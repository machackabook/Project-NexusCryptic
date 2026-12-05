# CRYPTIC COMMSAT — Telecommunications Foundation

**Document:** TDOC-COMMSAT-FOUNDATION-001  
**Revision:** 1.0.0  
**Status:** Architecture baseline / implementation not yet certified  
**Repository:** Project-NexusCryptic  
**Governing platform:** CRYPTIC COMMSAT  
**Communications client:** AZAZEL Voice

## 1. Mission

Build a Cryptic-controlled communications system that begins with authenticated private IP messaging and voice, then gains lawful public telephone interconnection and satellite access. Cryptic owns the application, identity, directory, routing policy, cryptographic trust model, and evidence ledger. Carriers, SIP trunk providers, and satellite operators are access partners until Cryptic independently obtains the required authorizations and infrastructure.

## 2. System boundaries

| Plane | Responsibility | Initial implementation boundary |
|---|---|---|
| Cryptic Authority | Organization, users, roles, enrollment, device trust, revocation | Cryptic-controlled identity service |
| AZAZEL Voice | Contacts, conversations, presence, call UI, client notifications | Desktop/web client first; mobile client follows |
| Signaling | Session setup, call negotiation, presence | Authenticated HTTPS and secure WebSocket |
| Media | Real-time voice/video | WebRTC with DTLS-SRTP; TURN/media relay where required |
| Messaging | Durable delivery, receipts, attachment references | E2EE payloads; server stores routing metadata and encrypted envelopes |
| Network | LAN, VPN, Internet, relay selection | Private LAN and authenticated WireGuard-compatible overlay first |
| Trust Fabric | Key lifecycle, signatures, device proofs, event receipts | Established cryptographic libraries and versioned protocols |
| Cloud control plane | Public API, signaling coordination, edge routing, rate limits | Cloudflare Workers / Durable Objects where verified and appropriate |
| Durable records | Directory metadata, device registry, queue metadata, event references | D1 for structured metadata; encrypted object storage for permitted blobs |
| COMMSAT access | Carrier, PSTN, satellite backhaul and future space segment | Provider interfaces first; no spectrum or spacecraft operation implied |

Cloudflare is a control-plane and edge option, not the voice-media plane. WebRTC media should use direct peer paths or purpose-built TURN/SFU infrastructure. Do not attempt to transport continuous voice media through ordinary Worker request handlers.

## 3. Identity and enrollment

Separate person identity from device identity.

- Organization: `cryptic`
- Internal user address: `user@voice.cryptic.internal` (provisional namespace)
- Device identity: `node:<platform>:<stable-device-id>`
- Roles: Architect, Operator, Member, Auditor, Service
- A user may enroll multiple devices.
- Each device generates and protects its own private key locally.
- Enrollment requires an out-of-band fingerprint/QR confirmation by an already trusted authority.
- Revocation invalidates device credentials and active sessions.
- Recovery uses a separately protected recovery process; no shared universal private key.

Do not treat a username, email address, device label, or self-asserted public key as proof of identity.

## 4. Messaging and voice transport

### Private messaging

1. Authenticate user and enrolled device.
2. Resolve recipient through the trusted directory.
3. Encrypt the message on the sender device using an established, audited E2EE protocol.
4. Route the opaque encrypted envelope over HTTPS/WSS.
5. Queue durably when the recipient is offline.
6. Deliver and return distinct accepted, delivered, and read receipts.
7. Append a signed metadata receipt; do not place plaintext message content or private keys in the ledger.

### Voice calling

1. Authenticate both endpoint identities.
2. Negotiate a call through authenticated WebSocket signaling.
3. Exchange ICE candidates and establish the best available path.
4. Protect media with WebRTC DTLS-SRTP.
5. Use TURN when NAT/firewall conditions prevent direct connectivity.
6. Record call lifecycle metadata separately from media content.
7. Distinguish initiated, ringing, connected, ended, and failed states.

A call that traverses a PSTN carrier is not automatically end-to-end encrypted across the carrier network. The client must disclose the security boundary.

## 5. Progressive service stages

### Stage I — Private Cryptic network

- Authenticated device enrollment and revocation.
- Private directory and user-to-user messaging.
- Offline queue and delivery receipts.
- One-to-one WebRTC voice calls.
- LAN first; authenticated VPN for remote enrolled devices.
- AZAZEL Voice graphical client.
- Signed, append-only operational receipts.

**Exit gate:** real device-to-device tests, unknown-device rejection, offline delivery, replay protection, verified call audio, and independent ledger verification.

### Stage II — Public telephone interconnection

- Select an authorized SIP trunk / CPaaS partner.
- Obtain numbers through eligible numbering channels.
- Implement number assignment, porting, caller identity, emergency calling, and lawful intercept/retention obligations where applicable.
- Implement SMS/MMS only through authorized messaging routes and required registration/compliance.
- Clearly label the boundary between Cryptic private identities and public telephone numbers.

**Exit gate:** provider approval, legal/compliance review, emergency-calling tests, caller-ID authentication requirements, messaging registration, billing and abuse controls.

### Stage III — Satellite-connected service

- Integrate a commercial satellite operator or authorized satellite terminal as a backhaul.
- Preserve the same Cryptic identity and application protocols across terrestrial and satellite paths.
- Design for higher latency, constrained bandwidth, intermittent links, and store-and-forward messaging.
- Validate terminal certification, service terms, coverage, and permitted use.

**Exit gate:** authorized provider service, field-tested link behavior, latency/bandwidth budgets, secure failover, and user-visible availability status.

### Stage IV — Independent satellite operations

A future independent space segment requires separate engineering, financing, licensing, spectrum coordination, orbital coordination, launch arrangements, ground-station authorizations, interference controls, debris mitigation, and operational safety. This architecture does not grant or imply any such authorization.

## 6. Cloudflare integration boundary

Existing Cloudflare resources were observed in the connected account, including `cryptic-message-bus`, `gaia-genesis-device-relay`, `nexus-penguin-relay-v1`, and D1 databases including `cryptic-sos-mesh`. The inspected D1 inventory reported zero application tables. These are **candidates only**; this document does not certify their code, bindings, authentication, access controls, or production readiness.

Proposed mapping after source review:

- Workers: authenticated API gateway, enrollment endpoints, signaling coordination, rate limiting.
- Durable Objects: call/session coordination, presence, bounded per-room state where appropriate.
- D1: user/device directory metadata, queue metadata, service configuration, non-sensitive event indexes.
- R2: encrypted attachments or export bundles only, with explicit retention and access policy.
- TURN/SFU: separate media infrastructure; do not store or proxy continuous media in Workers.
- Cloudflare Access: administrative surfaces only, with least-privilege policies.

Do not create a new route, deploy a Worker, bind an existing database, or change an existing production service until its source, bindings, authentication, permissions, and rollback path have been inspected.

## 7. GAIA Nexus Memory Bridge integration

Use the Memory Bridge for durable project knowledge: architecture decisions, interface contracts, implementation milestones, test receipts, deployment references, and change provenance.

Do not store:
- message plaintext or call recordings;
- private keys, tokens, cookies, recovery codes;
- subscriber PII, precise location, or billing data;
- raw call metadata beyond the minimum approved project evidence.

Memory records are attributed context, not runtime authorization. Ledger integrity is not proof that a claim is true. Provider sync is not enabled merely because a connector is listed.

## 8. Security and privacy invariants

- Deny by default; authenticate every device and service.
- Separate user authorization from device authentication.
- Use established cryptographic protocols; do not invent cryptography.
- No public service route until abuse controls, authentication, rate limits, and monitoring are verified.
- Never downgrade an E2EE conversation to ordinary SMS without an explicit user action and clear warning.
- Minimize metadata and define retention before collecting it.
- Protect secrets in provider secret stores; never commit secrets.
- Keep test, staging, and production resources distinct.
- Treat received files and device commands as untrusted until independently validated and explicitly authorized.
- Keep emergency calling, public numbering, carrier interconnection, and satellite spectrum compliance as explicit launch gates.

## 9. First implementation sequence

1. Inventory repository source and current Cloudflare Worker code/settings.
2. Define versioned identity, enrollment, directory, message-envelope, call-session, and receipt schemas.
3. Implement local-first identity and device enrollment.
4. Implement private messaging and offline delivery.
5. Implement authenticated signaling and WebRTC voice.
6. Build AZAZEL Voice client flows and accessibility requirements.
7. Add security, recovery, abuse, and interoperability tests.
8. Integrate Cloudflare control-plane services only after review.
9. Record evidence in the Memory Bridge and repository.
10. Begin carrier and satellite provider diligence as separate regulated workstreams.

## 10. Verification language

Use only these states: **PROPOSED**, **IMPLEMENTED**, **TESTED**, **VERIFIED**, **DEPLOYED**. Each transition requires evidence. A design document, repository commit, API credential, successful metadata read, or workflow run is not proof of a functioning communications service.

Governing sequence: **IDENTITY → TRUST → TRANSPORT → COMMUNICATION → VERIFICATION**.
