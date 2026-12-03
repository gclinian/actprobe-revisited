"""F-audit A4/A6 metrics = experiment C's metric code (scripts/cv_metrics.py: bench_rows, summarize; imported, not
edited) on the F-audit detectors via ownaudit_lib.install(). Definitions unchanged (within-fold pairs, pair-count
aggregation over folds, cohort-T_g windows, atrisk subset, probe tie snapping, seeds 0/1/2 + 'ens').
Windows: q005..q100, k005/k010/k020 (fixed calls), first_call, official_q25.
Sanity: (a) task-constant detectors (task_prior, step_index, lang_only) must give RUN = 0.5 exactly;
        (b) window scores permuted within (fold, task): RUN should be ~0.5 (200 permutations; same code as C's
        shuffle_check, with our detector names).
Usage: python -B scripts/ownaudit_metrics.py [--workers 4]
Out: results/own/audit/metrics_long.csv, metrics_summary.csv, sanity.md, sanity.json
"""
import argparse
import csv
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402
import ownaudit_lib  # noqa: E402
import ownaudit_virtual  # noqa: E402

ownaudit_virtual.build()     # all40-trained probes evaluated per suite (virtual settings all40@<suite>)
L = ownaudit_lib.install()
import cv_metrics as M  # noqa: E402
import numpy as np  # noqa: E402

SCOL = ["benchmark", "protocol", "detector", "window", "subset", "pooling", "value", "seed0", "seed1", "seed2",
        "mean", "sd", "ens", "n_seeds", "n_fail", "n_succ", "n_pairs", "n_within_pairs", "n_tasks_within",
        "n_task_folds_within", "complete"]


def shuffle_check(b, n_perm=200, seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for prot in L.PROTOCOLS:
        for det, s in [("full", 0), ("full", "ens"), ("stac_single", None), ("safe_mlp", "ens")]:
            fl = L.folds(b, prot)
            if not all(L.available(b, f, det, s) for f in fl):
                continue
            data = []
            for f in fl:
                sc, eps = L.load_scores(b, f, det, s if s is not None else "det")
                cut, raw = L.cut_for(eps, "q025", b)
                v = L.window_scores(sc, cut)
                v = L.snap(v) if det in L.PROBES else v
                lens = np.array([e["length"] for e in eps])
                m = lens >= raw
                data.append((v[m], np.array([e["label"] for e in eps])[m], np.array([e["task_id"] for e in eps])[m]))
            vals = []
            for _ in range(n_perm):
                U = P = 0.
                for v, y, t in data:
                    vp = v.copy()
                    for g in np.unique(t):
                        idx = np.where(t == g)[0]
                        vp[idx] = vp[rng.permutation(idx)]
                    st = L.fold_stats(vp, vp, y, t)
                    U += st["u_within"]
                    P += st["p_within"]
                vals.append(U / P if P else float("nan"))
            out[f"{prot}/{det}/seed{s if s is not None else 'det'}"] = (float(np.mean(vals)), float(np.std(vals)), n_perm)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--n-perm", type=int, default=200)
    a = ap.parse_args()
    BS = L.BENCHMARKS
    stale = []
    for b in BS:
        for f in O.fold_names(b):
            md5 = O.sha_file(O.FOLDS / b / f"{f}.json")
            for p in (O.AUD / "runs" / b / f).glob("*/seed*/result.json"):
                if json.loads(p.read_text()).get("fold_md5") != md5:
                    stale.append(str(p))
    if stale:
        raise SystemExit(f"{len(stale)} probe runs were trained on an older fold file, e.g. {stale[:3]}; "
                         "rerun scripts/ownaudit_launch.py first")
    with Pool(min(a.workers, 4, len(BS))) as pool:
        res = pool.map(M.bench_rows, BS)
        shuf = pool.starmap(shuffle_check, [(b, a.n_perm) for b in BS])
    rows = [r for x in res for r in x[0]]
    checks = [c for x in res for c in x[1]]
    missing = [m for x in res for m in x[2]]
    with (O.AUD / "metrics_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summ = M.summarize(rows)
    with (O.AUD / "metrics_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SCOL, extrasaction="ignore")
        w.writeheader()
        w.writerows(summ)
    sanity(summ, checks, missing, dict(zip(BS, shuf)))
    print(f"rows={len(rows)} summary={len(summ)} official-score checks={len(checks)} missing={len(missing)}")


def sanity(summ, checks, missing, shuf):
    S = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r for r in summ}
    expected_missing = [m for m in missing if "/unseen/init_knn/" in m]
    tsp = O.AUD / "train_settings.json"
    trained = set(json.loads(tsp.read_text())["train"]) if tsp.exists() else set(L.BENCHMARKS)
    untrained = [m for m in missing if m not in expected_missing and m.split("/")[0] not in trained
                 and "@" not in m.split("/")[0] and m.split("/")[2] in L.PROBES]
    other_missing = [m for m in missing if m not in expected_missing and m not in untrained]
    lines = ["# F-audit sanity checks", "",
             f"Official score() agreement: per-fold pooled `official_q25`/all AUROC of `full` equals result.json "
             f"(core.score) for {len(checks)} (fold, seed) runs (|diff| < 1e-8).", "",
             f"init_knn is seen-only by design ({len(expected_missing)} unseen sets absent).",
             f"Probes are trained only for {sorted(trained)} (lead's queue trim); {len(untrained)} probe/seed sets of "
             "the other real settings are absent by that decision (their probe rows = the all40-trained probes under "
             "all40@<suite>).", "",
             f"Other incomplete detector/seed sets: {len(other_missing)}."]
    if other_missing:
        lines += [f"**Incomplete detector/seed sets: {len(other_missing)}**", ""] + [f"- {m}" for m in other_missing[:60]]
    out = dict(a=[], b={})
    lines += ["", "## (a) RUN (within / atrisk / q=0.25) must be 0.5 exactly for task-constant detectors", "",
              "| setting | protocol | detector | seed0 | seed1 | seed2 | ens | det value | pass |",
              "|---|---|---|---|---|---|---|---|---|"]
    allpass = True
    for b in L.BENCHMARKS:
        for prot in L.PROTOCOLS:
            for d in ["task_prior", "step_index", "lang_only"]:
                r = S.get((b, prot, d, "q025", "atrisk", "within"))
                if r is None:
                    continue
                vals = [r.get(k) for k in ["seed0", "seed1", "seed2", "ens", "value"]]
                fv = [v for v in vals if v is not None and not (isinstance(v, float) and math.isnan(v))]
                ok = all(abs(v - 0.5) < 1e-12 for v in fv)
                allpass &= ok
                out["a"].append(dict(setting=b, protocol=prot, detector=d, values=fv, pass_=ok))
                lines.append(f"| {b} | {prot} | {d} | " + " | ".join(
                    "" if (v is None or (isinstance(v, float) and math.isnan(v))) else f"{v:.6f}" for v in vals)
                    + f" | {'PASS' if ok else 'FAIL'} |")
    lines += ["", f"(a) overall: {'PASS' if allpass else 'FAIL'}", "",
              "## (b) Window scores permuted within (fold, task): RUN should be ~0.5", "",
              "| setting | protocol/detector/seed | mean RUN over permutations | sd | n_perm |", "|---|---|---|---|---|"]
    for b, d in shuf.items():
        for k, (m, s, n) in d.items():
            out["b"][f"{b}/{k}"] = (m, s, n)
            lines.append(f"| {b} | {k} | {m:.4f} | {s:.4f} | {n} |")
    (O.AUD / "sanity.md").write_text("\n".join(lines) + "\n")
    (O.AUD / "sanity.json").write_text(json.dumps(out, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
