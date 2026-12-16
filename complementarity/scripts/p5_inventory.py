"""X3 inventory (addendum C): can the core RQ3 comparison be replicated on the second policy, pi0.5 on LIBERO-10?

  source complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/p5_inventory.py [--workers 8]

Reads ONLY data/pi05_nominal/campaign6_valid (the 1,500 finished pi0.5 episodes of parts 1-3) and, for the scene
comparison, the SmolVLA episode files listed by comp.render.l10_episodes() (campaign1_valid / campaign2_valid). Nothing
is written outside $COMP_WORK/out/08_second_policy. CPU only; trains nothing.

Outputs ($COMP_WORK/out/08_second_policy/):
  inventory.json          episodes, scenes, replicates, outcomes, fields, cutoff alignment, pair counts, folds
  pi05_episodes.csv       one row per episode (key, task_id, init, seed, success, T, n_calls, scene hashes)
  pi05_cells.csv          one row per scene (replicates, failures, identical-scene flags)
  pairs_by_task.csv       valid same-scene pairs per task and cutoff (pi0.5 and the SmolVLA reference)
  pairs_by_fold.csv       pi0.5 pairs per proposed test fold (SmolVLA scene folds carried over)
(The field list of the episode files is in docs/experiments/08_second_policy/inventory.md, read with numpy directly.)

Cutoff alignment: SmolVLA replans every 10 env steps (call_t = 0, 10, 20, ...), pi0.5 every 5 (call_t = 0, 5, ...).
  * main ("budget") alignment, as in the task: SmolVLA cutoff c covers 10 c env steps -> pi0.5 c' = 10 c / 5 = 2 c
    (c = 13 -> 26, c = 25 -> 50).
  * sensitivity ("last observation") alignment: the scoring call of SmolVLA cutoff c is at step 10 (c - 1); the pi0.5
    call at the same step is index 2 (c - 1), so c' = 2 c - 1 (c = 13 -> 25, c = 25 -> 49).
A pair is valid at cutoff c' when the successful episode is still running there: n_calls >= c' (same rule as
comp.pairs.build_pairs; for pi0.5 n_calls = ceil(T / 5)).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import zlib
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

AUDIT = Path(os.environ["ACTPROBE_AUDIT_ROOT"])
PI05_DIR = AUDIT / "data/pi05_nominal/campaign6_valid"
OUT = Path(os.environ["COMP_WORK"]) / "out/08_second_policy"
REPLAN_PI05, REPLAN_SMOL = 5, 10
SMOL_CUTOFFS = (13, 25)


def md5(a) -> str:
    return hashlib.md5(np.ascontiguousarray(a).tobytes()).hexdigest()


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in open(p) if l.strip()]


def xml_norm_hash(xml: bytes) -> str:
    """md5 of the model XML without the content_type attribute of <mesh> elements (the only difference seen between
    replicates of one scene: written by MuJoCo on a re-used environment; no physical meaning)."""
    return hashlib.md5(re.sub(rb' content_type="[^"]*"', b"", xml)).hexdigest()


def load_one(rec: dict) -> dict:
    path = PI05_DIR / rec["file"]
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z["meta_json"]))
        ct = np.asarray(z["call_t"])
        ch = np.asarray(z["chunks_env"])
        act = np.asarray(z["action"])
        cs = np.asarray(z["call_state"])
        ss = np.asarray(z["sim_state"])
        T, n = len(act), len(ct)
        # executed row 0 of the chunk vs the recorded per-step actions (rq3_build_dataset convention)
        dmax = 0.0
        for i in range(n):
            lo, hi = int(ct[i]), (int(ct[i + 1]) if i + 1 < n else T)
            dmax = max(dmax, float(np.abs(ch[i, 0, :hi - lo].astype(np.float64) - act[lo:hi].astype(np.float64)).max()))
        xml = zlib.decompress(np.asarray(z["model_xml_zlib"]).tobytes())
        # proprioception at call i equals the per-step eef / grip of step call_t - 1 (SmolVLA: exact, pilot.md)
        eef, grip = np.asarray(z["eef"]), np.asarray(z["grip"])
        idx = np.maximum(ct[1:] - 1, 0)
        p_eef = float(np.abs(eef[idx] - cs[1:, :3]).max()) if n > 1 else 0.0
        p_grip = float(np.abs(grip[idx] - cs[1:, 6:8]).max()) if n > 1 else 0.0
        row = dict(key=rec["key"], task=rec["task"], task_id=int(rec["task_id"]), init=int(rec["init"]),
                   seed=int(rec["seed"]), success=int(bool(rec["success"])), T_steps=T, n_calls=n,
                   n_calls_jsonl=int(rec["n_calls"]), T_jsonl=int(rec["T"]),
                   call_t_every5=bool(np.array_equal(ct, np.arange(n) * REPLAN_PI05)),
                   n_calls_ceil=bool(n == -(-T // REPLAN_PI05)),
                   chunks_shape=str(tuple(ch.shape)), call_state_shape=str(tuple(cs.shape)),
                   sim_state_shape=str(tuple(ss.shape)), action_shape=str(tuple(act.shape)),
                   row0_vs_action_maxdiff=dmax, prop_eef_vs_step_maxdiff=p_eef, prop_grip_vs_step_maxdiff=p_grip,
                   h_after_init=md5(np.asarray(z["sim_state_after_init"], np.float64)[1:]),
                   h_after_reset=md5(np.asarray(z["sim_state_after_reset"], np.float64)[1:]),
                   h_settled=md5(np.asarray(z["sim_state_settled"], np.float64)[1:]),
                   h_body=md5(np.concatenate([np.asarray(z["model_body_pos"]).ravel(), np.asarray(z["model_body_quat"]).ravel()])),
                   h_xml=hashlib.md5(xml).hexdigest(), h_xml_norm=xml_norm_hash(xml),
                   h_fixture=md5(np.asarray(z["fixture_pos"], np.float64)) if z["fixture_pos"].size else "none",
                   bddl=meta["bddl"], camera=int(meta["camera"]), settle=int(meta["settle_steps"]),
                   replan=int(meta["replan"]), policy=meta["policy"], max_steps=int(meta["max_steps"]),
                   end_reason=rec.get("end_reason"), gpu=str(rec.get("gpu")))
    return row


def load_smol(e: dict) -> dict:
    with np.load(e["path"], allow_pickle=False) as z:
        xml = zlib.decompress(np.asarray(z["model_xml_zlib"]).tobytes())
        return dict(key=e["key"], task_id=e["task_id"], init=e["init"], seed=e["seed"],
                    h_after_init=md5(np.asarray(z["sim_state_after_init"], np.float64)[1:]),
                    h_settled=md5(np.asarray(z["sim_state_settled"], np.float64)[1:]),
                    h_body=md5(np.concatenate([np.asarray(z["model_body_pos"]).ravel(), np.asarray(z["model_body_quat"]).ravel()])),
                    h_xml=hashlib.md5(xml).hexdigest(), h_xml_norm=xml_norm_hash(xml))


def pairs(df: pd.DataFrame, c: int) -> pd.DataFrame:
    """Valid same-scene pairs (failure x success of one scene, success still running: n_calls >= c)."""
    out = []
    for (t, i), g in df.groupby(["task_id", "init"]):
        f = g[g.fail == 1]
        s = g[(g.fail == 0) & (g.n_calls >= c)]
        for fk in f.key:
            for sk in s.key:
                out.append((t, i, fk, sk))
    return pd.DataFrame(out, columns=["task_id", "init", "f_key", "s_key"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    recs = read_jsonl(PI05_DIR / "episodes.jsonl")
    recs = [r for r in recs if r.get("bench") == "libero_10"]
    with Pool(min(8, a.workers)) as pool:
        rows = pool.map(load_one, recs, chunksize=8)
    df = pd.DataFrame(rows).sort_values(["task_id", "init", "seed"]).reset_index(drop=True)
    df["fail"] = 1 - df.success
    df.drop(columns=["task"]).to_csv(OUT / "pi05_episodes.csv", index=False)
    inv = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), source="data/pi05_nominal/campaign6_valid")

    # ---- 1. episodes, scenes, replicates, outcomes
    cells = []
    for (t, i), g in df.groupby(["task_id", "init"]):
        cells.append(dict(task_id=t, init=i, n_rep=len(g), seeds=",".join(map(str, sorted(g.seed))),
                          n_fail=int(g.fail.sum()), n_succ=int(g.success.sum()),
                          same_after_init=g.h_after_init.nunique() == 1, same_after_reset=g.h_after_reset.nunique() == 1,
                          same_settled=g.h_settled.nunique() == 1, same_body=g.h_body.nunique() == 1,
                          same_xml=g.h_xml.nunique() == 1, same_xml_norm=g.h_xml_norm.nunique() == 1, same_fixture=g.h_fixture.nunique() == 1))
    cells = pd.DataFrame(cells)
    cells["identical_scene"] = cells[["same_after_init", "same_settled", "same_body", "same_xml_norm", "same_fixture"]].all(axis=1)
    cells["both_outcomes"] = (cells.n_fail > 0) & (cells.n_succ > 0)
    cells.to_csv(OUT / "pi05_cells.csv", index=False)
    inv["episodes"] = dict(
        n=len(df), n_unique_keys=int(df.key.nunique()), n_tasks=int(df.task_id.nunique()), n_scenes=len(cells),
        seeds=dict(Counter(map(int, df.seed))), n_success=int(df.success.sum()), n_fail=int(df.fail.sum()),
        replicates_per_scene=dict(Counter(map(int, cells.n_rep))),
        scenes_identical_state_all_replicates=int(cells.identical_scene.sum()),
        scenes_same_after_reset=int(cells.same_after_reset.sum()),
        scenes_same_xml_raw=int(cells.same_xml.sum()), scenes_same_xml_without_content_type=int(cells.same_xml_norm.sum()),
        failures_per_scene=dict(sorted(Counter(map(int, cells.n_fail)).items())),
        scenes_with_both_outcomes=int(cells.both_outcomes.sum()),
        scenes_all_success=int((cells.n_fail == 0).sum()), scenes_all_fail=int((cells.n_succ == 0).sum()),
        T_success=dict(min=int(df[df.success == 1].T_steps.min()), median=float(df[df.success == 1].T_steps.median()),
                       max=int(df[df.success == 1].T_steps.max())),
        T_fail=dict(min=int(df[df.fail == 1].T_steps.min()), max=int(df[df.fail == 1].T_steps.max())),
        n_calls_fail=dict(Counter(map(int, df[df.fail == 1].n_calls))),
        end_reasons=dict(Counter(df.end_reason.astype(str))), gpus=dict(Counter(df.gpu)))
    inv["per_episode_checks"] = dict(
        policy_all_pi05=bool((df.policy == "pi05").all()), replan=sorted(set(map(int, df.replan))),
        settle=sorted(set(map(int, df.settle))), camera=sorted(set(map(int, df.camera))),
        call_t_every5=bool(df.call_t_every5.all()), n_calls_eq_ceil_T_over_5=bool(df.n_calls_ceil.all()),
        n_calls_eq_jsonl=bool((df.n_calls == df.n_calls_jsonl).all()), T_eq_jsonl=bool((df.T_steps == df.T_jsonl).all()),
        chunks_shapes=dict(Counter(s.split(",", 1)[1] for s in df.chunks_shape)),
        call_state_dim=sorted(set(s.split(",")[1].strip(" )") for s in df.call_state_shape)),
        sim_state_dims=dict(Counter(s.split(",")[1].strip(" )") for s in df.sim_state_shape)),
        row0_vs_action_maxdiff=float(df.row0_vs_action_maxdiff.max()),
        prop_eef_vs_step_maxdiff=float(df.prop_eef_vs_step_maxdiff.max()),
        prop_grip_vs_step_maxdiff=float(df.prop_grip_vs_step_maxdiff.max()))

    # ---- scenes vs SmolVLA (same 500 (task, init) cells?)
    from comp import render as R
    from comp import data as CD
    from comp import pairs as CP
    smol = R.l10_episodes()
    with Pool(min(8, a.workers)) as pool:
        srows = pool.map(load_smol, smol, chunksize=8)
    sm = pd.DataFrame(srows)
    se = CD.episodes().set_index("key")
    sm["in_E"] = [int(se.loc[k, "in_E"]) for k in sm.key]
    ref = sm[sm.seed == 0].set_index(["task_id", "init"])
    cmp = []
    for (t, i), g in df.groupby(["task_id", "init"]):
        r0 = ref.loc[(t, i)]
        eq = lambda col: bool((g[col] == r0[col]).all())  # noqa: E731
        cmp.append(dict(task_id=t, init=i, after_init=eq("h_after_init"), settled=eq("h_settled"),
                        body=eq("h_body"), xml=eq("h_xml"), xml_norm=eq("h_xml_norm")))
    cmp = pd.DataFrame(cmp)
    smE = all(g[g.in_E == 1].h_body.nunique() <= 1 for _, g in sm.groupby(["task_id", "init"]))
    smX = sum(g[g.in_E == 1].h_xml.nunique() > 1 for _, g in sm.groupby(["task_id", "init"]))
    smXn = sum(g[g.in_E == 1].h_xml_norm.nunique() > 1 for _, g in sm.groupby(["task_id", "init"]))
    inv["scenes_vs_smolvla_seed0"] = dict(
        n_scenes=len(cmp), same_after_init=int(cmp.after_init.sum()), same_settled=int(cmp.settled.sum()),
        same_body_pos_quat=int(cmp.body.sum()), same_model_xml=int(cmp.xml.sum()), same_model_xml_without_content_type=int(cmp.xml_norm.sum()),
        smolvla_E_episodes_share_body_pos_within_scene=bool(smE),
        smolvla_E_scenes_with_raw_xml_differences=int(smX), smolvla_E_scenes_with_xml_differences_without_content_type=int(smXn),
        smolvla_set_E_size=int(sm.in_E.sum()),
        smolvla_notE_seeds=dict(Counter(map(int, sm[sm.in_E == 0].seed))))

    # ---- 2. cutoff alignment and 3. pairs
    align = {}
    for c in SMOL_CUTOFFS:
        align[f"smolvla_c{c}"] = dict(env_steps_budget=REPLAN_SMOL * c, last_call_step=REPLAN_SMOL * (c - 1),
                                      pi05_c_budget=REPLAN_SMOL * c // REPLAN_PI05,
                                      pi05_c_last_obs=REPLAN_SMOL * (c - 1) // REPLAN_PI05 + 1)
    inv["cutoff_alignment"] = align
    fo = CD.folds()
    sm["fold"] = [int(fo[k].split("_")[1]) for k in sm.key]
    cell_fold = sm.groupby(["task_id", "init"]).fold.agg(lambda x: sorted(set(x)))
    inv["smolvla_folds_constant_within_scene"] = bool(all(len(v) == 1 for v in cell_fold))
    cf = {k: v[0] for k, v in cell_fold.items()}
    df["fold_proposed"] = [cf[(t, i)] for t, i in zip(df.task_id, df.init)]
    pi_cut = sorted({v for d in align.values() for v in (d["pi05_c_budget"], d["pi05_c_last_obs"])})
    tab, ftab, pc = [], [], {}
    for c in pi_cut:
        P = pairs(df, c)
        pc[c] = P
        P["fold"] = [cf[(t, i)] for t, i in zip(P.task_id, P.init)]
        inv.setdefault("pi05_pairs", {})[f"c{c}"] = dict(
            n_pairs=len(P), n_scenes=int(P.groupby(["task_id", "init"]).ngroups) if len(P) else 0,
            n_tasks=int(P.task_id.nunique()) if len(P) else 0,
            min_success_n_calls=c, env_steps=REPLAN_PI05 * c)
        for t in range(10):
            q = P[P.task_id == t]
            tab.append(dict(policy="pi05", cutoff=c, env_steps=REPLAN_PI05 * c, task_id=t, n_pairs=len(q),
                            n_scenes=int(q.groupby("init").ngroups) if len(q) else 0))
        for k in range(5):
            q = P[P.fold == k]
            ftab.append(dict(cutoff=c, fold=k, n_pairs=len(q),
                             n_scenes=int(q.groupby(["task_id", "init"]).ngroups) if len(q) else 0,
                             n_tasks=int(q.task_id.nunique()) if len(q) else 0))
    # pairs valid at both aligned cutoffs (common pairs, analogous to the 815 SmolVLA pairs)
    for c1, c2 in ((26, 50), (25, 49)):
        P = pc[c2]
        inv.setdefault("pi05_pairs_common", {})[f"c{c1}_and_c{c2}"] = dict(
            n_pairs=len(P), n_scenes=int(P.groupby(["task_id", "init"]).ngroups) if len(P) else 0)
    # SmolVLA reference (shared library)
    for c in SMOL_CUTOFFS:
        S = CP.build_pairs(c)
        inv.setdefault("smolvla_pairs_reference", {})[f"c{c}"] = dict(n_pairs=int(S.n_pairs), n_scenes=int(S.n_cells),
                                                                      n_tasks=int(S.n_tasks), env_steps=REPLAN_SMOL * c)
        gi_task = pd.Series(np.asarray(S.task))
        gi = pd.Series(np.asarray(S.gi))
        for tname in sorted(set(S.task)):
            m = (gi_task == tname).to_numpy()
            tab.append(dict(policy="smolvla", cutoff=c, env_steps=REPLAN_SMOL * c, task_id=-1, task=tname,
                            n_pairs=int(m.sum()), n_scenes=int(gi[m].nunique())))
    tasks_pi = df.drop_duplicates("task_id").set_index("task_id").task
    tabd = pd.DataFrame(tab)
    tabd.loc[tabd.policy == "pi05", "task"] = [tasks_pi[t] for t in tabd[tabd.policy == "pi05"].task_id]
    # map SmolVLA task names to the pi0.5 task ids
    name2id = {v: k for k, v in tasks_pi.items()}
    tabd.loc[tabd.policy == "smolvla", "task_id"] = [name2id.get(n, -1) for n in tabd[tabd.policy == "smolvla"].task]
    tabd.to_csv(OUT / "pairs_by_task.csv", index=False)
    pd.DataFrame(ftab).to_csv(OUT / "pairs_by_fold.csv", index=False)
    inv["proposed_folds"] = dict(rule="each pi0.5 scene (task, init) inherits the test fold of the same SmolVLA scene "
                                      "(comp.data.folds; scene-grouped, five folds)",
                                 episodes_per_fold=dict(Counter(map(int, df.fold_proposed))),
                                 scenes_per_fold=dict(Counter(int(cf[(t, i)]) for t, i in zip(cells.task_id, cells.init))))
    sm_tasks = dict(Counter(df.task_id))
    inv["episodes_per_task"] = {int(k): int(v) for k, v in sm_tasks.items()}
    inv["fails_per_task"] = {int(k): int(v) for k, v in df.groupby("task_id").fail.sum().items()}
    inv["scenes_both_outcomes_per_task"] = {int(k): int(v) for k, v in cells.groupby("task_id").both_outcomes.sum().items()}
    inv["seconds"] = round(time.time() - t0, 1)
    json.dump(inv, open(OUT / "inventory.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(inv, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
