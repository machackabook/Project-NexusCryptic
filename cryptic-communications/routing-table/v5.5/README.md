# CRYPTIC Routing Table — NEXUS Singularity Integration v5.5

**Status:** Versioned integration branch; runtime links NOT live-verified. **Target repository:** `machackabook/Project-NexusCryptic` (private).

## Goals

Preserve the previous NEXUS/GAIA/ADAM projects while aggregating their communications into a single **policy-controlled, auditable directory**. Chromebook (ChromeOS Files/Drive/browser) and Samsung (Termux) are independent execution nodes. A shared Google account does *not* provide direct terminal access. Chromebook Linux/Penguin is optional.

| Route | Transport | Gate | Current status |
|---|---|---|---|
| Chromebook ↔ Samsung live | Tailscale underlay + pinned SSH host key and scoped Ed25519 client key | peer pairing, SSH-only restricted receive | configuration needed |
| Drive My Drive / Shared with me | offline file handoff + user ACL | verify producer, quarantine, manual approve | manual delivery |
| Quick Share | nearby OS transfer | nearby consent | manual delivery |
| ChromeOS browser | local file/HTML UI | browser permissions, manifest import/export | available if browser supports |
| USB-MIDI speech | Web MIDI + speechSynthesis | hardware/browser permission | device verification needed |
| Wireless ADB | platform wireless-debugging session | time-scoped pairing | disabled |
| OTA/PXE imaging | home/LAN imaging service | verified backup + explicit device approval | disabled |
| ChatGPT Work / Codex | supported cloud connectors | user-mediated account authorization | not local terminal bridge |

## Bootstrapping (both devices)

This repo section is additive: existing ADAM ledger and historical scripts remain intact. Download the directory contents (or checkout the feature branch) and run:

```bash
bash cryptic-communications/routing-table/v5.5/install_v5_5.sh
"$HOME/Æ/bin/cryptic-route" doctor --repo-root "$PWD"
"$HOME/Æ/bin/cryptic-route" routes
"$HOME/Æ/bin/cryptic-route" verify
```

If the legacy v5.4 mesh is absent, review and install `legacy/tdoc_nexus_mesh_pipe_v5_4.sh` separately; then set the **actual** device identity with `nexuspipe identity samsung` or `nexuspipe identity chromebook`. See its keypair and restricted SSH receiver commands.

### Manual Drive/Quick Share handoff

```bash
"$HOME/Æ/bin/cryptic-route" export "$HOME/Downloads/nexus-outbound"
"$HOME/Æ/bin/cryptic-route" ingest /path/to/received/packet.json
```

An imported Drive packet is **untrusted quarantine**, even with a correct SHA-256. Never auto-execute payloads or use shared folders to distribute credentials. `ingest` prevents duplicate UUIDs but does not cryptographically authenticate the original sender. SSH route uses transport-level identity when separately configured.

## Repair/migration principle

- Preserve `ADAM_CORE/README.md`, `ADAM_CORE/RECOVERY_ANCHORS.md`, and `app/storage/gemini.md` in place; the router inventories those paths as **anchors**.
- Do not rewrite Synapse/Chimera macOS launchers on Android or claim APFS mounting works on ChromeOS.
- Continue the existing `$HOME/Æ` artifact convention and use save-as-normal, backups, TDOC hashes.
- Never assume a connected Drive file or GitHub repository is an actual mounted SecureFS filesystem.
- Promote a capability only after the relevant device reports real evidence: config, authentication, transport success, protected storage, replay rejection.

## Safety

No WAN-listening service, root/sudo privilege escalation, PXE flashing, wireless-ADB automation, or unattended shell execution is performed by this package. Refer to `docs/SECURITY_AND_GATES.md`.