#!/usr/bin/env bash
# [SS][TDOC-CRYPTIC-UNIVERSAL-V6.0.1]
# Save-as-normal, additive install; retains v6.0.0 controller and TDOC SQLite chain.
set -Eeuo pipefail
umask 077
SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AE="${AE:-$HOME/Æ}"
BIN="$AE/bin"
AUTONOMOUS="$AE/autonomous"
CFG="$HOME/.config/cryptic"
SOURCE="$SELF/src/cryptic_universal.py"
DEST="$CFG/cryptic_universal_v6_0_1.py"
SAVE="$AUTONOMOUS/tdoc-cryptic-universal-v6.0.1.sh"
WRAPPER="$BIN/cryptic-universal"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BIN" "$AUTONOMOUS" "$CFG" "$AE/logs"
chmod 700 "$BIN" "$AUTONOMOUS" "$CFG" "$AE/logs"
python3 -m py_compile "$SOURCE"
if [[ -e "$DEST" ]]; then cp -p "$DEST" "$DEST.backup.$STAMP"; fi
if [[ -e "$SAVE" ]]; then cp -p "$SAVE" "$SAVE.backup.$STAMP"; fi
if [[ -e "$WRAPPER" ]]; then cp -p "$WRAPPER" "$WRAPPER.backup.$STAMP"; fi
install -m 600 "$SOURCE" "$DEST"
install -m 700 "$SELF/install_v6_0_1.sh" "$SAVE"
# Write launcher atomically; preserve old launcher as rollback backup.
TMP="$BIN/.cryptic-universal.$STAMP.$$"
cat > "$TMP" <<'WRAP'
#!/usr/bin/env bash
set -Eeuo pipefail
exec python3 "$HOME/.config/cryptic/cryptic_universal_v6_0_1.py" "$@"
WRAP
chmod 700 "$TMP"
mv -f "$TMP" "$WRAPPER"
bash -n "$WRAPPER"
# Record exactly one local installation receipt per version + runtime artifact digest.
# This is local evidence only and MUST NOT claim APK/SSH/Drive success.
python3 - "$DEST" <<'PY'
import importlib.util, sys
from pathlib import Path
p = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location('cryptic_universal_patch', p)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
dig = mod.sha_file(p)
with mod.connect() as cx:
    rows = [__import__('json').loads(s) for (s,) in cx.execute('SELECT entry FROM tdoc ORDER BY seq DESC LIMIT 24')]
seen = any(x.get('version')=='6.0.1' and x.get('artifact_sha256')==dig and x.get('title')=='CRYPTIC v6.0.1 local upgrade' for x in rows)
if not seen:
    print(mod.record_tdoc(p,'6.0.1','CRYPTIC v6.0.1 local upgrade','local:offline_source_package','declared','Syntax-checked installed local source; live routes and APK still unverified'))
else:
    print('TDOC: existing v6.0.1 install receipt retained')
PY
printf 'Installed v6.0.1 controller: %s\n' "$WRAPPER"
printf 'Previous controller preserved; backups: %s.*%s\n' "$WRAPPER" "$STAMP"
"$WRAPPER" doctor
"$WRAPPER" tdoc verify