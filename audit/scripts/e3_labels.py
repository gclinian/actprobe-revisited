"""[exp-E3] PRIVILEGED event labels (simulator state) for the valid SmolVLA sets, with the existing label code.

  source env_rollout.sh; CUDA_VISIBLE_DEVICES="" NUMBA_CACHE_DIR=cache/e3/numba nice -n 15 python -B scripts/e3_labels.py

scripts/own_label_failures.py (imported, not edited; --version 3 rules = apdata.events, replay_v3) with its replay /
timeline directories redirected into cache/e3/labels/{replay,timeline}_c<campaign>/ (as scripts/rep_labels.py does);
campaign directories = the valid sets (records via src/method_own/valid.py, gpu == "1" asserted). Task statistics
(deadlines, R_near) from the campaign-1 valid timelines (apdata.events.task_stats, the own pipeline's rule), applied to
campaign 1 and campaign 2 alike (rep_labels.py applies the campaign-1 statistics to campaign 2 the same way).
Per episode: label (apdata.events.label) + anomalies (labeller-v3 failed grasp attempts, src/method_own/privileged.py).
Out: cache/e3/labels/labels_c{1,2}.jsonl, task_stats_c1.json, anomalies_c{1,2}.jsonl. Incremental (replays kept).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import own_label_failures as OLF  # noqa: E402
from apdata import common as AC  # noqa: E402
from method_own import valid as VD  # noqa: E402
from method_own import privileged as PV  # noqa: E402

LAB = RUN / "cache/e3/labels"


def set_dirs(camp):
    AC.REPLAY = LAB / f"replay_c{camp}"
    AC.TIMELINE = LAB / f"timeline_c{camp}"


def process(camp, recs, workers):
    set_dirs(camp)
    cdir = VD.VALID[camp]
    for r in recs:
        VD.episode_path(r)          # asserts the symlink target before any worker opens it
    todo = [r for r in recs if not OLF.rp_path(r).exists() or not OLF.static_path(r).exists()]
    by_task = defaultdict(list)
    for r in todo:
        by_task[r["task"]].append(r)
    jobs = [(cdir, rs[i:i + 40]) for rs in by_task.values() for i in range(0, len(rs), 40)]
    errs = []
    t0 = time.time()
    if jobs:
        with Pool(max(1, min(4, workers))) as pool:
            for n, e in pool.imap_unordered(OLF.replay_task, jobs):
                errs += e
    print(f"[{time.strftime('%H:%M:%S')}] c{camp}: replay {len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    todo = [r for r in recs if OLF.rp_path(r).exists() and not OLF._tl_ok(r)]
    if todo:
        with Pool(max(1, min(4, workers))) as pool:
            for key, err in pool.imap_unordered(OLF.timeline_one, [(cdir, r) for r in todo], chunksize=4):
                if err:
                    errs.append(dict(key=key, error=err))
    print(f"[{time.strftime('%H:%M:%S')}] c{camp}: timelines {len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    assert not errs, errs[:5]
    return {r["key"]: json.loads(OLF.tl_path(r).read_text()) for r in recs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OLF.set_version(3)
    EV = OLF.EV
    LAB.mkdir(parents=True, exist_ok=True)
    tls = {}
    for camp in (1, 2):
        recs = VD.records(camp)
        tls[camp] = process(camp, recs, a.workers)
    stats = EV.task_stats(list(tls[1].values()))
    (LAB / "task_stats_c1.json").write_text(json.dumps(stats, indent=1))
    for camp in (1, 2):
        labs, anos = [], []
        for k, tl in tls[camp].items():
            st = stats.get(tl["task"])
            assert st is not None, (camp, tl["task"], "no campaign-1 statistics for this task")
            lab = EV.label(tl, st)
            lab["campaign"] = camp
            labs.append(lab)
            an = PV.anomalies(tl, st)
            an.update(key=k, campaign=camp, success=bool(tl["success"]), T=int(tl["T"]))
            anos.append(an)
        (LAB / f"labels_c{camp}.jsonl").write_text("\n".join(json.dumps(x) for x in labs) + "\n")
        (LAB / f"anomalies_c{camp}.jsonl").write_text("\n".join(json.dumps(x) for x in anos) + "\n")
        print(f"c{camp}: {len(labs)} labels {dict(Counter(x['type'] for x in labs))}", flush=True)
    print("E3_LABELS_DONE", flush=True)


if __name__ == "__main__":
    main()
