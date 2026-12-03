"""F-audit (lead, 10:00): per-suite evaluation of the all40-TRAINED probes -> virtual settings "all40@<suite>".

all40 fold k is the union of the suites' fold k (train / val / test parts united; ownaudit_folds.py), so the all40
folds restricted to one suite are exactly that suite's folds (asserted here). For every finished all40 probe run
(current fold md5) the TEST scores are restricted to the suite's episodes and written to
results/own/audit/runs/all40@<suite>/<fold>/<det>/seed<S>/ (pairs are then formed inside one test fold and one suite;
cohort T_g = that suite's step limit, as for the suite setting). The VALIDATION scores are kept unrestricted (all
40 tasks), so the alarm threshold of these rows is the all40 model's global conformal threshold. result.json is a
copy plus `derived_from` and `auc_official_testfold_q25` recomputed on the restricted test fold (pooled AUROC,
test-fold T_g, = core.score on the subset). Deterministic detectors of a virtual setting = the suite setting's own
(results/own/audit/baselines/all40@<suite> -> symlink to baselines/<suite>). Rows of these settings are labelled
"all40-trained, evaluated on <suite>".
Called at the start of ownaudit_metrics.py (idempotent; rebuilds all virtual settings).
"""
import json
import math
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

PROBES = ["full", "feat_only", "lang_only", "feat_lang", "safe_mlp", "safe_lstm"]


def vname(suite):
    return f"all40@{suite}"


def build():
    sets = O.settings()
    if "all40" not in sets:
        return []
    suites = [s for s in sets if s != "all40"]
    out = []
    for s in suites:
        v = vname(s)
        for d in [O.FOLDS / v, O.AUD / "runs" / v]:
            if d.exists():
                shutil.rmtree(d)
        bl = O.AUD / "baselines" / v
        if bl.is_symlink() or bl.exists():
            bl.unlink() if bl.is_symlink() else shutil.rmtree(bl)
        (O.FOLDS / v).mkdir(parents=True)
        meta_s = O.read_meta(s)
        ids_s = set(meta_s["episodes"])
        for f in O.fold_names(s):
            fa = O.read_fold("all40", f)
            fs = O.read_fold(s, f)
            for g in ["train", "val", "test"]:
                assert [i for i in fa[g] if i in ids_s] == fs[g], (s, f, g)
            (O.FOLDS / v / f"{f}.json").write_text((O.FOLDS / s / f"{f}.json").read_text())
        # cohort_T_g of ALL 40 tasks (each task keeps its own suite's limit): the unrestricted validation scores
        # (all40 global alarm threshold) contain episodes of other suites (bug found 13:41: KeyError in alarms)
        tg_all = O.read_meta("all40")["cohort_T_g"]
        assert all(tg_all[t] == meta_s["cohort_T_g"][t] for t in meta_s["cohort_T_g"])
        meta = dict(meta_s, setting=v, virtual=True, trained_on="all40", evaluated_on=s, cohort_T_g=tg_all)
        (O.FOLDS / v / "folds_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
        bl.symlink_to(Path(s))
        n_runs = 0
        for f in O.fold_names(s):
            md5_a = O.sha_file(O.FOLDS / "all40" / f"{f}.json")
            md5_v = O.sha_file(O.FOLDS / v / f"{f}.json")
            test_ids = O.read_fold(s, f)["test"]
            for det in PROBES:
                for rp in sorted((O.AUD / "runs" / "all40" / f / det).glob("seed*/result.json")):
                    res = json.loads(rp.read_text())
                    if res.get("fold_md5") != md5_a:
                        continue
                    src = rp.parent
                    eps = json.loads((src / "episodes.json").read_text())
                    z = np.load(src / "scores.npz")
                    keep = [j for j, e in enumerate(eps) if e["audit_id"] in ids_s]
                    assert [eps[j]["audit_id"] for j in keep] == test_ids, (s, f, det)
                    dst = O.AUD / "runs" / v / f / det / src.name
                    dst.mkdir(parents=True)
                    sc = [z[f"episode_{j}"] for j in keep]
                    np.savez_compressed(dst / "scores.npz", **{f"episode_{k}": x for k, x in enumerate(sc)})
                    (dst / "episodes.json").write_text(json.dumps([eps[j] for j in keep], indent=1) + "\n")
                    for fn in ["val_scores.npz", "val_episodes.json"]:
                        if (src / fn).exists():
                            shutil.copyfile(src / fn, dst / fn)
                    sub = [eps[j] for j in keep]
                    tmax = {}
                    for e in sub:
                        tmax[e["task_id"]] = max(tmax.get(e["task_id"], 0), e["length"])
                    vals = [float(x[:min(e["length"], math.ceil(.25 * tmax[e["task_id"]]))].max()) for x, e in zip(sc, sub)]
                    y = [e["label"] for e in sub]
                    auc = float(roc_auc_score(y, vals) * 100) if len(set(y)) == 2 else float("nan")
                    res2 = dict(res, setting=v, fold_md5=md5_v, derived_from=str(src.relative_to(O.RUN)),
                                auc_official_testfold_q25=auc, auc_official_testfold_q25_note=(
                                    "recomputed on the suite's test episodes of the all40 model"),
                                auc_official_all40_testfold_q25=res.get("auc_official_testfold_q25"))
                    (dst / "result.json").write_text(json.dumps(res2, indent=1) + "\n")
                    n_runs += 1
        out.append(dict(setting=v, suite=s, n_runs=n_runs))
    (O.FOLDS / "virtual.json").write_text(json.dumps(dict(virtual=out, doc=__doc__), indent=1) + "\n")
    return out


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
