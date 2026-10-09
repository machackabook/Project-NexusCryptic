# macOS → Universal Bridge — inspected legacy implementation

Repository legacy anchors (preserve original commit and filenames):

| Legacy component | Verified source finding | v6.0 corrective routing |
|---|---|---|
| `synapse_core.js` | hardcodes `/Users/nexus/nexus-bridge/Nexus_Core/ChimeraSystem.sparsebundle`; treats bundle path as a directory (`LLMLayers`) | use data-only `src/synapse_compat.mjs` to inventory paths, never auto-mount; migrate I/O to operator-approved normal directories |
| `synapse_core.js` | `if (import.meta.url === new URL(import.meta.url).href)` always true; automatic initialize starts monitoring/config writes | do not import/execute legacy module for diagnostics; use guarded facade |
| `synapse_core.js` | sparsebundle capacity-resize method references `exec` without a declaration, and size heuristic does not reliably indicate logical free space | disk resizing not supported by universal facade; gate original macOS utility behind backup, manual review and OS-native tools |
| `setup_environment.sh` | auto installs Homebrew and Node, appends paths and sources zsh, hardcodes legacy macOS directory | replace with non-invasive `install_v6_0.sh` for universal Python diagnostics (no brew, sudo, container launch) |
| historical Chimera files | ADAM recovery anchors reference filenames, some not available at repo root | record `reference_only`, never claim missing artifacts are restored |
| APFS sparsebundle | may be mounted on supported macOS system after independent access control | a path to bundle is not proof of mounted filesystem; Linux/Android never auto-open APFS |

**No legacy source is overwritten by this patch.** Source branches and ADAM provenance remain stable; compatibility is additive.

## ChromeOS access point

If Penguin cannot start, the Chromebook Android (ARC) APK can open/save selected files via Android Storage Access Framework in My Files/Drive when the provider exposes them. It **cannot** start Crostini, allocate the sandbox's disk, obtain root, or read private Linux files without supported mediation.

The operator selects Chromebook or Samsung in the APK. For Termux CLI, set device identity once with `cryptic-universal profile set ...`. Same-account Drive *Shared with me* availability depends on actual sharing; same account items appear in My Drive instead.

The GitHub debug APK is a build artifact, not an OTA installer or root-management application. Install only on owned, supported Android/ChromeOS ARC devices after checking the artifact origin.