#!/usr/bin/env python3
"""Create a local 111,000-slot Bitcoin receipt sparsebundle after chain verification.

The sparsebundle is runtime data and is intentionally not committed to Git.
No private key material is read, derived, printed, or stored by this program.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SLOTS = 111_000
RECORD_BYTES = 256
BAND_BYTES = 8 * 1024 * 1024
DATA_BANDS = 6
RESERVE_BANDS = 1
VOLUME_BYTES = (DATA_BANDS + RESERVE_BANDS) * BAND_BYTES
MERKLE_NODES = 2 * SLOTS - 1
RECEIPT_BYTES = SLOTS * RECORD_BYTES
MERKLE_BYTES = MERKLE_NODES * 32
JOURNAL_BYTES = SLOTS * 64
TOTAL_BYTES = RECEIPT_BYTES + MERKLE_BYTES + JOURNAL_BYTES
MAGIC = b"NXRCPT01"
ZERO32 = bytes(32)


def fnv1a64(data: bytes) -> int:
    value = 0xCBF29CE484222325
    for byte in data:
        value ^= byte
        value = (value * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return value


def run_cli(*args: str) -> dict:
    proc = subprocess.run(
        ["bitcoin-cli", *args], check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return json.loads(proc.stdout)


def verify_connected_mining_block(block_hash: str, payout_address: str) -> dict:
    if len(block_hash) != 64 or any(c not in "0123456789abcdefABCDEF" for c in block_hash):
        raise ValueError("block hash must be exactly 64 hexadecimal characters")
    if not payout_address:
        raise ValueError("a configured mining payout address is required")

    chain = run_cli("getblockchaininfo")
    if chain.get("initialblockdownload") is True:
        raise RuntimeError("Bitcoin Core is still in initial block download")
    if chain.get("blocks") != chain.get("headers"):
        raise RuntimeError("Bitcoin Core is not caught up to its known headers")

    header = run_cli("getblockheader", block_hash.lower(), "true")
    if header.get("hash", "").lower() != block_hash.lower():
        raise RuntimeError("Bitcoin Core returned a different block hash")
    if int(header.get("confirmations", 0)) < 1:
        raise RuntimeError("block is not confirmed in the active chain")

    block = run_cli("getblock", block_hash.lower(), "2")
    txs = block.get("tx") or []
    if not txs or not (txs[0].get("vin") or [{}])[0].get("coinbase"):
        raise RuntimeError("block does not expose a valid coinbase transaction")
    paid_addresses = set()
    for output in txs[0].get("vout", []):
        spk = output.get("scriptPubKey") or {}
        address = spk.get("address")
        if address:
            paid_addresses.add(address)
        paid_addresses.update(spk.get("addresses") or [])
    if payout_address not in paid_addresses:
        raise RuntimeError("coinbase outputs do not include the configured payout address")

    return {
        "block_hash": block_hash.lower(),
        "height": int(header["height"]),
        "confirmations": int(header["confirmations"]),
        "previous_block_hash": header.get("previousblockhash"),
        "chain": chain.get("chain"),
        "chainwork": header.get("chainwork"),
        "payout_address": payout_address,
        "coinbase_txid": txs[0].get("txid"),
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "verification_method": "local Bitcoin Core RPC; active-chain header and coinbase payout checked",
    }


def merkle_postorder(leaves: list[bytes]) -> tuple[list[bytes], bytes]:
    """RFC6962-style unbalanced binary tree; exactly 2*n-1 stored nodes."""
    nodes: list[bytes] = []

    def build(items: list[bytes]) -> bytes:
        if len(items) == 1:
            nodes.append(items[0])
            return items[0]
        split = 1 << ((len(items) - 1).bit_length() - 1)
        left = build(items[:split])
        right = build(items[split:])
        parent = hashlib.blake2b(left + right, digest_size=32).digest()
        nodes.append(parent)
        return parent

    root = build(leaves)
    return nodes, root


def write_all(path: Path, data: bytes) -> None:
    with path.open("wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


def initialize_bundle(root: Path, block: dict) -> Path:
    if sys.platform != "darwin" or shutil.which("hdiutil") is None:
        raise RuntimeError(
            "Native Apple sparsebundle creation requires macOS and hdiutil. "
            "Run this initializer on the designated Mac host; no fake bundle is created."
        )

    root.mkdir(parents=True, exist_ok=True)
    bundle = root / "receipt-111k.sparsebundle"
    if bundle.exists():
        raise FileExistsError(f"refusing to overwrite existing bundle: {bundle}")

    subprocess.run([
        "hdiutil", "create", "-type", "SPARSEBUNDLE",
        "-size", f"{VOLUME_BYTES // (1024 * 1024)}m",
        "-fs", "APFS", "-volname", "NEXUS_RECEIPTS_111K",
        "-imagekey", "sparse-band-size=16384",
        "-o", str(bundle),
    ], check=True)

    mountpoint = Path(tempfile.mkdtemp(prefix="nexus-receipts-mount-"))
    attached = False
    try:
        subprocess.run([
            "hdiutil", "attach", "-nobrowse", "-mountpoint",
            str(mountpoint), str(bundle),
        ], check=True, stdout=subprocess.PIPE, text=True)
        attached = True

        seed = bytes.fromhex(block["block_hash"])
        record_path = mountpoint / "receipts.bin"
        merkle_path = mountpoint / "merkle_nodes.blake2b256"
        journal_path = mountpoint / "recovery.journal"
        leaves: list[bytes] = []

        with record_path.open("wb") as records:
            for index in range(SLOTS):
                lane = index % 4
                leaf = hashlib.blake2b(
                    b"NEXUS-PENDING-V1" + index.to_bytes(8, "big") + seed,
                    digest_size=32,
                ).digest()
                leaves.append(leaf)
                # Fixed 256-byte slot. State 0 means RESERVED/PENDING.
                header = struct.pack(
                    ">8sHBBQ32s32s32s32sQQ",
                    MAGIC, 1, 0, lane, index, seed,
                    ZERO32, ZERO32, leaf, fnv1a64(seed), 0,
                )
                record = header + bytes(RECORD_BYTES - len(header))
                records.write(record)
            records.flush()
            os.fsync(records.fileno())

        nodes, merkle_root = merkle_postorder(leaves)
        with merkle_path.open("wb") as merkle:
            for node in nodes:
                merkle.write(node)
            merkle.flush()
            os.fsync(merkle.fileno())

        with journal_path.open("wb") as journal:
            for index in range(SLOTS):
                # 64-byte fixed entry: slot, state, lane, reserved, seed, padding.
                entry = struct.pack(
                    ">QBB6x32s16s", index, 0, index % 4, seed, bytes(16)
                )
                journal.write(entry)
            journal.flush()
            os.fsync(journal.fileno())

        manifest = {
            "format": "NEXUS_RECEIPT_BUNDLE_V1",
            "slots": SLOTS,
            "slot_range": [0, SLOTS - 1],
            "record_bytes": RECORD_BYTES,
            "receipt_payload_bytes": RECEIPT_BYTES,
            "merkle_algorithm": "BLAKE2b-256; RFC6962-style unbalanced tree",
            "merkle_nodes": MERKLE_NODES,
            "merkle_bytes": MERKLE_BYTES,
            "merkle_root_pending_slots": merkle_root.hex(),
            "recovery_entry_bytes": 64,
            "recovery_journal_bytes": JOURNAL_BYTES,
            "total_planned_bytes": TOTAL_BYTES,
            "band_bytes": BAND_BYTES,
            "data_bands_minimum": DATA_BANDS,
            "operational_reserve_bands": RESERVE_BANDS,
            "volume_bytes": VOLUME_BYTES,
            "lanes": 4,
            "slots_per_lane": SLOTS // 4,
            "boundary_marker": {"name": "partial_omega_T1", "coordinate": [24, 24]},
            "seed": block,
            "fnv_iso_beat_1a": {
                "value": f"{fnv1a64(bytes.fromhex(block['block_hash'])):016x}",
                "purpose": "diagnostic correlation only; not authentication or key material",
            },
            "masterkey_ref": "OS_KEYCHAIN_OR_HARDWARE_KEYSTORE_HANDLE_ONLY",
            "private_key_material_stored": False,
            "slot_state": "RESERVED_PENDING_VERIFIED_RECEIPT",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        manifest_path = mountpoint / "manifest.json"
        write_all(manifest_path, (json.dumps(manifest, indent=2) + "\n").encode())

        for name in ("receipts.bin", "merkle_nodes.blake2b256", "recovery.journal", "manifest.json"):
            fd = os.open(mountpoint / name, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        return bundle
    except Exception:
        if attached:
            subprocess.run(["hdiutil", "detach", str(mountpoint)], check=False)
        shutil.rmtree(bundle, ignore_errors=True)
        raise
    finally:
        if attached:
            subprocess.run(["hdiutil", "detach", str(mountpoint)], check=False)
        shutil.rmtree(mountpoint, ignore_errors=True)


def plan() -> None:
    print(json.dumps({
        "slots": SLOTS,
        "record_bytes_each": RECORD_BYTES,
        "receipt_payload_bytes": RECEIPT_BYTES,
        "merkle_nodes": MERKLE_NODES,
        "merkle_bytes": MERKLE_BYTES,
        "recovery_journal_bytes": JOURNAL_BYTES,
        "total_bytes": TOTAL_BYTES,
        "minimum_8MiB_bands": (TOTAL_BYTES + BAND_BYTES - 1) // BAND_BYTES,
        "recommended_bands_with_one_reserve": DATA_BANDS + RESERVE_BANDS,
        "recommended_volume_bytes": VOLUME_BYTES,
        "note": "111000 reserved receipt slots, not 111000 newly mined BTC",
    }, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("plan", help="print deterministic storage allocation")
    init = sub.add_parser("init", help="verify first block and create local sparsebundle")
    init.add_argument("--block-hash", required=True)
    init.add_argument("--payout-address", required=True)
    init.add_argument("--output-root", default="storage/runtime")
    args = parser.parse_args()

    if args.command == "plan":
        plan()
        return 0

    block = verify_connected_mining_block(args.block_hash, args.payout_address)
    bundle = initialize_bundle(Path(args.output_root), block)
    print(json.dumps({
        "status": "CREATED_AFTER_CONNECTED_BLOCK_VERIFICATION",
        "bundle": str(bundle),
        "seed_block_hash": block["block_hash"],
        "slots": SLOTS,
        "private_key_material_stored": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError, FileExistsError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
