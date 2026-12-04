#!/usr/bin/env bash
# [SS] Self-saving NEXUS / ChatGPT Cloud preflight v5.1
set -Eeuo pipefail
umask 077
AE="${AE:-$HOME/Æ}"
DEST="$AE/autonomous/tdoc-nexus-cloud-preflight-v5.1.sh"
mkdir -p "$AE/autonomous" "$AE/bin"
chmod 700 "$AE" "$AE/autonomous" "$AE/bin"
if [[ -f "$DEST" ]]; then
  cp -p "$DEST" "$DEST.backup.$(date -u +%Y%m%dT%H%M%SZ)"
fi
cat > "$DEST" <<'NEXUS_INSTALL_PAYLOAD'
#!/usr/bin/env bash
# [SS][TDOC-NEXUS-CHATGPT-CLOUD-PREFLIGHT-V5.1]
# Local-first, read-only Chromebook/Crostini capacity + cloud-tool readiness audit.
# Does not connect a remote shell, grant tokens, publish files, or modify partitions.
set -Eeuo pipefail
umask 077
AE="${AE:-$HOME/Æ}"
ROOT="$AE/nexus-cloud"
LOG_DIR="$ROOT/logs"
STATE_DIR="$ROOT/state"
WORK_DIR="$ROOT/workspace"
mkdir -p "$LOG_DIR" "$STATE_DIR" "$WORK_DIR"
chmod 700 "$ROOT" "$LOG_DIR" "$STATE_DIR" "$WORK_DIR"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
LOG="$LOG_DIR/preflight_${STAMP}.log"
STATE="$STATE_DIR/preflight_${STAMP}.json"

status() { if command -v "$1" >/dev/null 2>&1; then printf 'present'; else printf 'missing'; fi; }
{
  printf 'NEXUS CLOUD PREFLIGHT v5.1 | %s\n' "$STAMP"
  printf 'Host: %s\n' "$(hostname 2>/dev/null || printf unknown)"
  printf 'Kernel: %s\n' "$(uname -srm 2>/dev/null || printf unknown)"
  printf 'NEXUS workspace: %s\n' "$WORK_DIR"
  printf '\nHOME filesystem (actual OS report):\n'
  df -hP "$HOME" || true
  printf '\nRelevant tools:\n'
  for tool in python3 git gh codex ssh node; do printf '  %-10s %s\n' "$tool" "$(status "$tool")"; done
  if command -v codex >/dev/null 2>&1; then
    printf '\nCodex version: '
    timeout 8 codex --version 2>&1 | head -n 2 || true
  fi
  printf '\nOld Samsung controller in current HOME: '
  if [ -f "$HOME/.config/nexus/samsung_controller.py" ]; then printf 'present\n'; else printf 'not present\n'; fi
  printf 'Cloud workspace authentication: NOT TESTED (must be authorized in ChatGPT/Codex UI)\n'
  printf 'Remote Chromebook terminal pairing: NOT ENABLED by this preflight\n'
  printf 'GitHub repository safety: nexus_core cloud remote visibility must be reviewed before publishing.\n'
} | tee "$LOG"

if command -v python3 >/dev/null 2>&1; then
  export NEXUS_PREFLIGHT_LOG="$LOG" NEXUS_PREFLIGHT_STATE="$STATE" NEXUS_PREFLIGHT_WORK="$WORK_DIR"
  python3 - <<'PY'
import json, os, platform, shutil, subprocess, datetime
home = os.path.expanduser('~')
usage = shutil.disk_usage(home)
data = {
  'protocol': 'TDOC-NEXUS-CHATGPT-CLOUD-PREFLIGHT-V5.1',
  'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'platform': platform.platform(),
  'home_free_bytes': usage.free,
  'home_total_bytes': usage.total,
  'home_used_bytes': usage.used,
  'workspace': os.environ['NEXUS_PREFLIGHT_WORK'],
  'tools': {t: bool(shutil.which(t)) for t in ('python3','git','gh','codex','ssh','node')},
  'native_chatgpt_cloud': 'not_verified_by_local_script',
  'codex_cloud_environment': 'not_verified_by_local_script',
  'remote_shell': 'not_enabled',
}
path = os.environ['NEXUS_PREFLIGHT_STATE']
tmp = path + '.tmp'
with open(tmp, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.flush()
    os.fsync(f.fileno())
os.replace(tmp, path)
os.chmod(path, 0o600)
print('\nMachine-readable status:', path)
PY
fi
printf '\nPreflight log: %s\n' "$LOG"
printf 'NEXT: In ChatGPT open the Living System project -> Work, or open Codex Cloud to create an authenticated environment.\n'
NEXUS_INSTALL_PAYLOAD
chmod 700 "$DEST"
if ! bash -n "$DEST"; then printf 'Validation failed: %s\n' "$DEST" >&2; exit 2; fi
printf 'Saved: %s\n' "$DEST"
bash "$DEST"