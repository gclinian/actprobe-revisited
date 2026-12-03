#!/usr/bin/env bash
# Download the RoboCasa kitchen assets exactly as the fork's robocasa/scripts/download_kitchen_assets.py does
# (same 4 default packs, same URLs, aigen_objs skipped, extract into the parent of each target folder, delete zip),
# but with resume, size + sha256 recording, and a zip-path safety check. Approved: DECISIONS.md 2026-11-21 (a).
set -euo pipefail
source "${WM_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}/wm_env.sh"
A=$WM_TP/robocasa-cosmos-policy/robocasa/models/assets
DL=$WM_TP/robocasa_asset_zips; mkdir -p $DL
REC=$WM_LOGS/wm_cp_assets_download.jsonl
#      name                 url                                                                         parent dir (extract target)
PACKS=("textures            https://utexas.box.com/shared/static/otdsyfjontk17jdp24bkhy2hgalofbh4.zip   $A"
       "fixtures            https://utexas.box.com/shared/static/pobhbsjyacahg2mx8x4rm5fkz3wlmyzp.zip   $A"
       "objaverse           https://utexas.box.com/shared/static/ejt1kc2v5vhae1rl4k5697i4xvpbjcox.zip   $A/objects"
       "generative_textures https://utexas.box.com/shared/static/gf9nkadvfrowkb9lmkcx58jwt4d6c1g3.zip   $A")
for p in "${PACKS[@]}"; do
  read -r name url parent <<<"$p"
  z=$DL/$name.zip
  t0=$(date '+%F %T %Z')
  curl -fL --retry 20 --retry-delay 10 --retry-all-errors -C - -sS -o "$z" "$url"
  size=$(stat -c %s "$z"); sha=$(sha256sum "$z" | cut -d' ' -f1); t1=$(date '+%F %T %Z')
  echo "{\"pack\":\"$name\",\"url\":\"$url\",\"bytes\":$size,\"sha256\":\"$sha\",\"start\":\"$t0\",\"end\":\"$t1\",\"extract_to\":\"$parent\"}" | tee -a $REC
  mkdir -p "$parent"
  python3 -I - "$z" "$parent" <<'PY'
import os, sys, zipfile
z, dest = sys.argv[1], os.path.realpath(sys.argv[2])
with zipfile.ZipFile(z) as f:
    bad = [m for m in f.namelist() if m.startswith("/") or os.path.realpath(os.path.join(dest, m)).startswith(dest + os.sep) is False]
    if bad: sys.exit(f"unsafe paths in {z}: {bad[:5]}")
    n = len(f.infolist()); tot = sum(i.file_size for i in f.infolist())
    f.extractall(dest)
print(f"extracted {n} members, {tot} bytes uncompressed into {dest}")
PY
  cut -f1 <(python3 -I -c "import zipfile,sys;[print(i.filename) for i in zipfile.ZipFile(sys.argv[1]).infolist()]" "$z") > $WM_LOGS/wm_cp_assets_${name}_members.txt
  rm -f "$z"; echo "$(date '+%F %T') removed $z"
done
rmdir $DL 2>/dev/null || true
echo "ALL DONE $(date '+%F %T')"
