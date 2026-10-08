#!/usr/bin/env bash
# [SS][TDOC-NEXUS-MESH-PIPE-V5.4] Chromebook Android Termux + Samsung Termux
# Local-first, data-only mesh. No root, no WAN ports, no forced apt upgrades.
set -Eeuo pipefail
umask 077
BASE="$HOME/.config/nexus"
AUTON="$HOME/Æ/autonomous"
BIN="$HOME/Æ/bin"
WEB="$HOME/Æ/nexus-pipe/ui"
mkdir -p "$BASE" "$AUTON" "$BIN" "$WEB"
chmod 700 "$BASE" "$AUTON" "$BIN" "$WEB"
SCRIPT="$BASE/pipe_v5_4.py"
if [[ -f "$SCRIPT" ]]; then
  cp -p "$SCRIPT" "$SCRIPT.backup.$(date -u +%Y%m%dT%H%M%SZ)"
fi
cat > "$SCRIPT" <<'NEXUS_PYTHON_PAYLOAD'
#!/usr/bin/env python3
"""NEXUS v5.4: data-only, authenticated-SSH transport with local approval."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import uuid

VERSION = "5.4"
HOME = Path.home()
ROOT = HOME / ".local" / "share" / "nexus-pipe"
CONF = HOME / ".config" / "nexus" / "pipe-identity.json"
SELF = Path(__file__).resolve()
KINDS = {"note", "speech", "midi", "artifact", "imaging_manifest", "ota_manifest", "status"}
ROLES = {"chromebook", "samsung", "home"}
MAX_SIZE = 65536


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def dirs():
    for p in (ROOT, ROOT / "outbox", ROOT / "quarantine", ROOT / "inbox", ROOT / "rejected", ROOT / "ledger"):
        p.mkdir(parents=True, exist_ok=True, mode=0o700)
        p.chmod(0o700)


def atomic(path, data):
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    with open(temp, "xb") as f:
        os.chmod(temp, 0o600)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def db():
    con = sqlite3.connect(ROOT / "state.sqlite3", timeout=10)
    con.execute("CREATE TABLE IF NOT EXISTS seen (id TEXT PRIMARY KEY, hash TEXT NOT NULL, seen_at INTEGER NOT NULL)")
    con.commit()
    return con


def audit(action, ident="", detail=""):
    path = ROOT / "ledger" / "events.jsonl"
    with open(ROOT / "ledger" / ".lock", "a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        prev = "0" * 64
        if path.exists():
            with open(path, encoding="utf-8") as f:
                for line in f:
                    prev = json.loads(line)["hash"]
        event = {"ts": dt.datetime.now(dt.timezone.utc).isoformat(), "action": action,
                 "id": ident, "detail": str(detail)[:500], "prev": prev}
        event["hash"] = digest(canonical(event))
        with open(path, "a", encoding="utf-8") as f:
            f.write(canonical(event).decode("utf-8") + "\n")
            f.flush()
            os.fsync(f.fileno())


def role():
    if not CONF.exists():
        raise ValueError("Set identity first: nexuspipe identity chromebook|samsung|home")
    value = json.loads(CONF.read_text())["role"]
    if value not in ROLES:
        raise ValueError("Invalid identity")
    return value


def identity(value):
    if value not in ROLES:
        raise ValueError("Invalid identity")
    CONF.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    CONF.parent.chmod(0o700)
    if CONF.exists() and role() != value:
        raise ValueError("Identity already established; don't silently change a device's role")
    atomic(CONF, canonical({"role": value, "version": VERSION}))
    audit("identity", detail=value)
    print("Identity:", value)


def queue(target, kind, text):
    origin = role()
    if target not in ROLES or target == origin or kind not in KINDS:
        raise ValueError("Invalid target or message type")
    if len(text.encode()) > 8192:
        raise ValueError("Message too large")
    now = int(time.time())
    packet = {"version": VERSION, "id": str(uuid.uuid4()), "origin": origin,
              "target": target, "kind": kind, "payload": text, "created": now,
              "expires": now + 86400, "hops": 0, "max_hops": 2}
    packet["sha256"] = digest(canonical(packet))
    path = ROOT / "outbox" / (packet["id"] + ".json")
    atomic(path, canonical(packet))
    audit("queued", packet["id"], kind)
    print(path)


def receive(data):
    if len(data) > MAX_SIZE:
        raise ValueError("Message exceeds 64 KiB")
    p = json.loads(data)
    h = p.pop("sha256", None)
    if not isinstance(h, str) or len(h) != 64 or digest(canonical(p)) != h:
        raise ValueError("Payload integrity failure")
    p["sha256"] = h
    if (p.get("version") != VERSION or p.get("origin") not in ROLES or
        p.get("target") != role() or p.get("origin") == role() or
        p.get("kind") not in KINDS or not isinstance(p.get("payload"), str) or
        len(p["payload"].encode()) > 8192 or
        not isinstance(p.get("created"), int) or
        not isinstance(p.get("expires"), int) or
        p["expires"] < int(time.time()) or p["expires"] > p["created"] + 86400 or
        p.get("hops") != 0 or p.get("max_hops") != 2 or
        not isinstance(p.get("id"), str) or
        not re.fullmatch(r"[0-9a-f-]{36}", p["id"])):
        raise ValueError("Packet failed route, expiry, or schema gate")
    path = ROOT / "quarantine" / (p["id"] + ".json")
    with db() as con:
        con.execute("BEGIN IMMEDIATE")
        try:
            con.execute("INSERT INTO seen VALUES (?,?,?)", (p["id"], h, int(time.time())))
        except sqlite3.IntegrityError:
            raise ValueError("Duplicate/replayed packet")
        atomic(path, canonical(p))
    audit("quarantined", p["id"], p["origin"] + ":" + p["kind"])
    print("QUARANTINED", p["id"])


def decide(ident, approved):
    ident = str(uuid.UUID(ident))
    origin = ROOT / "quarantine" / (ident + ".json")
    packet = json.loads(origin.read_text())
    target = ROOT / ("inbox" if approved else "rejected") / origin.name
    os.replace(origin, target)
    audit("approved" if approved else "rejected", ident, packet["kind"])
    print(target)


def send(ident, peer, port):
    ident = str(uuid.UUID(ident))
    if not re.fullmatch(r"[A-Za-z0-9._-]+@[A-Za-z0-9.:-]+", peer):
        raise ValueError("Use user@host with a known Tailscale IP or DNS name")
    if not 1 <= port <= 65535:
        raise ValueError("Invalid SSH port")
    key = HOME / ".ssh" / "nexus_pipe_ed25519"
    if not key.is_file():
        raise ValueError("Run nexuspipe keygen first")
    data = (ROOT / "outbox" / (ident + ".json")).read_bytes()
    cmd = ["ssh", "-T", "-p", str(port), "-i", str(key),
           "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
           "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10", peer]
    result = subprocess.run(cmd, input=data, capture_output=True, timeout=35)
    print(result.stdout.decode(errors="replace")[:1000])
    if result.returncode:
        raise RuntimeError("SSH delivery failed: " + result.stderr.decode(errors="replace")[-500:])
    if "QUARANTINED " not in result.stdout.decode(errors="replace"):
        raise RuntimeError("No valid remote receipt received")
    audit("delivered", ident, peer)


def keygen():
    if not shutil.which("ssh-keygen"):
        raise ValueError("OpenSSH is not installed; in Termux run: pkg install openssh")
    ssh = HOME / ".ssh"
    ssh.mkdir(mode=0o700, exist_ok=True)
    ssh.chmod(0o700)
    key = ssh / "nexus_pipe_ed25519"
    if not key.exists():
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key), "-C", "nexus-pipe-v5.4"], check=True)
    print("Share ONLY this public key:", key.with_suffix(".pub"))
    print(key.with_suffix(".pub").read_text().strip())


def authorize(public_path):
    value = Path(public_path).expanduser().read_text().strip()
    if not re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/=]+(?: [^\n]*)?", value):
        raise ValueError("Expected an Ed25519 public key file")
    ssh = HOME / ".ssh"
    ssh.mkdir(mode=0o700, exist_ok=True)
    ssh.chmod(0o700)
    path = ssh / "authorized_keys"
    script = str(SELF)
    if any(ch in script for ch in ('"', "\n", "\\")):
        raise ValueError("Unsafe local script path")
    restriction = f'restrict,command="python3 {script} receive" {value}\n'
    existing = path.read_text() if path.exists() else ""
    if value.split()[1] in existing:
        print("Key already present; inspect authorized_keys manually")
        return
    with open(path, "a") as f:
        f.write(restriction)
    path.chmod(0o600)
    audit("authorized_key_added", detail=digest(value.encode())[:16])
    print("Added restricted receive-only key to", path)


def verify():
    path = ROOT / "ledger" / "events.jsonl"
    prev = "0" * 64
    count = 0
    if path.exists():
        for line in path.read_text().splitlines():
            obj = json.loads(line)
            h = obj.pop("hash")
            if obj["prev"] != prev or digest(canonical(obj)) != h:
                raise ValueError("Ledger chain verification FAILED at " + str(count + 1))
            prev = h
            count += 1
    print("Ledger entries verified:", count, "Tip:", prev)


def report():
    print("NEXUS PIPE", VERSION)
    try:
        print("Role:", role())
    except ValueError:
        print("Role: UNSET")
    print("Platform:", sys.platform)
    print("Private storage:", ROOT)
    print("Available storage (bytes):", shutil.disk_usage(HOME).free)
    print("SSH:", shutil.which("ssh") or "MISSING", "SSHD:", shutil.which("sshd") or "MISSING")
    print("Tailscale CLI:", shutil.which("tailscale") or "not available (Android app may be connected separately)")
    for name in ("outbox", "quarantine", "inbox", "rejected"):
        print(name + ":", len(list((ROOT / name).glob("*.json"))))
    print("No elevated permissions, ADB service, OTA imaging server, or remote listener started")


def main():
    dirs()
    p = argparse.ArgumentParser(prog="nexuspipe", description="Data-only NEXUS bridge")
    sub = p.add_subparsers(dest="action", required=True)
    ident = sub.add_parser("identity"); ident.add_argument("role", choices=sorted(ROLES))
    q = sub.add_parser("queue"); q.add_argument("target", choices=sorted(ROLES)); q.add_argument("kind", choices=sorted(KINDS)); q.add_argument("text")
    sub.add_parser("receive")
    for verb in ("approve", "reject"):
        x = sub.add_parser(verb); x.add_argument("id")
    s = sub.add_parser("send"); s.add_argument("id"); s.add_argument("peer"); s.add_argument("--port", type=int, default=8022)
    a = sub.add_parser("authorize"); a.add_argument("public_key_file")
    for v in ("status", "keygen", "verify"):
        sub.add_parser(v)
    opts = p.parse_args()
    if opts.action == "identity": identity(opts.role)
    elif opts.action == "queue": queue(opts.target, opts.kind, opts.text)
    elif opts.action == "receive":
        data = sys.stdin.buffer.read(MAX_SIZE + 1)
        receive(data)
    elif opts.action in ("approve", "reject"): decide(opts.id, opts.action == "approve")
    elif opts.action == "send": send(opts.id, opts.peer, opts.port)
    elif opts.action == "authorize": authorize(opts.public_key_file)
    elif opts.action == "keygen": keygen()
    elif opts.action == "verify": verify()
    elif opts.action == "status": report()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("NEXUS ERROR:", str(e), file=sys.stderr)
        sys.exit(1)
NEXUS_PYTHON_PAYLOAD
chmod 700 "$SCRIPT"
cat > "$WEB/midi_voice_v5_4.html" <<'NEXUS_MIDI_HTML_PAYLOAD'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXUS MIDI / Voice Assistance v5.4</title>
<style>
:root{color-scheme:dark;font:16px system-ui;background:#05080c;color:#e7f8fd}body{max-width:780px;margin:0 auto;padding:22px;line-height:1.55}
main{padding:18px;border:1px solid #1c5565;border-radius:14px;background:#0c161e}h1{color:#50ddee;font-size:1.5rem}
button,input,textarea{font:inherit}button{background:#103b49;color:#eaffff;border:1px solid #44a9ba;border-radius:9px;padding:10px;margin:4px;cursor:pointer}
button:hover{background:#186073}input,textarea{background:#111c28;color:#fff;border:1px solid #517281;padding:9px;border-radius:8px;max-width:95%}
textarea{display:block;width:94%;height:70px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#070d12;padding:12px;border-radius:8px}
small{color:#b7c7d3}a{color:#74e1ed}
</style></head><body><main>
<h1>◈ NEXUS MIDI • Speech • Ledger</h1>
<p>USB MIDI input is optional. This page does not open sockets, execute commands, or enable USB debugging. MIDI events only trigger spoken assistance and local audit records.</p>
<p><button id="midi">Connect USB MIDI</button><button id="demo">Speak Assistance</button><button id="halt">Silence</button></p>
<p><label>Speak your text:</label><textarea id="utterance">NEXUS assistance is ready. No remote action was taken.</textarea><button id="speak">Speak Text</button></p>
<p><button id="exportMidi">Export recorded .mid</button><button id="exportJson">Export ledger .json</button></p>
<small>USB keyboard mapping: note 60=status request, 62=route diagnostics request, 64=workspaces request, 65=imaging approval reminder, 67=network safety reminder. Speech is device-side; .mid records note events, not a voice recording.</small>
<h2>Actual session state</h2><pre id="state">Waiting for user input.</pre>
<h2>Event ledger</h2><pre id="log">No events.</pre>
</main><script>
'use strict';
const by=id=>document.getElementById(id);
const mapping={60:'Status check requested; consult NEXUS diagnostic report.',62:'Route diagnostics requested; verify both Tailscale nodes.',64:'Workspace report requested; inspect Google Drive permissions.',65:'Imaging requires a verified backup and physical approval.',67:'Do not expose debugging or PXE services to the public internet.'};
const entries=[],notes=[];
function add(type,detail){entries.push({at:new Date().toISOString(),type,detail:String(detail).slice(0,400)});by('log').textContent=entries.slice(-16).map(x=>`${x.at} ${x.type}: ${x.detail}`).join('\n')||'No events.';}
function status(s){by('state').textContent=s;}
function speak(text){if(!('speechSynthesis' in window)){status('Speech synthesis not supported by this browser.');return;}speechSynthesis.cancel();const v=new SpeechSynthesisUtterance(String(text).slice(0,800));v.lang='en-US';v.rate=1;v.pitch=1;v.onerror=e=>status('Speech error: '+e.error);speechSynthesis.speak(v);add('speech',text);}
function onMidi(ev){const bytes=Array.from(ev.data||[]);if(bytes.length<3||((bytes[0]&0xf0)!==0x90)||bytes[2]===0)return;const note=bytes[1];notes.push(note);add('midi-note',note);if(mapping[note])speak(mapping[note]);else status('Received note '+note+' (unmapped).');}
by('midi').onclick=async()=>{if(!window.isSecureContext){status('Web MIDI requires a secure browser context (HTTPS or localhost).');return;}if(!navigator.requestMIDIAccess){status('Web MIDI unavailable on this OS/browser.');return;}try{const m=await navigator.requestMIDIAccess({sysex:false});const hook=()=>{const ports=[...m.inputs.values()];ports.forEach(i=>i.onmidimessage=onMidi);status('Connected MIDI inputs: '+(ports.map(i=>i.name).join(', ')||'none exposed to ChromeOS'));};m.onstatechange=hook;hook();add('device','Permission granted; standard MIDI only, no SysEx');}catch(e){status('MIDI not connected: '+e.message);}};
by('demo').onclick=()=>speak('NEXUS voice interface responding locally.');
by('speak').onclick=()=>speak(by('utterance').value);
by('halt').onclick=()=>{if('speechSynthesis' in window)speechSynthesis.cancel();add('operator','Speech stopped');};
function download(bytes,name,type){const u=URL.createObjectURL(new Blob([bytes],{type}));const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
const be=(n,len)=>Array.from({length:len},(_,i)=>(n>>((len-i-1)*8))&255);
function varlen(value){let a=[value&127];while(value>>=7)a.unshift((value&127)|128);return a;}
by('exportMidi').onclick=()=>{const track=[0,255,81,3,7,161,32];for(const n of notes){track.push(...varlen(0),0x90,n,96,...varlen(240),0x80,n,0);}track.push(0,255,47,0);const bytes=new Uint8Array([...new TextEncoder().encode('MThd'),0,0,0,6,0,0,0,1,1,224,...new TextEncoder().encode('MTrk'),...be(track.length,4),...track]);download(bytes,'nexus_midi_'+Date.now()+'.mid','audio/midi');add('export','.mid notes='+notes.length);};
by('exportJson').onclick=()=>{download(JSON.stringify({protocol:'NEXUS-V5.4',created:new Date().toISOString(),events:entries},null,2),'nexus_voice_ledger_'+Date.now()+'.json','application/json');};
status('Secure context: '+window.isSecureContext+'; MIDI supported: '+Boolean(navigator.requestMIDIAccess)+'; speech supported: '+Boolean(window.speechSynthesis));
</script></body></html>

NEXUS_MIDI_HTML_PAYLOAD
chmod 600 "$WEB/midi_voice_v5_4.html"
cat > "$BIN/nexuspipe" <<'NEXUS_LAUNCHER_PAYLOAD'
#!/usr/bin/env bash
exec python3 "$HOME/.config/nexus/pipe_v5_4.py" "$@"
NEXUS_LAUNCHER_PAYLOAD
chmod 700 "$BIN/nexuspipe"
if ! command -v python3 >/dev/null 2>&1; then
  printf '\nPython missing. Termux: pkg install python openssh\n' >&2
  exit 1
fi
python3 -m py_compile "$SCRIPT"
"$BIN/nexuspipe" status
printf '\nNEXUS v5.4 installed.\nCLI: %s\nWeb MIDI: %s\n' "$BIN/nexuspipe" "$WEB/midi_voice_v5_4.html"
printf 'Run on BOTH devices, then set: nexuspipe identity chromebook|samsung\n'
printf 'Optional: add %s to PATH. SSH and remote access remain OFF.\n' "$BIN"