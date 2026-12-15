#!/usr/bin/env bash
# List the GPU usage of every configured server and pick the least used GPU.
#
#   bash complementarity/tools/gpu_status.sh [NEED_MIB]
#
# Run this from the machine that can ssh to the servers, before EVERY launch of a GPU job. The host list and the
# GPUs that must never be used are private settings in complementarity/local/hosts.env (gitignored):
#   GPU_HOSTS="hostA hostB"      GPU_EXCLUDE="hostB:0"
# Output: one row per GPU, then a line "PICK <host> <gpu_index>" and the exports to use on that host. Every call is
# appended to complementarity/local/gpu_dispatch.log.
# "Least used" = smallest (memory used % + utilisation %), ties broken by CPU load per core. A GPU with less than
# NEED_MIB free memory is not eligible.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
CFG=${COMP_HOSTS_ENV:-$HERE/../local/hosts.env}
[ -f "$CFG" ] || { echo "missing $CFG (see the header of this script)" >&2; exit 2; }
# shellcheck disable=SC1090
source "$CFG"
NEED=${1:-0}
LOG=$HERE/../local/gpu_dispatch.log
TMP=$(mktemp)
for h in $GPU_HOSTS; do
  out=$(timeout 25 ssh -o BatchMode=yes -o ConnectTimeout=8 "$h" \
    'nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits; echo "LOAD,$(cut -d" " -f1 /proc/loadavg),$(nproc)"' 2>/dev/null)
  if [ -z "$out" ]; then echo "$h|-|unreachable|0|0|0|0|0|unreachable" >> "$TMP"; continue; fi
  load=$(echo "$out" | awk -F, '$1=="LOAD"{print $2}')
  cores=$(echo "$out" | awk -F, '$1=="LOAD"{print $3}')
  echo "$out" | grep -v '^LOAD' | while IFS=, read -r idx name used total util; do
    idx=$(echo "$idx" | tr -d ' '); used=$(echo "$used" | tr -d ' '); total=$(echo "$total" | tr -d ' ')
    util=$(echo "$util" | tr -d ' '); name=$(echo "$name" | sed 's/^ *//; s/NVIDIA GeForce //')
    status=ok
    for ex in ${GPU_EXCLUDE:-}; do [ "$ex" = "$h:$idx" ] && status=EXCLUDED; done
    free=$((total - used))
    [ "$status" = ok ] && [ "$free" -lt "$NEED" ] && status="too_full"
    echo "$h|$idx|$name|$used|$total|$util|$load|$cores|$status" >> "$TMP"
  done
done
{
  echo "=== GPU status $(date '+%Y-%m-%d %H:%M:%S') (need ${NEED} MiB) ==="
  printf '%-12s %-3s %-10s %14s %6s %12s  %s\n' host gpu model 'mem used/total' util 'load/cores' status
  awk -F'|' '{printf "%-12s %-3s %-10s %7s/%-6s %5s%% %7s/%-4s  %s\n",$1,$2,$3,$4,$5,$6,$7,$8,$9}' "$TMP"
  pick=$(awk -F'|' '$9=="ok"{score=100*$4/$5+$6; lpc=($8>0)?$7/$8:9; printf "%.3f %.3f %s %s\n",score,lpc,$1,$2}' "$TMP" | sort -k1,1n -k2,2n | head -1)
  if [ -n "$pick" ]; then
    ph=$(echo "$pick" | awk '{print $3}'); pg=$(echo "$pick" | awk '{print $4}')
    echo "PICK $ph $pg"
    echo "  on $ph use:  export CUDA_VISIBLE_DEVICES=$pg MUJOCO_EGL_DEVICE_ID=$pg"
  else
    echo "PICK none (no eligible GPU; wait and run this again)"
  fi
} | tee -a "$LOG"
rm -f "$TMP"
