# NEXUS 111K Receipt Sparsebundle — V1

## Purpose

Create a local, native macOS sparsebundle for 111,000 sequential receipt slots. The repository stores the builder and specification; the sparsebundle itself is runtime data and is deliberately excluded from Git.

This is a receipt archive, not a mechanism for creating Bitcoin. Slots `000000` through `110999` are reserved placeholders. A slot becomes accepted only after a real mining event is checked against the active Bitcoin chain and the configured coinbase payout address.

## Allocation

| Component | Calculation | Bytes |
|---|---:|---:|
| Receipt records | 111,000 × 256 | 28,416,000 |
| Merkle nodes | (2 × 111,000 − 1) × 32 | 7,103,968 |
| Recovery journal | 111,000 × 64 | 7,104,000 |
| **Total** | | **42,623,968** |

Six 8 MiB bands are the mathematical minimum. The initializer provisions seven bands (56 MiB) to retain one full band of operational reserve for filesystem metadata and future manifest growth. The image is sparse, so logical capacity does not imply immediate physical allocation.

## Layout

- `receipts.bin`: 111,000 fixed 256-byte slots, initially RESERVED/PENDING.
- `merkle_nodes.blake2b256`: 221,999 BLAKE2b-256 nodes.
- `recovery.journal`: 111,000 fixed 64-byte entries.
- `manifest.json`: seed block, allocation, pending Merkle root, lane assignment, and provenance.

Four lanes are assigned round-robin by slot index; each receives 27,750 slots.

## Seed admission

The initializer requires local Bitcoin Core RPC and checks:

1. The node is not in initial block download and its block/header heights agree.
2. The supplied block header is present in the active chain with at least one confirmation.
3. The block contains a coinbase transaction paying the configured payout address.

This verifies chain inclusion and payout-address correspondence. It does not prove that the connected process was the only miner or that a reward is spendable; coinbase maturity and wallet ownership are separate checks.

## Run

On the designated macOS mining host, with Bitcoin Core RPC available through its normal local cookie authentication:

```bash
python3 tools/receipt_bundle_111k.py plan

python3 tools/receipt_bundle_111k.py init \
  --block-hash <verified-active-chain-block-hash> \
  --payout-address <configured-mining-payout-address> \
  --output-root storage/runtime
```

The initializer refuses to overwrite an existing bundle. It requires macOS `hdiutil`; it does not fabricate an Apple sparsebundle on Linux or Windows.

## Key custody and cryptographic boundaries

- The first verified block hash is an immutable public seed/reference, not a secret.
- FNV-1a / “ISO beat 1a” is diagnostic correlation only. It is not a cryptographic authenticator.
- Merkle nodes use BLAKE2b-256 for integrity structure.
- The `masterkey_ref` field is an opaque OS Keychain/hardware-keystore reference label only. No private key is returned, derived from timing, written to the bundle, or committed to Git.
- HMAC/signature keys must be generated independently using a cryptographically secure random source and kept in the OS key store or hardware-backed keystore.
- An 8-bit diagnostic slice, parity marker, coprime traversal, or timing value cannot authenticate a receipt.

## Runtime update contract

A later receipt writer must accept only an independently verified event, bind it to the exact slot and parent receipt, update that slot, recompute the affected Merkle path, append a durable recovery entry, and fsync before acknowledging success. Duplicate event IDs must be idempotent. Conflicts must freeze the affected slot and preserve the original bytes for investigation.

## Boundary marker

The requested `∂Ω_T1:(24,24)` is recorded as a descriptive boundary coordinate in the manifest. It is not a key, nonce, or authorization token.
