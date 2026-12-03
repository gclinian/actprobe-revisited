"""[exp-PB] Paper B §10: the start gate 'do not start when both other attempts failed' for the π0 checkpoint, on the
symmetric definition of scripts/pb_pi05_checks.py (b) (every rollout of a scene in turn as the target, the other two as
history). Run inside the S-F overlay so that data/pi0_nominal/campaign3b -> campaign3b_valid (1,500 GPU-1 episodes):
  bash scripts/g0b_run.sh scratch/g0b/out/real_S-F/root python -B <abs path>/scripts/pb_pi0_gate.py
Records with an error field are skipped, as in pb_pi05_checks.py."""
import collections, json, os
p = "data/pi0_nominal/campaign3b/episodes.jsonl"
print("file", p, "->", os.path.realpath(p))
pi = collections.defaultdict(dict); gpus = collections.Counter()
for l in open(p):
    r = json.loads(l)
    if not r.get("error"):
        pi[(r["task"].split("/")[-1], int(r["init"]))][int(r["seed"])] = int(not r["success"]); gpus[str(r.get("gpu"))] += 1
n = sum(len(v) for v in pi.values()); f = sum(sum(v.values()) for v in pi.values())
print(f"pi0 episodes {n}, failures {f}, scenes {len(pi)}, gpu field {dict(gpus)}")
full = [k for k in pi if all(s in pi[k] for s in (0, 1, 2))]
rs = rf = ns = nf = 0
for k in full:
    for s in (0, 1, 2):
        h = sum(pi[k][o] for o in (0, 1, 2) if o != s)
        if pi[k][s]: nf += 1; rf += h == 2
        else: ns += 1; rs += h == 2
print(f"(b) gate 'both other attempts failed', every rollout as target ({len(full)} scenes): refuses {rs} of {ns} successes "
      f"({100*rs/ns:.1f} %), avoids {rf} of {nf} failures ({100*rf/nf:.1f} %)")
