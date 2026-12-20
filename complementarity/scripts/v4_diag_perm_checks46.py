"""V4 diagnostics, track B (POST HOC, EXPLORATORY): checks of plan section 4.6 over ALL label-permutation replicates
r = 0..50, as an addition to the checks of v4_diag_perm_eval.py --final (permutations/checks.json) and of
v4_diag_perm_run.py labelcheck (permutations/label_checks.json, pool_by_true_outcome.csv).
Specification: docs/plan/PLAN_1223_V4_DIAG.md section 4.6. Written after the V4 results were seen and after the single
evaluation of the replicates; it computes no AUROC, no pair value and no test-pair number, and changes no V4 reading
(G(Hybrid), I and Delta7 stay 'not judged').

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_perm_checks46.py

What it checks (reads the stored meta and per-call scores of the model files; nothing is retrained):
 (i)  for every (r, fold, seed): the 16 models of the four conditions (Hybrid / lambda = 0 x M4 / M7) and the four
      grid configurations carry one y_fit_sha, and it equals V4.y_fit_sha of the labels that the label function
      (v4_diag_perm_run.perm_labels, recomputed here) gives for (r, fold, seed);
 (ii) the label vectors of r = 0..50 differ: number of distinct vectors per (fold, seed), smallest Hamming distance
      between two replicates and to the true labels (fit rows = train + validation); failure counts per part and
      task equal those of the true labels; test labels NaN;
 (iv) model selection reads only the permuted validation labels: on a sample (one (fold, seed) per replicate, drawn
      with a fixed seed; all 16 models of that key) the validation BCE is recomputed from the stored per-call scores
      'percall' (sigmoid, scored with the best-epoch weights) of the validation episodes, calls t < L, with the
      permuted fit labels and, for comparison, with the true labels; it is compared with meta 'val_loss' (the value
      used for early stopping and selection), and the configuration with the smallest recomputed value is compared
      with the configuration chosen by comp.v4_diag.select.
 (iii) is not recomputed here: the pair-pool composition by true outcome for r = 0..50 is in
      permutations/pool_by_true_outcome.csv (v4_diag_perm_run.py labelcheck); this script only re-counts, per fold
      and part, the episodes that the real-episode filters (in_E, n_calls >= 25) exclude, which do not depend on r.
Output: $COMP_WORK/out/final_1223_v4/diagnostics/permutations/checks_46.json
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v4_diag_perm_run as PR  # noqa: E402  (label function of the replicates; not modified)

from comp import rq3_data as RD, rq3_train as RT, v4_diag as VD, v4_train as V4  # noqa: E402

STATUS = ("post hoc exploratory diagnostic (docs/plan/PLAN_1223_V4_DIAG.md section 4.6), after the V4 results and "
          "after the single evaluation of the replicates; no AUROC or test-pair number is computed here; no V4 "
          "reading changes (G(Hybrid), I, Delta7 stay not judged)")
N_REP = 50
SAMPLE_SEED = 20261221
C = VD.C


def work() -> Path:
    return RD.work_dir()


def models_dir(r: int) -> Path:
    return work() / "v4" / "e1" / "models" if r == 0 else work() / "v4" / "diag" / "perm" / f"r{r:02d}" / "models"


def git_head() -> str:
    try:
        return subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def val_bce_from_percall(pc: np.ndarray, y: np.ndarray, idx: np.ndarray, L: np.ndarray) -> tuple:
    """Mean BCE over the calls t < L of the episodes idx (as rq3_train.eval_loss: sum over masked calls / number of
    masked calls), from stored sigmoid scores. Returns (value, number of probabilities equal to 0 or 1)."""
    p = pc[idx, :C].astype(np.float64)
    mask = np.arange(C)[None, :] < np.minimum(L[idx], C)[:, None]
    assert np.isfinite(p[mask]).all(), "a masked call has no finite score"
    pm = p[mask]
    n01 = int(((pm <= 0) | (pm >= 1)).sum())
    pm = np.clip(pm, 1e-12, 1 - 1e-12)
    yy = np.broadcast_to(y[idx][:, None], p.shape)[mask]
    loss = -(yy * np.log(pm) + (1 - yy) * np.log1p(-pm))
    return float(loss.sum() / mask.sum()), n01


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/diagnostics")
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out or work() / "out" / "final_1223_v4" / "diagnostics") / "permutations"
    out.mkdir(parents=True, exist_ok=True)
    d = RD.load_dataset()
    reps = list(range(0, N_REP + 1))
    cfgs = RT.probe_configs("lstm")
    res = dict(status=STATUS, commit=git_head(), time_taipei=time.strftime("%Y-%m-%d %H:%M:%S"), reps=[0, N_REP],
               i_y_fit_sha={}, ii_labels={}, iii_real_episode_filters={}, iv_selection={})
    rng = np.random.default_rng(SAMPLE_SEED)
    sample = {r: (int(rng.integers(RD.N_FOLDS)), int(rng.integers(3))) for r in reps}
    res["iv_selection"]["sample_rule"] = (f"one (fold, seed) per replicate r = 0..{N_REP}, drawn with "
                                          f"np.random.default_rng({SAMPLE_SEED}) (fold then seed, r in order); all 16 "
                                          "models of that key (2 arms x 2 groups x 4 configurations)")
    i_bad, i_n = [], 0
    sel_rows = []
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        y_true = RD.fit_labels(d, sp)
        fit = np.concatenate([sp.train, sp.val])
        # (iii) real-episode filters (label-free; the same in every replicate)
        filt = {}
        for part, idx in (("train", sp.train), ("val", sp.val)):
            yt = y_true[idx]
            ex = (d.in_E[idx] != 1) | (d.n_calls[idx] < V4.POOL_MIN_CALLS)
            filt[part] = dict(n=int(len(idx)), excluded_true_fail=int((ex & (yt == 1)).sum()),
                              excluded_true_succ=int((ex & (yt == 0)).sum()),
                              n_calls_lt25_true_fail=int(((d.n_calls[idx] < V4.POOL_MIN_CALLS) & (yt == 1)).sum()),
                              n_calls_lt25_true_succ=int(((d.n_calls[idx] < V4.POOL_MIN_CALLS) & (yt == 0)).sum()))
        res["iii_real_episode_filters"][f"f{f}"] = filt
        for s in (0, 1, 2):
            Y = {}
            ok_counts, ok_nan = True, True
            for r in reps:
                y = PR.perm_labels(d, sp, r, s)
                Y[r] = y
                ok_nan &= bool(np.isnan(y[sp.test]).all())
                for part in (sp.train, sp.val):
                    for t in range(d.n_tasks):
                        m = part[d.task_id[part] == t]
                        ok_counts &= int(y[m].sum()) == int(y_true[m].sum())
                want = V4.y_fit_sha(y)
                # (i) meta of the 16 models of (r, f, s)
                shas = set()
                for arm in PR.ARMS:
                    for g in PR.GROUPS:
                        for cfg in cfgs:
                            m = RT.read_meta(models_dir(r) / f"{VD.model_id(arm, 'perm', g, f, s, cfg)}.npz")
                            shas.add(m["y_fit_sha"])
                            i_n += 1
                if shas != {want}:
                    i_bad.append(dict(r=r, fold=f, seed=s, meta=sorted(shas), label_function=want))
            M = np.stack([Y[r][fit] for r in reps]).astype(np.int8)
            n_distinct = len({row.tobytes() for row in M})
            ham = (M[:, None, :] != M[None, :, :]).sum(-1)
            iu = np.triu_indices(len(reps), 1)
            to_true = (M != y_true[fit].astype(np.int8)[None, :]).sum(-1)
            res["ii_labels"][f"f{f}-s{s}"] = dict(
                n_fit_rows=int(len(fit)), n_label_vectors=len(reps), n_distinct=n_distinct,
                min_hamming_between_replicates=int(ham[iu].min()), median_hamming_between_replicates=float(
                    np.median(ham[iu])), min_hamming_to_true=int(to_true.min()), max_hamming_to_true=int(to_true.max()),
                fail_counts_per_part_task_unchanged=bool(ok_counts), test_labels_nan=bool(ok_nan))
            # (iv) selection on the sampled keys
            for r in reps:
                if sample[r] != (f, s):
                    continue
                y = Y[r]
                for arm in PR.ARMS:
                    for g in PR.GROUPS:
                        rec = {}
                        for cfg in cfgs:
                            p = models_dir(r) / f"{VD.model_id(arm, 'perm', g, f, s, cfg)}.npz"
                            with np.load(p, allow_pickle=False) as z:
                                m = json.loads(str(z["meta"]))
                                pc = z["percall"]
                            vp, n01p = val_bce_from_percall(pc, y, sp.val, d.L)
                            vt, _ = val_bce_from_percall(pc, y_true, sp.val, d.L)
                            rec[cfg] = dict(meta_val_loss=float(m["val_loss"]), recomputed_perm=vp,
                                            recomputed_true=vt, n_prob_0_or_1=n01p)
                        chosen = VD.select(models_dir(r), arm, "perm", g, f, s)["cfg"]
                        arg_perm = min(cfgs, key=lambda c: (rec[c]["recomputed_perm"], c))
                        arg_true = min(cfgs, key=lambda c: (rec[c]["recomputed_true"], c))
                        sel_rows.append(dict(
                            r=r, fold=f, seed=s, arm=arm, group=g, chosen=chosen, argmin_recomputed_perm=arg_perm,
                            argmin_recomputed_true=arg_true,
                            max_abs_diff_perm=max(abs(v["meta_val_loss"] - v["recomputed_perm"]) for v in rec.values()),
                            min_abs_diff_true=min(abs(v["meta_val_loss"] - v["recomputed_true"]) for v in rec.values()),
                            n_prob_0_or_1=sum(v["n_prob_0_or_1"] for v in rec.values()), grid=rec))
            print(f"f{f} s{s} done ({time.time() - t0:.0f} s)", flush=True)
    res["i_y_fit_sha"] = dict(n_meta_read=i_n, n_keys=len(reps) * RD.N_FOLDS * 3, n_keys_bad=len(i_bad),
                              bad=i_bad[:10], passed=not i_bad)
    lab = res["ii_labels"]
    res["ii_summary"] = dict(
        all_distinct=all(v["n_distinct"] == v["n_label_vectors"] for v in lab.values()),
        min_hamming_between_replicates=min(v["min_hamming_between_replicates"] for v in lab.values()),
        min_hamming_to_true=min(v["min_hamming_to_true"] for v in lab.values()),
        fail_counts_per_part_task_unchanged=all(v["fail_counts_per_part_task_unchanged"] for v in lab.values()),
        test_labels_nan=all(v["test_labels_nan"] for v in lab.values()))
    sv = res["iv_selection"]
    sv["n_keys"] = len(sel_rows)
    sv["n_models"] = 4 * len(sel_rows)
    sv["max_abs_diff_meta_val_loss_vs_recomputed_perm"] = max(x["max_abs_diff_perm"] for x in sel_rows)
    sv["min_abs_diff_meta_val_loss_vs_recomputed_true"] = min(x["min_abs_diff_true"] for x in sel_rows)
    sv["n_chosen_equal_argmin_recomputed_perm"] = sum(x["chosen"] == x["argmin_recomputed_perm"] for x in sel_rows)
    sv["n_chosen_equal_argmin_recomputed_true"] = sum(x["chosen"] == x["argmin_recomputed_true"] for x in sel_rows)
    sv["n_prob_0_or_1"] = sum(x["n_prob_0_or_1"] for x in sel_rows)
    sv["rows"] = sel_rows
    sv["note"] = ("percall is float32 sigmoid of the best-epoch model; meta val_loss is the float64 mean BCE from "
                  "logits on the same calls, so small differences are rounding; the true-label value is shown only "
                  "to see that val_loss is not computed with the true labels")
    res["passed"] = bool(res["i_y_fit_sha"]["passed"] and res["ii_summary"]["all_distinct"]
                         and res["ii_summary"]["fail_counts_per_part_task_unchanged"]
                         and res["ii_summary"]["test_labels_nan"]
                         and sv["n_chosen_equal_argmin_recomputed_perm"] == sv["n_keys"]
                         and sv["max_abs_diff_meta_val_loss_vs_recomputed_perm"] < 1e-5)
    res["seconds"] = round(time.time() - t0, 1)
    (out / "checks_46.json").write_text(VD.dumps(res))
    print(json.dumps({k: v for k, v in VD.to_jsonable(res).items() if k not in ("ii_labels", "iv_selection")},
                     indent=1))
    print("selection:", json.dumps({k: v for k, v in VD.to_jsonable(sv).items() if k != "rows"}, indent=1))
    print("passed", res["passed"])


if __name__ == "__main__":
    main()
