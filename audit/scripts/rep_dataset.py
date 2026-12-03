"""[exp-A] Step 0: LIBERO-10 episode table + per-call training-free detector features for BOTH campaigns.

  python scripts/rep_dataset.py [--workers 4]        (analysis env: source env.sh)

Per finished LIBERO-10 episode (campaign 1: seeds 0, 1; campaign 2: seeds 2-5; only records in episodes.jsonl):
per-call raw features in real action units (field chunks_env) computed with scripts/ownaudit_extra.py:feats (the
exact code behind results/own/audit/dataset/audit_calls.npz, i.e. behind the twin statistics of ownaudit_twins.py):
  tce_k, samp_var_k, stac_energy_k (per call, energy distance), stac_multi_k, acm_k, instr_gap_k.
Detectors used downstream: tce, stac_single = cumsum tce, stac_energy = cumsum stac_energy_k, samp_var,
samp_var_cum = cumsum samp_var.
Cache (incremental): results/rep/feat_cache/c<campaign>/<stem>.npz.
Outputs: results/rep/episodes.csv, results/rep/calls.npz (keys, off, per-call arrays), results/rep/dataset_checks.json.
Assertions: (1) campaign 1: every LIBERO-10 episode's tce / samp_var / stac_energy / stac_multi / acm / instr_gap equal
the existing audit arrays bit for bit (max |diff| = 0); (2) campaign 1 vs results/own/types_v2/features.npz (F-types
code, float64 chunks) within 1e-3 relative; (3) campaign 2 vs campaign-1 seed 0 of the same (task, init): identical
init-state md5, first-step object positions and fixture positions (counted; reported, asserted); (4) n_calls equals
the record, failures have the step limit's number of calls.
"""
from __future__ import annotations

import argparse
import hashlib
import json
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
import ownaudit_extra as OX  # noqa: E402  (feats(); importing has no side effects)

FEATS = ["tce", "samp_var", "stac_energy", "stac_multi", "acm", "instr_gap"]
VERSION = 1


def cache_path(camp, rec):
    return RC.CACHE / f"c{camp}" / (AC.stem(rec) + ".npz")


def one(args):
    camp, rec = args
    out = cache_path(camp, rec)
    try:
        with np.load(RC.CAMP[camp] / rec["file"], allow_pickle=False) as z:
            f = OX.feats(np.asarray(z["chunks_env"]))
            arr = {k: f[k] for k in FEATS}
            arr["init_obj_pos"] = np.asarray(z["obj_pos_f32"][0], np.float32)
            arr["fixture_pos"] = np.asarray(z["fixture_pos"], np.float64)
            sa = np.asarray(z["sim_state_after_init"], np.float64)
            arr["init_state_md5"] = np.array(hashlib.md5(np.round(sa[1:], 8).tobytes()).hexdigest())
            arr["n_calls"] = np.array(len(z["call_t"]))
            arr["T"] = np.array(len(z["action"]))
            arr["max_steps"] = np.array(json.loads(str(z["meta_json"]))["max_steps"])
            arr["version"] = np.array(VERSION)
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
    a = ap.parse_args()
    t0 = time.time()
    RC.OUT.mkdir(parents=True, exist_ok=True)
    twins = RC.twin_table()
    recs = []
    status = {}
    for camp in (1, 2):
        ok, crashed = AC.read_records(RC.CAMP[camp])
        ok = [r for r in ok if r["bench"] == RC.BENCH]
        status[camp] = dict(finished=len(ok), crashed_or_unfinished_records=len([r for r in crashed if r.get("bench") == RC.BENCH]),
                            per_seed=dict(sorted(Counter(int(r["seed"]) for r in ok).items())))
        recs += [(camp, r) for r in ok]
    todo = [(c, r) for c, r in recs if not cache_path(c, r).exists()]
    print(f"[{time.strftime('%H:%M:%S')}] {len(recs)} finished LIBERO-10 episodes ({status}), {len(todo)} to compute",
          flush=True)
    errs = []
    if todo:
        with Pool(max(1, min(4, a.workers))) as pool:
            for key, err in pool.imap_unordered(one, todo, chunksize=8):
                if err:
                    errs.append((key, err))
    assert not errs, errs[:5]
    # ---------------------------------------------------------------- table + per-call arrays
    recs.sort(key=lambda x: (x[1]["task"], int(x[1]["init"]), int(x[1]["seed"])))
    rows, arrs, off = [], {k: [] for k in FEATS}, [0]
    extra = {}
    for camp, r in recs:
        with np.load(cache_path(camp, r), allow_pickle=False) as z:
            K = int(z["n_calls"])
            assert K == int(r["n_calls"]) == len(z["tce"]), (r["key"], K, r["n_calls"])
            for k in FEATS:
                arrs[k].append(np.asarray(z[k], np.float64))
            extra[r["key"]] = dict(obj=np.asarray(z["init_obj_pos"]), fix=np.asarray(z["fixture_pos"]),
                                   md5=str(z["init_state_md5"]))
            T, ms = int(z["T"]), int(z["max_steps"])
        off.append(off[-1] + K)
        tw = twins[(r["task"], int(r["init"]))]
        rows.append(dict(key=r["key"], campaign=camp, task=r["task"], task_id=int(r["task_id"]), init=int(r["init"]),
                         seed=int(r["seed"]), success=int(bool(r["success"])), fail=int(not r["success"]), T_steps=T,
                         n_calls=K, max_steps=ms, group=RC.group_id(r["task"], r["init"]),
                         exact_twin=int(tw["exact_twin"]), in_E=int(RC.in_E(int(r["seed"]), tw["exact_twin"])),
                         fixture_disp_max_m=tw["fixture_disp_max_m"]))
    import pandas as pd

    df = pd.DataFrame(rows)
    lim = {}
    for t, g in df.groupby("task"):
        lf = set(g.loc[g.fail == 1, "n_calls"])
        assert len(lf) <= 1, (t, lf)
        lim[t] = int(g.n_calls.max())
        if lf:
            assert lf == {lim[t]}, (t, lf, lim[t])
    assert set(df.max_steps) == {500}, set(df.max_steps)
    df.to_csv(RC.OUT / "episodes.csv.tmp", index=False)
    os.replace(RC.OUT / "episodes.csv.tmp", RC.OUT / "episodes.csv")
    tmp = RC.OUT / "calls.tmp.npz"
    np.savez(tmp, keys=np.array([str(k) for k in df.key], dtype=str), off=np.array(off, np.int64),
             **{k: np.concatenate(v) for k, v in arrs.items()})
    os.replace(tmp, RC.OUT / "calls.npz")
    # ---------------------------------------------------------------- checks
    checks = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), status={f"campaign{c}": s for c, s in status.items()},
                  n_episodes=len(df), n_calls_limit=sorted(set(lim.values())))
    # (1) campaign 1 vs audit arrays (bit-identical)
    sys.path.insert(0, str(RC.RUN / "scripts"))
    import ownaudit_common as O

    tab = O.load_eps_table()
    cz = np.load(O.DS / "audit_calls.npz", allow_pickle=False)
    aoff = cz["call_off"]
    pos = {r["audit_id"]: i for i, r in enumerate(tab)}
    zoff = dict(zip(df.key, zip(off[:-1], off[1:])))
    c1 = df[df.campaign == 1]
    mx = {k: 0.0 for k in FEATS}
    n_cmp = 0
    allc = {k: np.concatenate(arrs[k]) for k in FEATS}
    for key in c1.key:
        i = pos[key]
        lo, hi = int(aoff[i]), int(aoff[i + 1])
        mlo, mhi = zoff[key]
        assert hi - lo == mhi - mlo, key
        n_cmp += 1
        for k in FEATS:
            d = float(np.max(np.abs(allc[k][mlo:mhi] - cz[f"{k}_e"][lo:hi].astype(np.float64)))) if hi > lo else 0.0
            mx[k] = max(mx[k], d)
    assert all(v == 0.0 for v in mx.values()), mx
    checks["c1_vs_audit_calls"] = dict(episodes_compared=n_cmp, max_abs_diff=mx, passed=True,
                                       note="all campaign-1 LIBERO-10 episodes (not only a sample), bit-identical")
    # (2) campaign 1 vs F-types features (float64 code path)
    tz = np.load(RC.RUN / "results/own/types_v2/features.npz", allow_pickle=False)
    tpos = {str(k): i for i, k in enumerate(tz["keys"])}
    toff = tz["off"]
    rel = {"tce": 0.0, "samp_var": 0.0, "stac_energy": 0.0}
    nm = {"tce": "tce", "samp_var": "samp_var", "stac_energy": "stac_energy_inst"}
    for key in c1.key:
        i = tpos[key]
        lo, hi = int(toff[i]), int(toff[i + 1])
        mlo, mhi = zoff[key]
        for k in rel:
            t_ = tz[nm[k]][lo:hi]
            d = float(np.max(np.abs(allc[k][mlo:mhi] - t_) / (np.abs(t_) + 1e-6)))
            rel[k] = max(rel[k], d)
    assert all(v < 1e-3 for v in rel.values()), rel
    checks["c1_vs_types_v2_features"] = dict(episodes_compared=len(c1), max_rel_diff=rel, tol=1e-3, passed=True)
    # (3) campaign 2 scene identity vs campaign-1 seed 0
    s0 = {(r.task, r.init): r.key for r in df[(df.campaign == 1) & (df.seed == 0)].itertuples()}
    c2 = df[df.campaign == 2]
    bad = Counter()
    mobj = mfix = 0.0
    for r in c2.itertuples():
        a, b = extra[r.key], extra[s0[(r.task, r.init)]]
        if a["md5"] != b["md5"]:
            bad["init_state_md5"] += 1
        if a["obj"].shape != b["obj"].shape or float(np.abs(a["obj"].astype(np.float64) - b["obj"]).max(initial=0)) > 0:
            bad["init_obj_pos"] += 1
        if a["fix"].shape != b["fix"].shape or float(np.abs(a["fix"] - b["fix"]).max(initial=0)) > 0:
            bad["fixture_pos"] += 1
        if a["obj"].shape == b["obj"].shape:
            mobj = max(mobj, float(np.abs(a["obj"].astype(np.float64) - b["obj"]).max(initial=0)))
        if a["fix"].shape == b["fix"].shape:
            mfix = max(mfix, float(np.abs(a["fix"] - b["fix"]).max(initial=0)))
    checks["c2_vs_c1_seed0_scene"] = dict(episodes_compared=len(c2), mismatches=dict(bad), max_obj_diff=mobj,
                                          max_fixture_diff=mfix, passed=not bad)
    assert not bad, bad
    RC.atomic_write_text(RC.OUT / "dataset_checks.json", json.dumps(checks, indent=1))
    print(json.dumps(checks, indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] dataset: {len(df)} episodes, {off[-1]} calls; {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
