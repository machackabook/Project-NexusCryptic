# Security and release gates — v5.5

## Trust boundaries

1. **ChromeOS ↔ Samsung** — Android Termux (including Chromebook Play Store Termux) remains application-sandboxed. Neither `chrome://` URLs nor Drive grants root execution.
2. **Tailscale** — VPN reachability is not identity authorization by itself. Use scoped Ed25519 keys, pinned SSH host keys, no public port forwards, and no unrestricted root/PTY access.
3. **Drive offline / Shared with me** — sync is eventually consistent and access depends on file ACLs; folders are not queues with atomic processing guarantees. Export only non-secret files.
4. **Quick Share** — proximity/acceptance based; not a persistent command channel.
5. **USB MIDI** — spoken prompts are advisory; MIDI `.mid` notes aren't voice recordings or permission grants.
6. **OTA/PXE** — LAN-only isolated imaging service, device-inventory allowlist, signed immutable image hash, confirmed verified backup, separate manual approval. No uncontrolled remote disk writing.
7. **ADAM** — discovered references aren't proof that the component is running. Canonical data only advances with evidence.

## Promotion checklist

DISCOVER → OBSERVE → NORMALIZE → CLASSIFY → VERIFY → FINGERPRINT → LOOKUP_REMEDY → APPLY_REMEDY → REVERIFY.

Required receipts: device identity, role, tailnet membership, SSH host-key fingerprint, peer public-key fingerprint, successful restricted SSH delivery, no replay acceptance, local ledger verified, source artifact checksum, proof target storage is non-public, imaging backup verified before any changes.

## Historical risk

The legacy `v5.4` transport uses a SHA-256 checksum for *data integrity*, not sender authentication in offline Drive imports. The v5.5 importer only accepts data to quarantine; it never dispatches a command. Existing GitHub repos may hold large historical data and platform-specific launchers; do not recursively execute files from their root.