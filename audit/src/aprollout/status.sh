#!/bin/bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# Campaign status: episodes done/planned, success per suite and task, crashes, in-progress episodes, episodes/hour, ETA,
# disk use. Usage: src/aprollout/status.sh [campaign_name=campaign1] [--tasks-all]
RUN_DIR=${ACTPROBE_AUDIT_ROOT}
NAME=${1:-campaign1}
CAMP=$RUN_DIR/data/smolvla_nominal/$NAME
[ -d "$CAMP" ] || { echo "no campaign dir $CAMP"; exit 1; }
echo "=== $NAME  ($(date '+%F %T'))  tmux: $(tmux ls 2>/dev/null | grep -o "^ap-roll-$NAME[^:]*" | tr '\n' ' ')$( [ -e $CAMP/STOP ] && echo ' [STOP requested]')"
$RUN_DIR/env_rollout/bin/python - "$CAMP" "$2" <<'EOF'
import json, sys, time, os, collections
from pathlib import Path
camp = Path(sys.argv[1]); show_all = len(sys.argv) > 2 and sys.argv[2] == "--tasks-all"
def rj(p):
    out = []
    if p.exists():
        for l in open(p):
            try: out.append(json.loads(l))
            except Exception: pass
    return out
plan = rj(camp / "plan.jsonl"); eps = list({r["key"]: r for r in rj(camp / "episodes.jsonl")}.values())
claims = rj(camp / "claims.jsonl"); meta = json.load(open(camp / "meta.json"))
launches = [l.split()[0] for l in open(camp / "launches.txt")] if (camp / "launches.txt").exists() else []
now = time.time()
ok = [r for r in eps if not r.get("error")]; crash = [r for r in eps if r.get("error")]
print(f"episodes finished {len(eps)}/{len(plan)} ({100*len(eps)/max(1,len(plan)):.1f}%)  ok {len(ok)}  crashed {len(crash)}")
order = [b for b in meta["order"]]
def rate(rs):
    n = len(rs); s = sum(bool(r.get("success")) for r in rs)
    return f"{s:3d}/{n:<3d} = {100*s/n:5.1f}%" if n else "   -/0          "
seeds = meta.get("seeds", [0, 1])
print("\nper suite (" + " / ".join(f"seed {s}" for s in seeds) + " / all):")
for b in order:
    rs = [r for r in ok if r["bench"] == b]; pl = [p for p in plan if p["bench"] == b]
    print(f"  {b:15s} done {len(rs):4d}/{len(pl):4d}   "
          + "".join(f"s{s} {rate([r for r in rs if r['seed']==s])}   " for s in seeds) + f"all {rate(rs)}")
if any("perturb_um" in p for p in plan):
    print("\nper perturbation level (plan order):")
    for um in list(dict.fromkeys(p["perturb_um"] for p in plan)):
        rs = [r for r in ok if r.get("perturb_um") == um]; pl = [p for p in plan if p["perturb_um"] == um]
        fl = sum(bool(r.get("perturb_flag")) for r in rs); rd = sum(r.get("perturb_redraws_total", 0) for r in rs)
        print(f"  delta {um/1000:6.1f} mm  done {len(rs):4d}/{len(pl):4d}   {rate(rs)}   flagged {fl}  redraws {rd}")
print("\nper task (tasks with >=1 finished episode" + ("" if show_all else "; --tasks-all for all") + "):")
tasks = []
for p in plan:
    if (p["bench"], p["task_id"], p["task"]) not in tasks: tasks.append((p["bench"], p["task_id"], p["task"]))
for b, tid, t in tasks:
    rs = [r for r in ok if r["task"] == t]
    if not rs and not show_all: continue
    Ts = [r["T"] for r in rs if r.get("success")]
    flag = ""
    if len(rs) >= 10 and all(r.get("success") for r in rs): flag = "  <- 100% so far"
    if len(rs) >= 10 and not any(r.get("success") for r in rs): flag = "  <- 0% so far"
    print(f"  {b:14s} t{tid} {rate(rs)}  meanT(succ) {sum(Ts)/len(Ts) if Ts else float('nan'):5.0f}  {t.split('/',1)[1][:70]}{flag}")
mism = [r for r in ok if r.get("cond_env_mismatch_steps") or (bool(r.get("success")) != bool(r.get("env_success")))]
print(f"\nsuccess-flag disagreements (our goal predicate vs env done): {len(mism)}" + (f"  e.g. {mism[0]['key']}" if mism else ""))
if crash:
    print(f"crashed episodes ({len(crash)}):")
    for r in crash[-10:]:
        print(f"  {r['key']}  [{r.get('worker')}] {r.get('crash_kind')}: {r['error'].strip().splitlines()[-1][:120]}")
# in progress
cur = launches[-1] if launches else None
done = {r["key"] for r in eps}
inprog = [c for c in claims if c.get("type") == "start" and c["launch"] == cur and c["key"] not in done]
print(f"\nin progress (launch {cur}): {len(inprog)}")
for c in inprog: print(f"  {c['worker']}  {c['key'][:90]}  running {now - c['t']:.0f}s")
# throughput
te = sorted(r["t_end"] for r in eps if r.get("t_end"))
if te:
    t_first = min(r["t_start"] for r in eps if r.get("t_start"))
    for win in (1800, 3600):
        n = sum(1 for t in te if t > now - win); w = min(win, now - t_first)  # window clipped to campaign age
        print(f"episodes in last {win//60:3d} min: {n:4d}  -> {n*3600/max(w,1):6.1f} episodes/h (window {w/60:.0f} min)")
    lr = [r for r in eps if r.get("launch") == cur and r.get("t_end")]
    if lr:
        t0 = min(r["t_start"] for r in lr); el = max(r["t_end"] for r in lr) - t0
        print(f"this launch: {len(lr)} episodes in {el/3600:.2f} h -> {len(lr)/max(el,1)*3600:.1f} episodes/h")
    # ETA: remaining work from per-suite mean worker-seconds per episode / active workers
    wall = collections.defaultdict(list)
    for r in ok:
        if r.get("wall_s"): wall[r["bench"]].append(r["wall_s"])
    ms = meta["max_steps"]
    known = {b: sum(v)/len(v) for b, v in wall.items() if v}
    if known:
        # suites without data: scale the per-step cost of measured suites by the step limit (rough)
        sps = sum(known[b]/ms[b] for b in known)/len(known)
        est = {b: known.get(b, sps*ms[b]) for b in order}
        remaining = collections.Counter(p["bench"] for p in plan if p["key"] not in done)
        nw = len({r["worker"] for r in eps if r.get("t_end", 0) > now - 1800}) or 4
        rem_s = sum(remaining[b]*est[b] for b in order)/nw
        print("mean worker-s/episode: " + ", ".join(f"{b} {est[b]:.0f}{'' if b in known else '(guess)'}" for b in order)
              + f"; active workers {nw}")
        print(f"ETA (per-suite durations): {rem_s/3600:.1f} h -> {time.strftime('%a %H:%M', time.localtime(now+rem_s))}")
        n30 = sum(1 for t in te if t > now - 1800)
        if n30:
            r_s = sum(remaining.values()) / (n30 / min(1800, now - t_first))
            print(f"ETA (naive, last-30-min rate): {r_s/3600:.1f} h")
# disk
sz = [r["file_bytes"] for r in ok if r.get("file_bytes")]
tot = sum(f.stat().st_size for f in camp.rglob("*") if f.is_file())
if sz:
    per = {b: [r["file_bytes"] for r in ok if r["bench"] == b and r.get("file_bytes")] for b in order}
    proj = sum((sum(v)/len(v) if v else sum(sz)/len(sz)) * sum(1 for p in plan if p["bench"] == b) for b, v in per.items())
    print(f"\ndisk: campaign dir {tot/1e9:.2f} GB; MB/episode " + ", ".join(f"{b} {sum(v)/len(v)/1e6:.2f}" for b, v in per.items() if v)
          + f"; projected total {proj/1e9:.1f} GB")
EOF
echo; nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader | sed 's/^/GPU /'
df -h $RUN_DIR | tail -n 1 | awk '{print "filesystem free: "$4}'
