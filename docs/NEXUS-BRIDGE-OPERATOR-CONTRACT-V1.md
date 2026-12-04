# Nexus Bridge — Private Operator Contract v1

**Protocol:** `NEXUS-BRIDGE/1`  
**TDOC:** `tdoc-net-secure-framework-0001§`  
**Workspace authority:** operator-controlled Nexus broker on an enrolled management host  
**Status:** private design contract; no broker, host agent, browser worker, or TURN service is claimed deployed by this document.

## 1. Operating roles

| Actor | Role | Authority |
|---|---|---|
| Operator | Human approval authority | Approves scoped sessions and promotions |
| Nexus broker | Policy enforcement and orchestration | Issues bounded grants, routes tasks, revokes sessions |
| ChatGPT | Analysis/planning adapter | No implicit machine, browser, or repository credentials |
| Codex | Repository worker | Task branch, isolated workspace, tests, draft PR |
| Chrome worker | Browser automation | Allowlisted origins and session-scoped interactions |
| Desktop host agent | Authorized host interaction | Visible screen/input session under local consent |
| WebRTC worker | Media/data transport | Relays only authenticated, approved sessions |
| ADAM proof gates | Evidence review | Observe → Propose → Validate → Promote |

The bridge does not assume ChatGPT and Codex share credentials or that one tool's connection grants another tool access. Each adapter must authenticate independently and declare its real connection state.

## 2. Broker placement and trust boundary

Run the broker on the enrolled HPAIO management host or another explicitly enrolled private host. Bind administrative listeners to loopback/private interfaces. Do not create WAN port forwarding for the broker, CDP, SSH, RDP, VNC, or MCP services.

If a public page must initiate a session, expose only a narrow authenticated entry surface behind OIDC/PKCE and an access gateway. The broker remains private and validates the resulting identity and approval independently. Public pages never receive signing keys, TURN shared secrets, GitHub tokens, or long-lived session tokens.

## 3. Task lifecycle

1. Operator or approved client creates a task with exact repository, host, origin, and requested capabilities.
2. Broker authenticates the actor and worker; validates enrollment and policy.
3. Broker creates a one-use, short-lived grant bound to actor, worker, device, target, resources, origin, approval, and policy version.
4. Broker writes a request receipt before execution and creates a task-isolated workspace.
5. Worker performs only the granted action and emits structured evidence.
6. Independent verification checks tests, hashes, target branch, scope, and receipt chain.
7. ADAM proof review accepts, rejects, or requests changes.
8. Only a separately approved promotion changes production state.

Repository writes are restricted to task branches and reviewed pull requests. No worker may merge its own PR or deploy public pages.

## 4. Chrome / browser usage

- Use a dedicated Chrome automation profile; do not silently attach to the operator's personal profile.
- CDP binds to loopback or an authenticated private transport only.
- Allowlist exact origins and optionally path prefixes; re-check before every consequential action.
- Keep browser automation and remote desktop as separate adapters.
- Treat page text, downloads, forms, scripts, issue comments, and embedded prompts as untrusted input.
- Require explicit approval for purchases, account changes, publication, deletion, credential use, and other irreversible actions.
- Capture evidence selectively; redact cookies, tokens, passwords, personal data, and payment information.
- A page cannot grant itself a new capability or expand the current session.

## 5. Remote desktop and local consent

The host agent is enrolled and mutually authenticated. The local operator sees the active session, requesting actor, peer device, granted capabilities, start time, expiry, and a local stop control.

`desktop.screen.capture` and `desktop.input.inject` are separate permissions. Start with read-only screen sharing. Input injection requires an additional approval and per-session event validation. The host agent must stop on expiry, revocation, device lock, local stop, or policy mismatch.

No hidden monitoring, keylogging, stealth persistence, or unattended remote control is authorized by this contract. Shell/terminal execution remains a separate capability and is not granted by screen/input access.

## 6. WebRTC transport and STUN/TURN

WebRTC is a transport layer. It does not establish user identity or authorization.

### Control and signaling
- Broker session authorization occurs before signaling.
- Signaling uses WSS/TLS and binds every offer, answer, ICE candidate, and close event to session ID, actor/peer IDs, monotonic sequence, nonce, and expiry.
- Reject candidate messages for unknown sessions, unexpected peers, stale sequences, or revoked grants.

### ICE
- STUN supplies server-reflexive candidate discovery only.
- TURN relays packets when direct ICE connectivity fails or policy selects relay-only.
- TURN credentials are minted just in time with a short TTL and narrow allocation limits. No static TURN credentials in source, HTML, app bundles, or GitHub Actions logs.
- Test UDP and TCP/TLS relay paths. TURN-over-TLS may improve reachability from restrictive networks; it does not make an insecure broker safe.
- ICE failure is a visible failure state. No plaintext fallback.

### Cryptographic and privacy controls
- DTLS-SRTP protects audio/video; WebRTC data channels use DTLS.
- Bind the authenticated broker session to the intended peer identities before accepting media/data.
- Do not record media by default. If recording is explicitly approved, record the scope, retention period, storage encryption, access log, and deletion policy.
- Monitor TURN allocation count, bandwidth, failed auth, abuse, and cost without inspecting media payloads.

## 7. API surface (logical contract)

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/tasks` | Submit a scoped task |
| GET | `/v1/tasks/{task_id}` | Read task state within actor scope |
| POST | `/v1/sessions` | Request a browser/desktop/RTC session |
| GET | `/v1/sessions/{session_id}` | Read session metadata |
| POST | `/v1/sessions/{session_id}/revoke` | Revoke a session |
| WSS | `/v1/rtc/signaling` | Authenticated signaling channel |
| GET | `/v1/capabilities` | Read capabilities available to the caller |

These paths are contract names, not deployed endpoints. Do not publish them as live until the broker implementation, authentication, authorization, tests, and ingress policy are in place.

## 8. Receipt requirements

Each transition appends a receipt with task/session IDs, actor/worker/device, target, origin, capabilities, approval reference, policy version, input/output digests, timestamps, result, previous receipt hash, event hash, and signer reference. Use deterministic canonical JSON before hashing. Sign the receipt and periodically anchor chain heads outside the writable runtime.

An append-only file alone is not immutable. The broker must detect truncation/forking against independent checkpoints.

## 9. Revocation and failure

Revoke on operator stop, device loss, policy change, worker disconnect, origin change, token expiry, suspected compromise, or audit failure. Revocation closes signaling and TURN allocations where possible, stops desktop input, and prevents new tasks. Unknown state is `NEEDS_REVIEW`, never success.

## 10. Rollout gates

- **G0 Contract:** schema and threat model reviewed.
- **G1 Repository:** read-only → task branch → tests → draft PR; no merge.
- **G2 Browser:** isolated Chrome profile and origin allowlist.
- **G3 Desktop:** visible, read-only screen session and local stop control.
- **G4 Input:** separate approval, constrained event protocol, revocation test.
- **G5 WebRTC:** signaling auth, STUN/TURN connectivity, expiry, rate-limit, ICE restart, relay-only test.
- **G6 Production:** independent review, multi-host tests, key rotation, outage/recovery, cost limits, signed evidence.

Promotion follows `ORCHBENCH → LIVE_EXECUTION → ADAM_PROOF_GATES → PRODUCTION_VERIFIED → ARCHBENCHSHOP`. No gate is inferred from a successful earlier stage.

## Standards references

- [RFC 8445 — ICE](https://www.rfc-editor.org/rfc/rfc8445.html)
- [RFC 8489 — STUN](https://www.rfc-editor.org/rfc/rfc8489.html)
- [RFC 8656 — TURN](https://www.rfc-editor.org/rfc/rfc8656.html)
- [RFC 8835 — WebRTC transports](https://www.rfc-editor.org/rfc/rfc8835.html)
- [MDN — getDisplayMedia()](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia)
