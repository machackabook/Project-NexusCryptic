#!/usr/bin/env bash
# [SS][TDOC-CRYPTIC-UNIVERSAL-v6.0.0] Save-as-normal installer
set -Eeuo pipefail
umask 077
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AE="${AE:-$HOME/Æ}"
BIN="$AE/bin"
SAVE="$AE/autonomous/tdoc-cryptic-universal-v6.0.0.sh"
TARGET="$HOME/.config/cryptic/cryptic_universal_v6_0.py"
mkdir -p "$BIN" "$AE/autonomous" "$(dirname "$TARGET")"
python3 -m py_compile "$HERE/src/cryptic_universal.py"
if [[ -e "$TARGET" ]]; then cp -p "$TARGET" "$TARGET.backup.$(date -u +%Y%m%dT%H%M%SZ)"; fi
install -m 600 "$HERE/src/cryptic_universal.py" "$TARGET"
if [[ -e "$SAVE" ]]; then cp -p "$SAVE" "$SAVE.backup.$(date -u +%Y%m%dT%H%M%SZ)"; fi
cp -p "$HERE/install_v6_0.sh" "$SAVE"
chmod 700 "$SAVE"
cat > "$BIN/cryptic-universal" <<'WRAP'
#!/usr/bin/env bash
set -Eeuo pipefail
exec python3 "$HOME/.config/cryptic/cryptic_universal_v6_0.py" "$@"
WRAP
chmod 700 "$BIN/cryptic-universal"
printf 'Saved: %s\nController: %s\n' "$SAVE" "$BIN/cryptic-universal"
"$BIN/cryptic-universal" doctor
"$BIN/cryptic-universal" tdoc verify