#!/bin/bash
# Every 5 s: for each running `python -m vlafd.rollout` process: cpu% over the interval (utime+stime of all threads,
# 100 = one full core), RSS, thread count; plus per-GPU used memory and per-process GPU memory. Stops when no rollout runs.
OUT=$1; HZ=$(getconf CLK_TCK)
declare -A last
echo "time pid cpu_pct rss_mb nthreads | gpu_mem(MiB) | compute_apps(pid:MiB)" > $OUT
seen=0
while true; do
  pids=$(pgrep -f "^python -m vlafd.rollout")
  if [ -z "$pids" ]; then idle=$((${idle:-0} + 1)); [ $seen = 1 ] && [ $idle -gt 30 ] && break; sleep 2; continue; fi
  seen=1; idle=0
  gm=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | tr '\n' ' ')
  ca=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | tr -d ' ' | tr '\n' ' ')
  for p in $pids; do
    [ -r /proc/$p/stat ] || continue
    read -r ut st <<< "$(awk '{print $14, $15}' /proc/$p/stat)"
    tot=$((ut + st)); now=$(date +%s.%N)
    if [ -n "${last[$p]}" ]; then
      read -r lt lnow <<< "${last[$p]}"
      cpu=$(echo "scale=1; 100*($tot-$lt)/$HZ/($now-$lnow)" | bc)
    else cpu=NA; fi
    last[$p]="$tot $now"
    rss=$(awk '/VmRSS/{print int($2/1024)}' /proc/$p/status); th=$(awk '/Threads/{print $2}' /proc/$p/status)
    echo "$(date +%H:%M:%S) $p $cpu $rss $th | $gm| $ca" >> $OUT
  done
  sleep 5
done
