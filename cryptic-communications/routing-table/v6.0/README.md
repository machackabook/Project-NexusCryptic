# CRYPTIC Universal Bridge v6.0.0 — TDOC linear successor

Repo: `machackabook/Project-NexusCryptic` (private) → `cryptic-communications/routing-table/v6.0/`.

This is the device-aware *successor* of the v5.5 routing table, preserving the v5.4 legacy mesh and the macOS Synapse/Chimera anchor source. Legacy original paths are not overwritten.

## Architecture

`ChromeOS Files / Drive / Quick Share ⇄ Android ARC DEV APK ⇄ operator-reviewed manifest`  
`Samsung Termux / ChromeOS Termux / optional Crostini ⇄ cryptic-universal CLI ⇄ linear TDOC hash-chain`  
`Tailscale + SSH = separately authenticated route; disabled until paired and verified`  
`ADAM / Gemini ledger = external provenance anchors, not automatically mutated`.

The APK is an Android Storage Access Framework **file staging client**, not a Linux shell/ChromeOS administrator. Google Drive offline and Quick Share are OS-provided transports; source data is untrusted until reviewed. The APK can produce and review JSON manifests and check `.mid` headers, and can speak a local status with Android TTS.

## Editable device profile (not hardcoded)

Install with `bash install_v6_0.sh`, and use the executable at `$HOME/Æ/bin/cryptic-universal`. Pick only the role and actual runtime of the device on which the command executes:

```bash
"$HOME/Æ/bin/cryptic-universal" profile set --role chromebook --runtime chromeos_android --label Chromebook-ARC
"$HOME/Æ/bin/cryptic-universal" doctor --repo-root "$PWD"
"$HOME/Æ/bin/cryptic-universal" tdoc record --artifact README.md --version 6.0.0 --title 'Universal Cryptic access point' --source 'Project-NexusCryptic:feature/cryptic-routing-table-v5-5' --gate declared
"$HOME/Æ/bin/cryptic-universal" tdoc verify
```

On Samsung use `--role samsung --runtime android_termux`. On legacy macOS use `--role macos --runtime macos`; on Crostini use `--role chromebook --runtime crostini`. Probing alone never authenticates the device identity.

## APK

- Android project: `android/` (Java, AGP 8.7.3 / Gradle 8.9 / JDK 17).
- Workflow: root repo `.github/workflows/cryptic-dev-apk.yml` builds a debug APK on an eligible GitHub Actions runner.
- After a *successful* Actions run: open **Actions → CRYPTIC v6.0 DEV APK → selected run → Artifacts**. Download `cryptic-bridge-v6.0-debug-apk` and extract the APK. The APK is **not included in the source ZIP**.
- No Android privileged permissions, no Internet permission in the app, no implicit Linux-container mount, no wireless ADB, and no PXE flash.

## Quality gate

`python3 -m unittest discover -s tests -v`

Runtime detection and TDOC chain checks are tested locally. Android hardware installation, speech synthesis availability, SAF-to-Drive access, ChromeOS ARC availability, encrypted peer transport and actual CI APK build need their own receipts.

See `docs/TDOC_CANONICAL_V6.md` (mandatory for new project artifacts), `docs/MACOS_MIGRATION.md` (specific previous macOS defects and remedies). No action in the package can bypass ChromeOS's disabled Penguin VM.