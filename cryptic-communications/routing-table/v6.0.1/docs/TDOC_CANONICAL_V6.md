# Mandatory canonical TDOC linear lineage template — v6.0.1

**Status:** REQUIRED for any new/modified Æ/Orb/Monolith project artifact after this upgrade. The runtime enforces the core fields for new entries; enforcement across all historical repositories requires adopting the check in their CI.

```yaml
tdoc:
  schema: cryptic.tdoc.linear.v1
  id: TDOC-NNNNNNNN
  version: 6.0.1
  project: CRYPTIC/NEXUS/GAIA/ADAM
  generation: previous_generation_plus_one
  parent_hash: <64-char preceding SHA-256 or zeros for genesis>
  artifact_name: <file basename>
  artifact_sha256: <64-char SHA-256>
  source: <repository/file/branch commit ref or local_file>
  created_utc: <ISO-8601>
  device:
    role: chromebook|samsung|macos|windows|home|unknown
    runtime: chromeos_browser|chromeos_android|crostini|android_termux|macos|windows|linux|unknown
    label: <operator editable>
  evidence_gate: declared|blocked|verified
  verification_receipt: <test output hash or real gate proof>
  rollback: preserve previous version and revert branch only after review
  constraints:
    - no stored credentials
    - no arbitrary command execution from Drive/Quick Share
    - never turn a reference into verified runtime status
```

Canonical flow: DISCOVER → OBSERVE → NORMALIZE → CLASSIFY → VERIFY → FINGERPRINT → LOOKUP_REMEDY → APPLY_REMEDY → REVERIFY.

- TDOC records must form a **strict linear chain** of monotonic sequence IDs with previous-record hashes.
- Every change generates a new artifact with a semver suffix rather than rewriting older artifacts.
- Save-as-normal: `$HOME/Æ/autonomous/tdoc-cryptic-universal-v6.0.1.sh`, compatible launcher under `$HOME/Æ/bin/`.
- Protected secrets and enclave volume bytes must not be committed or exported to Drive.
- `verified` means there is an evidence receipt; a human must assess whether that receipt actually proves the operation.
- SQLite hash chaining detects record modification only when the chain or exported checkpoint is compared; it cannot prevent privileged local tampering.
- Native device configuration is editable; no serial, passwords, ports or device-specific IPs are hardcoded.

- **v6.0.1** installer records a `declared` local-source artifact hash after the controller installation; zero prior entries is a valid genesis state. A local source hash proves neither APK compilation nor remote authentication.