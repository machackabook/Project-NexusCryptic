#!/usr/bin/env python3
"""CRYPTIC universal device bridge v6.0.1 — diagnostics and TDOC provenance only.

No privileged actions, shell execution, network listeners, Drive credential handling,
ChromeOS container bypass or automatic APFS mounts.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import sys
import tempfile

VERSION = "6.0.1"
SCHEMA = "cryptic.tdoc.linear.v1"
VALID_ROLES = ("chromebook", "samsung", "macos", "windows", "home", "unknown")
VALID_RUNTIME = ("chromeos_browser", "chromeos_android", "crostini", "android_termux", "macos", "windows", "linux", "unknown")
LEGACY = {
    "synapse": "synapse_core.js",
    "macos_setup": "setup_environment.sh",
    "adam": "ADAM_CORE/README.md",
    "recovery": "ADAM_CORE/RECOVERY_ANCHORS.md",
    "gemini_ledger": "app/storage/gemini.md",
    "routing_v5_5": "cryptic-communications/routing-table/v5.5/src/cryptic_route_v5_5.py",
}
ROUTES = {
    "drive_offline": {"mode": "manual_store_forward", "state": "requires_file_permission"},
    "quick_share": {"mode": "manual_nearby", "state": "requires_platform_permission"},
    "tailscale_ssh": {"mode": "scoped_encrypted_transport", "state": "not_live_verified"},
    "chrome_url_workspace": {"mode": "browser_only", "state": "requires_browser_user_action"},
    "penguin": {"mode": "optional_container", "state": "not_required"},
    "usb_midi_voice": {"mode": "user_mediated", "state": "not_hardware_verified"},
    "wireless_adb": {"mode": "privileged_admin", "state": "disabled"},
    "lan_pxe_imaging": {"mode": "manual_approval", "state": "disabled"},
    "enclave": {"mode": "verified_private_storage", "state": "not_mounted"},
}

def now():
    return datetime.now(timezone.utc).isoformat()

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def digest(data: bytes):
    return hashlib.sha256(data).hexdigest()

def sha_file(path: Path):
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()

def home_root():
    override = os.environ.get("CRYPTIC_HOME", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return Path.home() / "Æ" / "cryptic-universal"

def config_path():
    return home_root() / "config" / "device.json"

def atomic_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(prefix=".cryptic-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True).encode("utf-8") + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def detected_runtime():
    system = platform.system()
    termux_prefix = os.environ.get("PREFIX", "")
    if "com.termux" in termux_prefix or "com.termux" in sys.executable:
        return "android_termux"
    if system == "Darwin":
        return "macos"
    if system == "Windows":
        return "windows"
    if system == "Linux":
        # Crostini and ChromeOS-host clues are advisory only; not authentication.
        if Path("/dev/.cros_milestone").exists() or Path("/opt/google/cros-containers").exists():
            return "crostini"
        return "linux"
    return "unknown"

def profile():
    p = config_path()
    data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    role = data.get("role", "unknown")
    runtime = data.get("runtime", detected_runtime())
    if role not in VALID_ROLES or runtime not in VALID_RUNTIME:
        raise ValueError("Corrupt device profile; inspect local device.json before continuing")
    return {"role": role, "runtime": runtime, "label": data.get("label", "unnamed"),
            "runtime_detected": detected_runtime(), "source": "operator_config" if p.exists() else "local_probe"}

def profile_set(role, runtime, label):
    if role not in VALID_ROLES or runtime not in VALID_RUNTIME:
        raise ValueError("Invalid role/runtime")
    if len(label) > 80 or any(c in label for c in "\n\r\x00"):
        raise ValueError("Invalid label")
    data = {"schema": "cryptic.device.v1", "role": role, "runtime": runtime,
            "label": label, "updated_at": now()}
    atomic_json(config_path(), data)
    return profile()

def doctor(repo_root=None):
    pf = profile()
    refs = {}
    root = Path(repo_root).expanduser().resolve() if repo_root else None
    for name, rel in LEGACY.items():
        path = root / rel if root is not None else None
        refs[name] = {"repository_path": rel, "observed": bool(path and path.is_file()),
                      "status": "observed_file" if path and path.is_file() else "reference_only"}
    usage = shutil.disk_usage(Path.home())
    # An Android Termux probe cannot distinguish Chromebook ARC from Samsung Android.
    # The chosen device role is a claim, not proof of ChromeOS or remote access.
    profile_evidence = "operator_declared_not_hardware_attested" if pf["source"] == "operator_config" else "detected_runtime_only"
    low_disk = usage.free < 1024 * 1024 * 1024
    return {"version": VERSION, "timestamp": now(), "profile": pf,
            "profile_evidence": profile_evidence,
            "storage_warning": "less_than_1_GiB_free_no_on_device_android_sdk_build" if low_disk else "none",
            "free_bytes_home": usage.free,
            "tools": {t: bool(shutil.which(t)) for t in ("python3", "git", "ssh", "sshd", "adb", "tailscale", "node", "gradle")},
            "routes": ROUTES, "legacy_anchors": refs,
            "chromeos_linux": "must_be_explicitly_enabled_by_operator",
            "debug_apk": "not_built_by_this_script",
            "permissions": "no_network_listener_no_adb_no_root_no_apfs_mount"}

def connect():
    dbpath = home_root() / "ledger" / "tdoc.sqlite3"
    dbpath.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    cx = sqlite3.connect(dbpath, timeout=20, isolation_level=None)
    cx.execute("PRAGMA busy_timeout=20000")
    cx.execute("PRAGMA journal_mode=WAL")
    cx.execute("""CREATE TABLE IF NOT EXISTS tdoc (
        seq INTEGER PRIMARY KEY,
        hash TEXT NOT NULL,
        entry TEXT NOT NULL
    )""")
    return cx

def verify(cx):
    previous = "0" * 64
    expected = 1
    for seq, committed_hash, raw in cx.execute("SELECT seq, hash, entry FROM tdoc ORDER BY seq"):
        entry = json.loads(raw)
        if seq != expected or entry.get("seq") != seq or entry.get("prev_hash") != previous:
            raise ValueError(f"TDOC chain sequence/parent mismatch at {seq}")
        if digest(canonical(entry)) != committed_hash:
            raise ValueError(f"TDOC hash mismatch at {seq}")
        previous = committed_hash
        expected += 1
    return {"valid": True, "entries": expected - 1, "head_hash": previous}

def safe_title(text):
    if not 1 <= len(text) <= 160 or any(c in text for c in "\x00\r\n"):
        raise ValueError("Title must be 1-160 characters, single-line")
    return text

def record_tdoc(artifact, version, title, source, gate, notes):
    path = Path(artifact).expanduser().resolve()
    if not path.is_file() or path.is_symlink():
        raise ValueError("Artifact must be a regular local file (not a symlink)")
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("Refusing artifacts larger than 64 MiB; record a digest manifest instead")
    if gate not in ("declared", "verified", "blocked"):
        raise ValueError("Invalid evidence gate")
    if gate == "verified" and not notes:
        raise ValueError("Verified gate requires specific evidence receipt in --notes")
    vparts = version.split(".")
    if len(vparts) != 3 or any(not q.isdigit() for q in vparts):
        raise ValueError("Use semantic X.Y.Z version, such as 6.0.0")
    artifact_digest = sha_file(path)
    prof = profile()
    cx = connect()
    try:
        cx.execute("BEGIN IMMEDIATE")
        previous = verify(cx)
        seq = previous["entries"] + 1
        entry = {"schema": SCHEMA, "seq": seq, "tdoc_id": f"TDOC-{seq:08d}",
                 "version": version, "title": safe_title(title), "captured_utc": now(),
                 "device": {"role": prof["role"], "runtime": prof["runtime"], "label": prof["label"]},
                 "source": source or "local_file", "artifact_name": path.name,
                 "artifact_sha256": artifact_digest,
                 "evidence_gate": gate, "evidence_notes": notes or "not_verified",
                 "prev_hash": previous["head_hash"],
                 "policy": "save_as_normal; append_only; no_secrets; operator_gate"}
        entry_hash = digest(canonical(entry))
        cx.execute("INSERT INTO tdoc(seq, hash, entry) VALUES (?, ?, ?)",
                   (seq, entry_hash, canonical(entry).decode("utf-8")))
        cx.execute("COMMIT")
    except Exception:
        cx.execute("ROLLBACK")
        raise
    finally:
        cx.close()
    # A separately exportable, operator-reviewable TDOC. SQLite remains authoritative.
    result = {"entry": entry, "entry_hash": entry_hash}
    p = home_root() / "tdoc" / f"TDOC-{seq:08d}-v{version}.json"
    atomic_json(p, result)
    return {"id": entry["tdoc_id"], "record": str(p), "entry_hash": entry_hash,
            "note": "Hash chain is tamper-evident, not externally notarized or immutable"}

def main():
    parser = argparse.ArgumentParser(description="CRYPTIC universal device-awareness and TDOC v6.0.1")
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("doctor")
    a.add_argument("--repo-root", default=None)
    sub.add_parser("routes")
    prof = sub.add_parser("profile")
    profsub = prof.add_subparsers(dest="operation", required=True)
    profsub.add_parser("show")
    setting = profsub.add_parser("set")
    setting.add_argument("--role", required=True, choices=VALID_ROLES)
    setting.add_argument("--runtime", required=True, choices=VALID_RUNTIME)
    setting.add_argument("--label", default="unnamed")
    td = sub.add_parser("tdoc")
    tds = td.add_subparsers(dest="operation", required=True)
    tds.add_parser("verify")
    t = tds.add_parser("record")
    t.add_argument("--artifact", required=True)
    t.add_argument("--version", default=VERSION)
    t.add_argument("--title", required=True)
    t.add_argument("--source", default="local_file")
    t.add_argument("--gate", choices=("declared", "verified", "blocked"), default="declared")
    t.add_argument("--notes", default="")
    args = parser.parse_args()
    try:
        if args.command == "doctor": out = doctor(args.repo_root)
        elif args.command == "routes": out = ROUTES
        elif args.command == "profile":
            out = profile_set(args.role, args.runtime, args.label) if args.operation == "set" else profile()
        elif args.command == "tdoc" and args.operation == "verify":
            with connect() as cx: out = verify(cx)
        elif args.command == "tdoc" and args.operation == "record":
            out = record_tdoc(args.artifact, args.version, args.title, args.source, args.gate, args.notes)
        print(json.dumps(out, indent=2, ensure_ascii=False))
    except (OSError, ValueError, sqlite3.Error, json.JSONDecodeError) as error:
        print(f"CRYPTIC ERROR: {error}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()