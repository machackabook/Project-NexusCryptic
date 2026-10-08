#!/usr/bin/env bash
# [SS][TDOC-CRYPTIC-ROUTING-TABLE-V5.5] additive safe installer
set -Eeuo pipefail
umask 077
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AE="${AE:-$HOME/Æ}"
mkdir -p "$AE/autonomous" "$AE/bin" "$HOME/.config/nexus"
chmod 700 "$AE/autonomous" "$AE/bin" "$HOME/.config/nexus"
SRC="$ROOT/src/cryptic_route_v5_5.py"
DEST="$HOME/.config/nexus/cryptic_route_v5_5.py"
if [[ ! -f "$SRC" ]]; then echo "Missing $SRC" >&2; exit 1; fi
python3 -m py_compile "$SRC"
if [[ -f "$DEST" ]]; then cp -p "$DEST" "$DEST.backup.$(date -u +%Y%m%dT%H%M%SZ)"; fi
install -m 600 "$SRC" "$DEST"
cat > "$AE/bin/cryptic-route" <<'WRAP'
#!/usr/bin/env bash
set -Eeuo pipefail
exec python3 "$HOME/.config/nexus/cryptic_route_v5_5.py" "$@"
WRAP
chmod 700 "$AE/bin/cryptic-route"
if [[ ! -e "$HOME/.config/nexus/pipe_v5_4.py" ]]; then
  echo "Legacy NEXUS pipe not installed. Install separately after review:"
  echo "  bash '$ROOT/legacy/tdoc_nexus_mesh_pipe_v5_4.sh'"
fi
printf '\nNEXUS CRYPTIC v5.5 installed. No remote listener launched.\n'
"$AE/bin/cryptic-route" doctor
"$AE/bin/cryptic-route" verify