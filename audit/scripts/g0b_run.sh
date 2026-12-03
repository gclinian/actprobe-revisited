#!/usr/bin/env bash
# [exp-G0B] Run one command with the valid-input switch on, inside an existing overlay root (built by
# scripts/g0b_valid.py overlay / scripts/g0b_rebuild.sh), e.g. a check script cited by the drafts:
#   bash scripts/g0b_run.sh scratch/g0b/out/dry1/root python -B scripts/lead_check_twins.py
# CPU only (CUDA_VISIBLE_DEVICES=""), nice 15, own process group (a GPU-0 violation ends only this command).
set -uo pipefail
OV=$(realpath "${1:?usage: g0b_run.sh <overlay_root> <command ...>}"); shift
[ -f "$OV/G0B_OVERLAY.json" ] || { echo "$OV is not an overlay root" >&2; exit 2; }
cd "$OV"
source "$OV/env.sh" >/dev/null
export CUDA_VISIBLE_DEVICES="" G0B_WRITE_ROOTS="${G0B_WRITE_ROOTS:-$(dirname "$OV")}"
setsid -w nice -n 15 "$@"
