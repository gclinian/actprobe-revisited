"""[exp-A] P0b: v3 failure labels for the pi0 LIBERO-10 episodes (results/rep_pi0/labels.jsonl).

  python scripts/rep_pi0_labels.py [--workers 4]     (ROLLOUT env: source env_rollout.sh; CPU only, no rendering)

Unchanged v3 labeller: scripts/own_label_failures.py replay_task / timeline_one (= apdata.replay + apdata.events v3),
via rep_labels.process, outputs under results/rep_pi0/labels/{replay,timeline}_pi0_<source>/. Episodes = the snapshot
in results/rep_pi0/episodes.csv (rep_pi0_dataset.py).
Deadline statistics (apdata.events.task_stats: slowest successful episode per task, grasp radius from successful
grasps) are computed, as own_label_failures.py does for a campaign, from the policy's OWN episodes, separately per
group ('campaign' = campaign 3, 'validation' = validation + re-run batch). Sensitivity: every episode is also labelled
with the SmolVLA campaign-1 statistics (results/own/task_stats_v3.json); type disagreements are counted.
Call-rate check: the timeline + label of every episode are recomputed with the record's n_calls doubled; the fields
that change are listed (the labeller works on env steps; only fields that pass n_calls through may change).
Every label gets t_event_call = floor(t_event / 5) (pi0 call executing at the event step) next to t_event (env step).
Out: results/rep_pi0/labels.jsonl, results/rep_pi0/labels_checks.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_labels as RL  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import own_label_failures as OLF  # noqa: E402
from apdata import common as AC  # noqa: E402

OUT = RC.RUN / "results/rep_pi0"
REPLAN = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    OLF.set_version(3)
    EV = OLF.EV
    snap = pd.read_csv(OUT / "episodes.csv")
    DIRS = {s_: RC.RUN / d for s_, d in zip(snap.source, snap.source_dir)}   # source tag -> campaign directory
    sm_stats = json.loads((RC.RUN / "results/own/task_stats_v3.json").read_text())
    tl, recs_by_uid, group_of = {}, {}, {}
    for src, camp in sorted(DIRS.items()):
        want = set(snap[snap.source == src].key)
        if not want:
            continue
        ok, _ = AC.read_records(camp)
        recs = [r for r in ok if r["key"] in want]
        assert len(recs) == len(want), (src, len(recs), len(want))
        t = RL.process(camp, f"pi0_{src}", recs, a.workers, lab_root=OUT / "labels")
        for r in recs:
            uid = f"{src}:{r['key']}"
            tl[uid] = t[r["key"]]
            recs_by_uid[uid] = r
    group_of = dict(zip(snap.uid, snap.group))
    labels, n_dis, dis = [], 0, Counter()
    stats_by_group = {}
    for g in sorted(set(snap.group)):
        stats_by_group[g] = EV.task_stats([tl[u] for u in snap[snap.group == g].uid])
    for u in snap.uid:
        x = EV.label(tl[u], stats_by_group[group_of[u]][tl[u]["task"]])
        y = EV.label(tl[u], sm_stats[tl[u]["task"]])
        x.update(uid=u, group=group_of[u], source=u.split(":", 1)[0], replan=REPLAN,
                 t_event_call=None if x.get("t_event") is None else int(x["t_event"]) // REPLAN,
                 type_with_smolvla_stats=y["type"], t_event_with_smolvla_stats=y.get("t_event"))
        if y["type"] != x["type"]:
            n_dis += 1
            dis[(x["type"], y["type"])] += 1
        labels.append(x)
    # call-rate dependence: recompute timelines + labels with n_calls doubled
    changed = Counter()
    n_cr = 0
    for u in snap.uid:
        r = recs_by_uid[u]
        src = u.split(":", 1)[0]
        RL.set_dirs(f"pi0_{src}", OUT / "labels")
        info = json.loads(OLF.static_path(r).read_text())
        with np.load(OLF.rp_path(r), allow_pickle=False) as rz, np.load(DIRS[src] / r["file"], allow_pickle=False) as z:
            rp = {k: rz[k] for k in rz.files}
            m = json.loads(str(z["meta_json"]))
            meta = dict(key=r["key"], bench=r["bench"], task=r["task"], task_id=r["task_id"], seed=r["seed"],
                        init=r["init"], success=bool(r["success"]), max_steps=m["max_steps"],
                        n_calls=2 * int(r["n_calls"]), instruction=m["instruction"])
            tl2 = EV.timeline(meta, z, rp, info)
        st = stats_by_group[group_of[u]][tl[u]["task"]]
        l1, l2 = EV.label(tl[u], st), EV.label(tl2, st)
        for k in set(l1) | set(l2):
            if json.dumps(l1.get(k), sort_keys=True) != json.dumps(l2.get(k), sort_keys=True):
                changed[k] += 1
        for k in set(tl[u]) | set(tl2):
            if k != "version" and json.dumps(tl[u].get(k), sort_keys=True) != json.dumps(tl2.get(k), sort_keys=True):
                changed[f"timeline.{k}"] += 1
        n_cr += 1
    rp_ = [tl[u]["replay"] for u in snap.uid]
    chk = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), episodes=len(labels),
               per_group={g: dict(Counter(x["type"] for x in labels if x["group"] == g)) for g in sorted(set(snap.group))},
               successes_per_task_for_deadlines={g: {RC.short_task(t): v["n_success"] for t, v in s.items()}
                                                 for g, s in stats_by_group.items()},
               type_disagreements_own_vs_smolvla_stats=n_dis,
               type_disagreement_pairs={f"{a_}->{b_}": n for (a_, b_), n in dis.items()},
               replay_cond_mismatch_steps=int(sum(x["cond_mismatch"] for x in rp_)),
               replay_episodes_with_cond_mismatch=int(sum(x["cond_mismatch"] > 0 for x in rp_)),
               replay_pred_errors=int(sum(sum(x["pred_errors"]) for x in rp_)),
               replay_min_touch_agree=float(min([x["touch_agree"] for x in rp_], default=np.nan)),
               label_success_vs_record=int(sum(int(x["success"]) != int(recs_by_uid[x["uid"]]["success"]) for x in labels)),
               call_rate_check=dict(episodes=n_cr, fields_changed_when_n_calls_doubled=dict(changed)),
               timeline_version=OLF.TIMELINE_VERSION, rules_module="src/apdata/events.py")
    assert chk["label_success_vs_record"] == 0
    RC.atomic_write_text(OUT / "labels.jsonl", "".join(json.dumps(x) + "\n" for x in labels))
    RC.atomic_write_text(OUT / "labels_checks.json", json.dumps(chk, indent=1))
    print(json.dumps(chk, indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] pi0 labels: {len(labels)}; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
