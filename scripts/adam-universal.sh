#!/usr/bin/env bash
set -Eeuo pipefail
IFS=$'\n\t'

# ADAM Universal Controller
# Cross-platform bootstrap for Termux, Acode terminal, Linux/macOS, and Gaia's Window.
# No user-specific absolute paths are required. Actions are allowlisted and non-destructive by default.

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
ADAM_DIR="$ROOT/ADAM_CORE"
STATE_DIR="$ADAM_DIR/runtime"
LOG_DIR="$STATE_DIR/logs"
LOCK="$STATE_DIR/adam.lock"
CYCLE="${ADAM_CYCLE_ID:-$(date -u +%Y%m%dT%H%M%SZ)-$$}"
MAX_CYCLES="${ADAM_MAX_CYCLES:-1}"
ACTION="${1:-status}"

mkdir -p "$LOG_DIR"
exec 9>"$LOCK"
flock -n 9 || { echo "ADAM: another cycle is active"; exit 73; }

log(){ printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$LOG_DIR/adam.log"; }

have(){ command -v "$1" >/dev/null 2>&1; }

platform(){
  case "$(uname -s 2>/dev/null || echo unknown):$(uname -m 2>/dev/null || echo unknown)" in
    Linux:aarch64|Linux:arm64) echo "linux-arm64";;
    Linux:*) echo "linux";;
    Darwin:*) echo "macos";;
    *) echo "portable";;
  esac
}

capabilities(){
  printf '{"cycle":"%s","platform":"%s","capabilities":[' "$CYCLE" "$(platform)"
  local first=1 c; for c in git python3 node npm rg find sha256sum shasum curl; do
    if have "$c"; then [[ $first -eq 0 ]] && printf ','; printf '"%s"' "$c"; first=0; fi
  done
  printf ']}\n'
}

search_roots(){
  local roots=()
  [[ -d "$HOME/Æ" ]] && roots+=("$HOME/Æ")
  [[ -d "$HOME/Monolith" ]] && roots+=("$HOME/Monolith")
  [[ -d "$HOME/storage" ]] && roots+=("$HOME/storage")
  [[ -d "$HOME/shared" ]] && roots+=("$HOME/shared")
  [[ -d "/sdcard" ]] && roots+=("/sdcard")
  [[ -d "/storage/emulated/0" ]] && roots+=("/storage/emulated/0")
  [[ -d "/mnt/data" ]] && roots+=("/mnt/data")
  [[ -d "$ROOT" ]] && roots+=("$ROOT")
  printf '%s\n' "${roots[@]}" | awk 'NF && !seen[$0]++'
}

scan(){
  local out="$STATE_DIR/path-index.jsonl"; : > "$out"
  while IFS= read -r base; do
    find "$base" -maxdepth 8 \( -name 'TDOC-*' -o -name 'tdoc-*' -o -name '*Monolith*' -o -name '*Nexus_Core*' -o -name '*nexus*' -o -name '*gaia*' -o -name '*adam*' -o -name 'Æ' \) -print 2>/dev/null |
      while IFS= read -r p; do printf '{"cycle":"%s","path":%q}\n' "$CYCLE" "$p" >> "$out"; done
  done < <(search_roots)
  log "scan complete: $out"
}

verify(){
  git -C "$ROOT" status --short > "$STATE_DIR/git-status.txt" || true
  git -C "$ROOT" rev-parse HEAD > "$STATE_DIR/head.sha" 2>/dev/null || true
  capabilities > "$STATE_DIR/capabilities.json"
  log "verification complete"
}

field_demo(){
  local out="$ROOT/docs/field-state.json"
  mkdir -p "$(dirname "$out")"
  cat > "$out" <<EOF
{
  "schema":"adam-shared-field/v1",
  "origin":[0,0,0],
  "cycle":"$CYCLE",
  "expression":"f(x,y,z)",
  "operators":["exp","log","SDF","Clifford","Quaternion","exp-map","Riemannian","neural-implicit","hash-grid"],
  "render_pipeline":["field","triple-raymarch","offscreen-mirror","gesture/audio forcing"],
  "solver_pipeline":["algebraic","Diophantine","transcendental","approximation","certificate","residual"],
  "status":"declarative-demo"
}
EOF
  log "field state updated"
}

pull_cycle(){
  git -C "$ROOT" pull --ff-only
  verify
  scan
  field_demo
  log "pull cycle complete: $CYCLE"
}

push_cycle(){
  verify
  scan
  field_demo
  git -C "$ROOT" add ADAM_CORE docs/field-state.json scripts/adam-universal.sh
  if git -C "$ROOT" diff --cached --quiet; then log "nothing to commit"; return 0; fi
  git -C "$ROOT" commit -m "ADAM cycle $CYCLE [skip adam-loop]"
  git -C "$ROOT" push
}

propose(){
  local out="$STATE_DIR/evolution-proposals.jsonl"
  printf '%s\n' "{\"cycle\":\"$CYCLE\",\"proposal\":\"evaluate new capability adapters and mathematical field operators\",\"policy\":\"proposal-only\"}" >> "$out"
  log "self-evolution proposal recorded; no automatic code mutation"
}

case "$ACTION" in
  status) capabilities; git -C "$ROOT" status --short || true ;;
  scan) scan ;;
  verify) verify ;;
  field) field_demo ;;
  pull) pull_cycle ;;
  push) push_cycle ;;
  evolve) propose ;;
  bootstrap) verify; scan; field_demo; propose; log "bootstrap complete" ;;
  *) echo "usage: $0 {status|scan|verify|field|pull|push|evolve|bootstrap}"; exit 2;;
esac
