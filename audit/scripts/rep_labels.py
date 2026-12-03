"""[exp-A] Step 0b: failure labels (unchanged v3 rules) for the campaign-2 LIBERO-10 episodes.

  python scripts/rep_labels.py [--workers 4] [--n-check-per-task 4]     (ROLLOUT env: source env_rollout.sh; CPU only,
                                                                         no rendering)

Uses scripts/own_label_failures.py unchanged (imported; replay_task / timeline_one with --version 3 = apdata.events,
replay_v3) with output directories redirected into results/rep/labels/ (results/own/ is read-only):
  replay  -> results/rep/labels/replay_c<campaign>/,  timelines -> results/rep/labels/timeline_c<campaign>/.
Labels: apdata.events.label(timeline, task_stats) with the FROZEN campaign-1 task stats results/own/task_stats_v3.json
(deadlines = slowest successful campaign-1 episode of the task), so that the campaign-1 labels in
results/own/labels_v3.jsonl stay valid as they are and campaign-2 labels use the same deadlines.
Check: a fixed sample of campaign-1 LIBERO-10 episodes (per task n failures + n successes, rng 0; all if fewer) is
replayed and re-labelled from scratch with the same code; every label record must equal labels_v3.jsonl exactly
(all fields). Campaign-2 episodes = the snapshot in results/rep/episodes.csv (rep_dataset.py).
Out: results/rep/labels_c2.jsonl, results/rep/labels_checks.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402

sys.path.insert(0, str(RC.RUN / "src"))
import numpy as np  # noqa: E402
import own_label_failures as OLF  # noqa: E402
from apdata import common as AC  # noqa: E402

LAB = RC.OUT / "labels"


def set_dirs(tag, lab_root=LAB):
    AC.REPLAY = lab_root / f"replay_{tag}"
    AC.TIMELINE = lab_root / f"timeline_{tag}"


def process(camp_dir, tag, recs, workers, lab_root=LAB):
    """replay + timelines of the records recs of the campaign directory camp_dir (incremental; output directories
    <lab_root>/replay_<tag>, timeline_<tag>); returns {key: timeline}. Keys must be unique within one tag."""
    set_dirs(tag, lab_root)
    camp_dir = Path(camp_dir)
    todo = [r for r in recs if not OLF.rp_path(r).exists() or not OLF.static_path(r).exists()]
    by_task = defaultdict(list)
    for r in todo:
        by_task[r["task"]].append(r)
    jobs = [(camp_dir, rs[i:i + 40]) for rs in by_task.values() for i in range(0, len(rs), 40)]
    errs = []
    if jobs:
        with Pool(max(1, min(4, workers))) as pool:
            for n, e in pool.imap_unordered(OLF.replay_task, jobs):
                errs += e
    todo = [r for r in recs if OLF.rp_path(r).exists() and not OLF._tl_ok(r)]
    if todo:
        with Pool(max(1, min(4, workers))) as pool:
            for key, err in pool.imap_unordered(OLF.timeline_one, [(camp_dir, r) for r in todo], chunksize=4):
                if err:
                    errs.append(dict(key=key, error=err))
    assert not errs, errs[:5]
    out = {}
    for r in recs:
        out[r["key"]] = json.loads(OLF.tl_path(r).read_text())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--n-check-per-task", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    OLF.set_version(3)
    EV = OLF.EV
    stats = json.loads((RC.RUN / "results/own/task_stats_v3.json").read_text())
    old = {x["key"]: x for x in RC.load_json_lines(RC.RUN / "results/own/labels_v3.jsonl")}
    # ---------------- campaign-1 reproduction check
    c1, _ = AC.read_records(RC.CAMP[1])
    c1 = [r for r in c1 if r["bench"] == RC.BENCH]
    rng = np.random.default_rng(0)
    sample = []
    by_task = defaultdict(lambda: ([], []))
    for r in sorted(c1, key=lambda r: r["key"]):
        by_task[r["task"]][0 if r["success"] else 1].append(r)
    n = a.n_check_per_task
    for t in sorted(by_task):
        S, F = by_task[t]
        for L_ in (F, S):
            idx = rng.choice(len(L_), size=min(n, len(L_)), replace=False) if L_ else []
            sample += [L_[i] for i in sorted(idx)]
    tls1 = process(RC.CAMP[1], "c1", sample, a.workers)
    mism = []
    for r in sample:
        new = EV.label(tls1[r["key"]], stats[r["task"]])
        new = json.loads(json.dumps(new))
        if json.dumps(new, sort_keys=True) != json.dumps(old[r["key"]], sort_keys=True):
            diff = sorted(k for k in set(new) | set(old[r["key"]]) if new.get(k) != old[r["key"]].get(k))
            mism.append(dict(key=r["key"], fields=diff))
    types_checked = sorted({old[r["key"]]["type"] for r in sample})
    check = dict(c1_sample=len(sample), c1_sample_failures=sum(not r["success"] for r in sample),
                 types_in_sample=types_checked, mismatches=mism, passed=not mism,
                 rules_module=str(Path(EV.__file__).relative_to(RC.RUN)), timeline_version=OLF.TIMELINE_VERSION,
                 task_stats="results/own/task_stats_v3.json (frozen campaign-1 deadlines)")
    print(json.dumps(check, indent=1), flush=True)
    assert not mism, mism[:3]
    # ---------------- campaign 2
    c2, crashed = AC.read_records(RC.CAMP[2])
    # label exactly the snapshot of rep_dataset.py (results/rep/episodes.csv), so that all steps see the same episodes
    import pandas as pd
    snap = set(pd.read_csv(RC.OUT / "episodes.csv").query("campaign == 2").key)
    c2 = [r for r in c2 if r["bench"] == RC.BENCH and r["key"] in snap]
    assert len(c2) == len(snap), (len(c2), len(snap))
    tls2 = process(RC.CAMP[2], "c2", c2, a.workers)
    labels = []
    for r in sorted(c2, key=lambda r: (int(r["seed"]), r["task"], int(r["init"]))):
        x = EV.label(tls2[r["key"]], stats[r["task"]])
        x["campaign"] = 2
        labels.append(x)
    from collections import Counter

    cnt = Counter(x["type"] for x in labels)
    rp = [tls2[r["key"]]["replay"] for r in c2]
    check.update(c2_episodes=len(labels), c2_types=dict(cnt), c2_replay_cond_mismatch_steps=int(sum(x["cond_mismatch"] for x in rp)),
                 c2_replay_pred_errors=int(sum(sum(x["pred_errors"]) for x in rp)),
                 c2_min_touch_agree=float(min([x["touch_agree"] for x in rp], default=np.nan)),
                 c2_label_success_vs_record=sum(int(x["success"]) != int(r["success"]) for x, r in
                                                zip(labels, sorted(c2, key=lambda r: (int(r["seed"]), r["task"], int(r["init"]))))),
                 built=time.strftime("%Y-%m-%d %H:%M:%S"))
    RC.atomic_write_text(RC.OUT / "labels_c2.jsonl", "".join(json.dumps(x) + "\n" for x in labels))
    RC.atomic_write_text(RC.OUT / "labels_checks.json", json.dumps(check, indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] labels: c1 check {len(sample)} eps passed; c2 {len(labels)} labels "
          f"{dict(cnt)}; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
