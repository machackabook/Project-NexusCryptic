#!/usr/bin/env python3
"""CRYPTIC Routing Table v5.5: inspect, export, quarantine; never remote-execute."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import time
import uuid

VERSION = "5.5"
HOME = Path.home()
BASE = HOME / "Æ" / "cryptic-routing"
NEXUS = HOME / ".local" / "share" / "nexus-pipe"
ROLES = ("chromebook", "samsung", "home")
KINDS = ("note", "speech", "midi", "artifact", "imaging_manifest", "ota_manifest", "status")
MAX_PACKET = 65536
ROUTE_TABLE = {
    "tailscale_ssh": {"kind": "live", "authority": "SSH host key + peer Ed25519 key over Tailscale", "configured": "manual", "default": "disabled"},
    "drive_offline": {"kind": "store_forward", "authority": "Drive ACL + local quarantine/approval", "configured": "manual", "default": "manual"},
    "quick_share": {"kind": "nearby", "authority": "platform pairing and receiver acceptance", "configured": "manual", "default": "manual"},
    "browser_workspace": {"kind": "local_ui", "authority": "browser origin storage; exported manifests", "configured": "manual", "default": "available_if_browser"},
    "usb_midi_speech": {"kind": "device_assist", "authority": "user permission; no command execution", "configured": "manual", "default": "disabled"},
    "wireless_adb": {"kind": "administrative", "authority": "Android pairing/consent", "configured": "manual", "default": "disabled"},
    "ota_pxe_imaging": {"kind": "administrative", "authority": "backup + explicit device-specific approval", "configured": "manual", "default": "disabled"}
}
ANCHORS = {
    "adam": "ADAM_CORE/README.md",
    "recovery": "ADAM_CORE/RECOVERY_ANCHORS.md",
    "engram": "app/storage/gemini.md",
    "synapse": "synapse_core.js",
    "legacy_launcher": "launch_chimera.sh"
}

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def safe_dir(path):
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.chmod(0o700)

def atomic(path, data):
    safe_dir(path.parent)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    with open(tmp, "xb") as f:
        os.fchmod(f.fileno(), 0o600)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def audit(action, summary):
    safe_dir(BASE / "ledger")
    history = BASE / "ledger" / "events.jsonl"
    prev = "0" * 64
    if history.exists():
        # Fail closed on ledger corruption rather than silently appending.
        prev = verify_ledger(history)[1]
    event = {"at": dt.datetime.now(dt.timezone.utc).isoformat(), "action": action,
             "summary": str(summary)[:350], "prev": prev}
    event["hash"] = sha(canonical(event))
    with history.open("a", encoding="utf-8") as f:
        f.write(canonical(event).decode() + "\n")
        f.flush()
        os.fsync(f.fileno())

def verify_ledger(path):
    prev = "0" * 64
    count = 0
    if not path.exists():
        return (count, prev)
    with path.open(encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            actual = obj.pop("hash")
            if obj.get("prev") != prev or sha(canonical(obj)) != actual:
                raise ValueError("Ledger failed at line " + str(count + 1))
            prev = actual
            count += 1
    return count, prev

def identity():
    p = HOME / ".config" / "nexus" / "pipe-identity.json"
    if not p.exists():
        return "unconfigured"
    x = json.loads(p.read_text())
    return x.get("role") if x.get("role") in ROLES else "invalid"

def doctor(repo_root=None):
    free = shutil.disk_usage(HOME).free
    repo = Path(repo_root).expanduser().resolve() if repo_root else None
    route_data = {name: dict(details, state="NOT_LIVE_VERIFIED") for name, details in ROUTE_TABLE.items()}
    components = {name: {"repository_path": path, "source": "known_reference",
                         "observed": bool(repo and (repo / path).is_file())}
                  for name, path in ANCHORS.items()}
    return {
        "protocol": "CRYPTIC-ROUTING-TABLE", "version": VERSION,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "role": identity(), "home": str(HOME), "bytes_free": free,
        "v5_4_installed": (HOME / ".config/nexus/pipe_v5_4.py").is_file(),
        "v5_4_ledger": (NEXUS / "ledger/events.jsonl").is_file(),
        "tools": {name: bool(shutil.which(name)) for name in ("ssh", "sshd", "git", "python3", "tailscale", "adb")},
        "routes": route_data, "project_anchors": components,
        "cloud_connection": "UNVERIFIED", "peer_connection": "UNVERIFIED",
        "policy": "Data only; no inbound WAN listener, shell execution, PXE flash, or automatic root privilege"
    }

def scan_packet(data):
    if len(data) > MAX_PACKET:
        raise ValueError("Packet exceeds 64 KiB")
    obj = json.loads(data)
    if not isinstance(obj, dict):
        raise ValueError("Expected JSON object")
    fields = {"version", "id", "origin", "target", "kind", "payload", "created", "expires", "hops", "max_hops", "sha256"}
    if set(obj) != fields or obj.get("version") != "5.4":
        raise ValueError("Unsupported packet schema/version")
    hash_value = obj.pop("sha256")
    if not isinstance(hash_value, str) or sha(canonical(obj)) != hash_value:
        raise ValueError("Checksum mismatch")
    obj["sha256"] = hash_value
    try:
        good_uuid = str(uuid.UUID(obj["id"])) == obj["id"]
    except (TypeError, ValueError, KeyError):
        good_uuid = False
    if not (good_uuid and obj["origin"] in ROLES and obj["target"] in ROLES
            and obj["origin"] != obj["target"] and obj["kind"] in KINDS
            and isinstance(obj["payload"], str) and len(obj["payload"].encode()) <= 8192
            and type(obj["created"]) is int and type(obj["expires"]) is int
            and 0 <= obj["expires"] - obj["created"] <= 86400
            and obj["created"] <= int(time.time()) + 300
            and obj["expires"] >= int(time.time())
            and obj["hops"] == 0 and obj["max_hops"] == 2):
        raise ValueError("Packet failed safety gate")
    return obj

def export_outbox(dest):
    dest = Path(dest).expanduser().resolve()
    safe_dir(dest)
    source = NEXUS / "outbox"
    moved = []
    for file in sorted(source.glob("*.json")) if source.exists() else []:
        data = file.read_bytes()
        packet = scan_packet(data)
        target = dest / (packet["id"] + ".json")
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError("Packet UUID collision: " + str(target))
            continue
        atomic(target, data)
        moved.append(packet["id"])
    audit("export", f"{len(moved)} packets to local staging")
    return {"exported": moved, "destination": str(dest), "delivery": "NOT VERIFIED"}

def ingest(path):
    path = Path(path).expanduser()
    if not path.is_file() or path.is_symlink():
        raise ValueError("Expected ordinary input file")
    data = path.read_bytes()
    packet = scan_packet(data)
    if identity() not in ROLES or packet["target"] != identity():
        raise ValueError("Packet not addressed to this configured device")
    safe_dir(BASE / "quarantine")
    target = BASE / "quarantine" / (packet["id"] + ".json")
    if target.exists():
        raise ValueError("Already staged / replayed packet")
    dbpath = BASE / "seen.sqlite3"
    with sqlite3.connect(dbpath) as con:
        con.execute("CREATE TABLE IF NOT EXISTS seen (id TEXT PRIMARY KEY, hash TEXT NOT NULL)")
        con.execute("INSERT INTO seen VALUES (?,?)", (packet["id"], sha(data)))
        atomic(target, data)
    audit("quarantine_untrusted", packet["id"])
    return {"quarantined": packet["id"], "authenticated": False, "executed": False}

def main():
    p = argparse.ArgumentParser(description="CRYPTIC routing table v5.5; data-only project integration")
    sub = p.add_subparsers(dest="action", required=True)
    d = sub.add_parser("doctor"); d.add_argument("--repo-root")
    sub.add_parser("routes")
    sub.add_parser("verify")
    sub.add_parser("status")
    x = sub.add_parser("export"); x.add_argument("directory")
    x = sub.add_parser("ingest"); x.add_argument("file")
    a = p.parse_args()
    safe_dir(BASE)
    if a.action in ("doctor", "status"):
        result = doctor(getattr(a, "repo_root", None))
    elif a.action == "routes":
        result = ROUTE_TABLE
    elif a.action == "export":
        result = export_outbox(a.directory)
    elif a.action == "ingest":
        result = ingest(a.file)
    else:
        r = verify_ledger(BASE / "ledger/events.jsonl")
        result = {"ledger_events": r[0], "ledger_tip": r[1], "status": "CHAIN_VALID"}
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as e:
        print("CRYPTIC ROUTING ERROR:", e, file=sys.stderr)
        sys.exit(1)