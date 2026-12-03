"""[exp-A] P0: pi0 LIBERO-10 episode table + per-call training-free scores (results/rep_pi0/).

  python scripts/rep_pi0_dataset.py [--workers 4]        (analysis env: source env.sh)

Sources (only FINISHED episodes = records in episodes.jsonl, via apdata.common.read_records):
  group 'campaign'   : data/pi0_nominal/campaign3b (lean recording, source c3b; noise seeds 0, 1, 2) + re-run dirs
                       campaign3b_rerun_b* (sources c3b<b..>); group 'campaign3_sixrow': data/pi0_nominal/campaign3 (c3)
  group 'validation' : data/pi0_nominal/_validate (val; seed 0, inits 0-1) + _validate_rerun (valrerun; two keys of
                       _validate run again). Flagged and NOT pooled with the campaign by the analysis.
Episode id uid = '<source>:<key>' (a re-run has the same key as its original). pi0 is not bit-reproducible, so every
finished episode of a (task, init) cell is one replicate of that cell's scene (in_E = 1 for all).
Per-call scores: scripts/rep_features.py:chunk_scores(chunks_env, r = replan = 5, row_layout from the episode meta)
(definitions there; lean 2-row files: stac_multi / stac_energy / samp_var = NaN = n/a).
Checks (results/rep_pi0/dataset_checks.json): (1) rep_features.chunk_scores(r = 10) is bit-identical to
scripts/ownaudit_extra.py:feats on SmolVLA campaign-1 episodes; (2) every pi0 episode: meta replan == 5, call_t every
5 steps, n_calls == ceil(T / 5), failures have 100 calls; (3) scene: md5 of the init state and fixture positions equal
the SmolVLA campaign-1 seed-0 episode of the same cell (asserted), object positions after the first env step
reported (they depend on the first executed action, which differs between policies).
Outputs: results/rep_pi0/episodes.csv, calls.npz, dataset_checks.json; cache results/rep_pi0/feat_cache/<source>/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
import traceback
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402

sys.path.insert(0, str(RC.RUN / "src"))
import numpy as np  # noqa: E402
from apdata import common as AC  # noqa: E402
import ownaudit_extra as OX  # noqa: E402
from rep_features import chunk_scores  # noqa: E402

OUT = RC.RUN / "results/rep_pi0"
PI0 = RC.RUN / "data/pi0_nominal"


def sources():
    """(group, source tag, directory). Main group 'campaign' = campaign3b (lean recording) + its re-run directories
    campaign3b_rerun_b* (re-runs of lost episodes, same keys). Separate groups, never pooled into the main numbers:
    'campaign3_sixrow' = the earlier six-row campaign3, 'validation' = _validate + _validate_rerun."""
    out = [("campaign", "c3b", PI0 / "campaign3b")]
    for d in sorted(PI0.glob("campaign3b_rerun_b*")):
        if d.is_dir():
            out.append(("campaign", "c3b" + d.name.split("campaign3b_rerun_", 1)[1], d))
    out += [("campaign3_sixrow", "c3", PI0 / "campaign3"),
            ("validation", "val", PI0 / "_validate"), ("validation", "valrerun", PI0 / "_validate_rerun")]
    return [x for x in out if x[2].exists()]


SOURCES = sources()
REPLAN = 5
FEATS = ["tce", "samp_var", "stac_energy", "stac_multi", "acm", "instr_gap"]
VERSION = 2


def cache_path(src, rec):
    return OUT / "feat_cache" / src / (AC.stem(rec) + ".npz")


def one(args):
    src, camp, rec = args
    out = cache_path(src, rec)
    try:
        with np.load(camp / rec["file"], allow_pickle=False) as z:
            meta = json.loads(str(z["meta_json"]))
            assert int(meta["replan"]) == REPLAN, meta["replan"]
            ct = np.asarray(z["call_t"])
            assert len(ct) < 2 or np.all(np.diff(ct) == REPLAN), "call_t not every 5 steps"
            rl = meta.get("row_layout")
            f = chunk_scores(np.asarray(z["chunks_env"]), REPLAN, rl)
            arr = {k: f[k] for k in FEATS}
            arr["init_obj_pos"] = np.asarray(z["obj_pos_f32"][0], np.float32)
            arr["fixture_pos"] = np.asarray(z["fixture_pos"], np.float64)
            sa = np.asarray(z["sim_state_after_init"], np.float64)
            arr["init_state_md5"] = np.array(hashlib.md5(np.round(sa[1:], 8).tobytes()).hexdigest())
            arr["n_calls"] = np.array(len(ct))
            arr["T"] = np.array(len(z["action"]))
            arr["max_steps"] = np.array(meta["max_steps"])
            arr["version"] = np.array(VERSION)
            arr["n_rows"] = np.array(len(rl))
            arr["mode"] = np.array(str(meta.get("mode", "full")))
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".tmp.npz")
        np.savez(tmp, **arr)
        os.replace(tmp, out)
        return rec["key"], None
    except Exception:
        return rec["key"], traceback.format_exc().strip().splitlines()[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--n-check-smolvla", type=int, default=20)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    checks = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"))
    # (1) parameterised scores == ownaudit_extra.feats at r = 10 (SmolVLA campaign 1)
    c1, _ = AC.read_records(RC.CAMP[1])
    c1 = sorted([r for r in c1 if r["bench"] == RC.BENCH], key=lambda r: r["key"])
    rng = np.random.default_rng(0)
    smp = [c1[i] for i in sorted(rng.choice(len(c1), size=min(a.n_check_smolvla, len(c1)), replace=False))]
    mx = 0.0
    for r in smp:
        with np.load(RC.CAMP[1] / r["file"], allow_pickle=False) as z:
            Ch = np.asarray(z["chunks_env"])
        A, B = chunk_scores(Ch, 10), OX.feats(Ch)
        for k in A:
            mx = max(mx, float(np.max(np.abs(A[k].astype(np.float64) - B[k].astype(np.float64)))))
    assert mx == 0.0, mx
    checks["chunk_scores_r10_vs_ownaudit_extra"] = dict(smolvla_episodes=len(smp), max_abs_diff=mx, passed=True)
    # pi0 records
    recs, status = [], {}
    for group, src, camp in SOURCES:
        ok, crashed = AC.read_records(camp)
        ok = [r for r in ok if r["bench"] == RC.BENCH]
        status[src] = dict(dir=str(camp.relative_to(RC.RUN)), group=group, finished=len(ok),
                           crashed=len([r for r in crashed if r.get("bench") == RC.BENCH]),
                           planned=sum(1 for _ in open(camp / "plan.jsonl")) if (camp / "plan.jsonl").exists() else None,
                           per_seed=dict(sorted(Counter(int(r["seed"]) for r in ok).items())))
        recs += [(group, src, camp, r) for r in ok]
    checks["status"] = status
    def stale(src, r):
        p = cache_path(src, r)
        if not p.exists():
            return True
        with np.load(p, allow_pickle=False) as z:
            return "version" not in z.files or int(z["version"]) != VERSION
    todo = [(src, camp, r) for g, src, camp, r in recs if stale(src, r)]
    print(f"[{time.strftime('%H:%M:%S')}] pi0: {len(recs)} finished LIBERO-10 episodes ({status}); {len(todo)} to compute",
          flush=True)
    errs = []
    if todo:
        with Pool(max(1, min(4, a.workers))) as pool:
            for key, err in pool.imap_unordered(one, todo, chunksize=2):
                if err:
                    errs.append((key, err))
    assert not errs, errs[:5]
    twins = RC.twin_table()
    rows, arrs, off, extra = [], {k: [] for k in FEATS}, [0], {}
    recs.sort(key=lambda x: (x[3]["task"], int(x[3]["init"]), x[0], int(x[3]["seed"]), x[1]))
    bad_calls = []
    for group, src, camp, r in recs:
        uid = f"{src}:{r['key']}"
        with np.load(cache_path(src, r), allow_pickle=False) as z:
            K, T, ms = int(z["n_calls"]), int(z["T"]), int(z["max_steps"])
            assert K == int(r["n_calls"]) == len(z["tce"]), (uid, K, r["n_calls"])
            if K != math.ceil(T / REPLAN) or (not r["success"] and (K != 100 or T != 500)):
                bad_calls.append(uid)
            for k in FEATS:
                arrs[k].append(np.asarray(z[k], np.float64))
            extra[uid] = dict(obj=np.asarray(z["init_obj_pos"]), fix=np.asarray(z["fixture_pos"]), md5=str(z["init_state_md5"]))
            n_rows, mode = int(z["n_rows"]), str(z["mode"])
        off.append(off[-1] + K)
        tw = twins[(r["task"], int(r["init"]))]
        rows.append(dict(uid=uid, key=r["key"], source=src, group=group, campaign=3 if group == "campaign" else 0,
                         task=r["task"], task_id=int(r["task_id"]), init=int(r["init"]), seed=int(r["seed"]),
                         success=int(bool(r["success"])), fail=int(not r["success"]), T_steps=T, n_calls=K, max_steps=ms,
                         group_id=RC.group_id(r["task"], r["init"]), exact_twin=int(tw["exact_twin"]), in_E=1,
                         end_reason=r.get("end_reason"), source_dir=str(camp.relative_to(RC.RUN)), n_rows=n_rows,
                         mode=mode))
    assert not bad_calls, bad_calls[:5]
    import pandas as pd

    df = pd.DataFrame(rows, columns=["uid", "key", "source", "group", "campaign", "task", "task_id", "init", "seed",
                                     "success", "fail", "T_steps", "n_calls", "max_steps", "group_id", "exact_twin",
                                     "in_E", "end_reason", "source_dir", "n_rows", "mode"])
    assert df.uid.is_unique
    df.to_csv(OUT / "episodes.csv.tmp", index=False)
    os.replace(OUT / "episodes.csv.tmp", OUT / "episodes.csv")
    tmp = OUT / "calls.tmp.npz"
    np.savez(tmp, keys=np.array([str(k) for k in df.uid], dtype=str), off=np.array(off, np.int64),
             **{k: (np.concatenate(v) if v else np.zeros(0)) for k, v in arrs.items()})
    os.replace(tmp, OUT / "calls.npz")
    checks["calls"] = dict(episodes=len(df), n_calls_eq_ceil_T_over_5=True, failures_100_calls=True,
                           calls_total=int(off[-1]))
    # (3) scene vs SmolVLA campaign-1 seed 0 (rep_dataset.py cache)
    sm = {}
    for r in c1:
        if int(r["seed"]) == 0:
            sm[(r["task"], int(r["init"]))] = RC.CACHE / "c1" / (AC.stem(r) + ".npz")
    bad = Counter()
    mobj = 0.0
    nobj_diff = 0
    for row in df.itertuples():
        p = sm[(row.task, row.init)]
        with np.load(p, allow_pickle=False) as z:
            md5, fix, obj = str(z["init_state_md5"]), np.asarray(z["fixture_pos"]), np.asarray(z["init_obj_pos"], np.float64)
        e = extra[row.uid]
        if e["md5"] != md5:
            bad["init_state_md5"] += 1
        if e["fix"].shape != fix.shape or float(np.abs(e["fix"] - fix).max(initial=0)) > 0:
            bad["fixture_pos"] += 1
        d = float(np.abs(e["obj"].astype(np.float64) - obj).max(initial=0)) if e["obj"].shape == obj.shape else np.inf
        mobj = max(mobj, d)
        nobj_diff += d > 0
    checks["scene_vs_smolvla_c1_seed0"] = dict(episodes=len(df), mismatches=dict(bad), passed=not bad,
                                               obj_pos_after_first_step_max_diff_m=mobj,
                                               episodes_with_obj_pos_after_first_step_diff=int(nobj_diff))
    assert not bad, bad
    # replicate structure
    cells = df.groupby(["group", "task", "init"]).size()
    checks["replicates_per_cell"] = {g: dict(sorted(Counter(cells[g].tolist()).items())) for g in sorted(set(df.group))}
    checks["row_layout_per_source"] = {s: dict(Counter(f"{m}/{n} rows" for m, n in zip(df[df.source == s]["mode"], df[df.source == s].n_rows)))
                                       for s in sorted(set(df.source))}
    main = df[df.group == "campaign"]
    dup = main.key.value_counts()
    checks["main_group_keys_finished_more_than_once"] = int((dup > 1).sum())
    ck = PI0 / "campaign3b" / "crashed_keys.txt"
    if ck.exists():
        crashed_keys = [x.strip() for x in ck.read_text().splitlines() if x.strip()]
        checks["campaign3b_crashed_keys"] = dict(listed=len(crashed_keys),
                                                 rerun_finished=int(sum(k in set(main[main.source != "c3b"].key) for k in crashed_keys)))
    else:
        checks["campaign3b_crashed_keys"] = "crashed_keys.txt not present"
    RC.atomic_write_text(OUT / "dataset_checks.json", json.dumps(checks, indent=1, default=str))
    print(json.dumps(checks, indent=1, default=str))
    print(f"[{time.strftime('%H:%M:%S')}] pi0 dataset: {len(df)} episodes, {off[-1]} calls; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
