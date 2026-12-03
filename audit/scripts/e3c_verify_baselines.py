"""[exp-E3c] Step 1 check of the retrained baselines (group J7) as scripts/e3_eval.py loads them. BLIND by default:
prints counts, id / label / length agreement and only the absolute difference between the official test-fold AUROC
recomputed from the loaded scores and the run's own result.json (auc_official_testfold_q25); the values themselves are
written to results/method_own/eval/e3c_baseline_check.json and printed only with --show (after the test run).

  source env.sh; nice -n 15 python -B scripts/e3c_verify_baselines.py [--show]

Labels and lengths come from the campaign-1 valid records (gpu == '1' asserted by method_own.valid), not from the
feature store. The official metric = the released code's q-AUC (taskmax window, q = .25) on one fold's test set,
= e3_eval.official_pooled on the all40 cell of that fold.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402
import e3_eval as EV  # noqa: E402
from method_own import valid as VD  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--show", action="store_true")
a = ap.parse_args()

folds = EV.build_folds()
recs = {r["uid"]: r for r in VD.records(1)}
eps = {u: dict(task=r["task"], label=int(not r["success"]), length=int(r["n_calls"])) for u, r in recs.items()}
out = dict(counts={}, checks=[], official={})
lines = []
n_bad = 0
maxdiff = 0.0
for nm, det in EV.BASE.items():
    for f, fx in folds.items():
        for s in EV.SEEDS:
            p = EV.RUNS / "all40" / f / det / f"seed{s}"
            res = json.loads((p / "result.json").read_text())
            md5 = hashlib.md5((RUN / "results/own/audit/folds/all40" / f"{f}.json").read_bytes()).hexdigest()
            row = dict(det=det, fold=f, seed=s)
            for split, pre in (("test", ""), ("val", "val_")):
                ep = json.loads((p / f"{pre}episodes.json").read_text())
                z = np.load(p / f"{pre}scores.npz")
                ids = [e["audit_id"] for e in ep]
                row[f"n_{split}"] = len(ids)
                row[f"{split}_ids_equal_fold"] = sorted(ids) == fx[split]
                row[f"{split}_labels_lengths_equal"] = all(e["label"] == eps[e["audit_id"]]["label"] and
                                                          e["length"] == eps[e["audit_id"]]["length"] and
                                                          e["task_id"] == eps[e["audit_id"]]["task"] for e in ep)
                row[f"{split}_score_len_equal"] = all(len(z[f"episode_{j}"]) == e["length"] for j, e in enumerate(ep))
                row[f"{split}_scores_finite"] = all(np.isfinite(z[f"episode_{j}"]).all() for j in range(len(ep)))
            row["fold_md5_equal"] = res.get("fold_md5") == md5
            row["result_counts"] = res.get("counts")
            row["device"] = res.get("device")
            ok = all(v for k, v in row.items() if k.endswith(("_equal_fold", "_lengths_equal", "_len_equal", "_finite", "md5_equal")))
            n_bad += not ok
            out["checks"].append(row)
            out["counts"].setdefault(det, {}).setdefault(f, {})[f"seed{s}"] = (row["n_test"], row["n_val"])
    # official metric from e3_eval's own loader (base_scores) vs result.json, every fold and seed
    bs = EV.base_scores(det, folds)
    if det != "full":
        # SAFE runs store no test metric; their best_val_auc = sklearn roc_auc of the full-episode max of the selected
        # model's validation scores (repo train_safe_*.py); validation data, so the values are printed
        from sklearn.metrics import roc_auc_score
        for f, fx in folds.items():
            for s in EV.SEEDS:
                res = json.loads((EV.RUNS / "all40" / f / det / f"seed{s}" / "result.json").read_text())
                ids = fx["val"]
                v = 100 * roc_auc_score([eps[i]["label"] for i in ids], [float(np.max(bs[f][i][f"s{s}"])) for i in ids])
                r = 100 * res["best_val_auc"]
                d = abs(v - r)
                out["official"].setdefault(det, {}).setdefault(f, {})[f"seed{s}"] = dict(val_recomputed=v, best_val_auc=r, absdiff=d)
                lines.append(f"{det:10s} {f:9s} seed{s}: VALIDATION full-episode AUROC recomputed {v:.4f} vs result.json "
                             f"best_val_auc {r:.4f}: |diff| {d:.2e} {'MATCH (4 dp)' if d < 5e-5 else 'MISMATCH'}")
        continue
    for f, fx in folds.items():
        for s in EV.SEEDS:
            res = json.loads((EV.RUNS / "all40" / f / det / f"seed{s}" / "result.json").read_text())
            ids = fx["test"]
            v = EV.official_pooled([([bs[f][i][f"s{s}"] for i in ids], [eps[i] for i in ids])])
            r = res["auc_official_testfold_q25"]
            d = abs(v - 100 * r) if r <= 1.0 else abs(v - r)
            maxdiff = max(maxdiff, d) if np.isfinite(d) else maxdiff
            out["official"].setdefault(det, {}).setdefault(f, {})[f"seed{s}"] = dict(recomputed=v, result_json=r, absdiff=d)
            lines.append(f"{det:10s} {f:9s} seed{s}: |recomputed - result.json| = {d:.2e} {'MATCH (4 dp)' if d < 5e-5 else 'MISMATCH'}"
                         + (f"   recomputed {v:.4f}, result.json {r}" if a.show else ""))
# replicate cache (results/rep_probes, rebuilt): structure, coverage of the replicate set e3_eval uses, and the
# campaign-1 replicates' scores against the J7 stored test scores of the same fold model (max |diff| only)
rep_lines = []
if EV.rep_ok_marker():
    recs2 = {r["uid"]: r for r in VD.records(2)}
    allrec = {**recs, **recs2}
    seen = [f for f in folds if f.startswith("seen")]
    test_scene = {f"{recs[i]['task']}|init{recs[i]['init']}": f for f in seen for i in folds[f]["test"]}
    for nm in EV.BASE:
        z = np.load(EV.REP_DIR[0] / EV.REP_CACHE[nm], allow_pickle=False)
        keys = [str(k) for k in z["keys"]]
        fl = [str(x) for x in z["fold"]]
        unknown = [k for k in keys if k not in allrec]
        wrong_fold = [k for k, f in zip(keys, fl) if k in allrec and
                      test_scene.get(f"{allrec[k]['task']}|init{allrec[k]['init']}") != f]
        c2_l10 = [u for u, r in recs2.items() if r["bench"] == "libero_10"]
        c1_l10_test = [u for f in seen for u in folds[f]["test"] if recs[u]["bench"] == "libero_10"]
        missing_c2 = sorted(set(c2_l10) - set(keys))
        missing_c1 = sorted(set(c1_l10_test) - set(keys))
        R = EV.rep_probe_scores(nm, folds, "s0")
        bs = EV.base_scores(EV.BASE[nm], {f: folds[f] for f in seen})
        dmax = 0.0
        nc = 0
        for f in seen:
            for u, v in R.get(f, {}).items():
                if u in bs[f]:
                    x0 = bs[f][u]["s0"]
                    if len(x0) == len(v):
                        dmax = max(dmax, float(np.max(np.abs(x0 - v))))
                        nc += 1
                    else:
                        dmax = float("inf")
        out.setdefault("replicate_cache", {})[nm] = dict(file=EV.REP_CACHE[nm], n_keys=len(keys), unknown=len(unknown),
                                                         wrong_fold=len(wrong_fold), missing_c2_l10=len(missing_c2),
                                                         missing_c1_l10_test=len(missing_c1),
                                                         c1_vs_j7_seed0_max_absdiff=dmax, c1_compared=nc)
        rep_lines.append(f"  {nm:10s} {EV.REP_CACHE[nm]}: {len(keys)} keys, not in valid sets {len(unknown)}, fold != model of the "
                         f"scene's test part {len(wrong_fold)}, LIBERO-10 c2 missing {len(missing_c2)} of {len(c2_l10)}, "
                         f"LIBERO-10 c1 test missing {len(missing_c1)} of {len(c1_l10_test)}; seed-0 c1 scores vs J7 stored "
                         f"test scores: {nc} episodes, max |diff| {dmax:.1e}")
else:
    rep_lines.append("  results/rep_probes not rebuilt: not checked")
OUTF = RUN / "results/method_own/eval/e3c_baseline_check.json"
OUTF.parent.mkdir(parents=True, exist_ok=True)
OUTF.write_text(json.dumps(out, indent=1))
print("Counts (test, val) per detector / fold / seed:")
for det, d in out["counts"].items():
    print(f"  {det}: " + "; ".join(f"{f} " + " ".join(f"{k}={v[0]}/{v[1]}" for k, v in x.items()) for f, x in d.items()))
print(f"runs with a failed structural check (ids = fold, labels/lengths/task = valid records, score lengths, finite, fold md5): {n_bad} of {len(out['checks'])}")
print("\n".join(lines))
print(f"max |recomputed official AUROC - result.json| over {len(lines)} runs: {maxdiff:.2e} (points x 100)")
print("Replicate cache (results/rep_probes/cache):")
print("\n".join(rep_lines))
print(f"values written to {OUTF}" + ("" if a.show else " (not printed: blind until the test run)"))
