#!/usr/bin/env python3
"""Verify GEMINI_NEXUS_ENGRAM_MESH append-only SHA-256 ledger integrity."""
from __future__ import annotations
import hashlib
import json
import re
import sys
from pathlib import Path

LEDGER = Path("app/storage/gemini.md")
ZERO = "0" * 64
REQUIRED = {"sequence", "prev_hash", "payload_sha256", "entry_hash", "payload"}

def canonical(payload: object) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def fail(message: str) -> None:
    print(f"[FAIL] {message}", file=sys.stderr)
    raise SystemExit(1)

def main() -> None:
    if not LEDGER.is_file():
        fail(f"missing ledger: {LEDGER}")

    text = LEDGER.read_text(encoding="utf-8")
    blocks = re.findall(r"```json\s*(.*?)\s*```", text, flags=re.S)
    entries = []
    for raw in blocks:
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and REQUIRED.issubset(obj):
            entries.append(obj)

    if not entries:
        fail("no ledger entries found")

    entries.sort(key=lambda e: e["sequence"])
    expected_prev = ZERO

    for idx, entry in enumerate(entries):
        if entry["sequence"] != idx:
            fail(f"non-contiguous sequence: expected {idx}, got {entry['sequence']}")
        if entry["prev_hash"] != expected_prev:
            fail(f"sequence {idx}: prev_hash mismatch")

        payload_json = canonical(entry["payload"])
        payload_hash = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
        if payload_hash != entry["payload_sha256"]:
            fail(f"sequence {idx}: payload_sha256 mismatch")

        entry_hash = hashlib.sha256((entry["prev_hash"] + "\n" + payload_json).encode("utf-8")).hexdigest()
        if entry_hash != entry["entry_hash"]:
            fail(f"sequence {idx}: entry_hash mismatch")

        expected_prev = entry_hash

    print(f"[PASS] {len(entries)} ledger entr{'y' if len(entries) == 1 else 'ies'} verified")
    print(f"[HEAD] sequence={entries[-1]['sequence']} hash={entries[-1]['entry_hash']}")

if __name__ == "__main__":
    main()
