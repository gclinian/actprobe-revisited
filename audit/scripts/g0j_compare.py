"""[exp-G0J] Compare GPU-1 re-runs with the GPU-0 originals, job by job.
For every job of logs/gpu0_rerun/<group>/jobs.jsonl whose re-run is complete: are all saved score arrays
bit-identical (np.array_equal on every array of every score file)? If not: max |score difference| and the job's
metric before / after (the per-run metric saved by the training script: cv/audit/rl 'auc_official_testfold_q25' or
'auc', HS 'best_val_auc' + test q25 paper AUROC recomputed, Table-1 per-run AUC, expB best_val_auc). Also compares
model weights (max |dw|) and the selected epoch.
Writes results/gpu0_rerun/jobs_effect_<group>.csv (merged into jobs_effect.csv by --merge).
Usage: CUDA_VISIBLE_DEVICES="" python scripts/g0j_compare.py J2 [J1 ...]  |  --merge
"""
import csv
import glob
import json
import os
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402
import torch  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
OUTD = RUN / "results/gpu0_rerun"
FIELDS = ["group", "job", "original", "rerun", "rerun_complete", "scores_bit_identical", "n_score_arrays",
          "max_abs_score_diff", "weights_max_abs_diff", "metric_name", "metric_before", "metric_after", "metric_diff",
          "epoch_before", "epoch_after", "note"]


def npz_arrays(path):
    z = np.load(path, allow_pickle=False)
    return {k: z[k] for k in z.files}


def cmp_npz(fa, fb):
    """(identical, n_arrays, max_abs_diff, note)"""
    A, B = npz_arrays(fa), npz_arrays(fb)
    if sorted(A) != sorted(B):
        return False, len(A), float("nan"), f"different keys in {Path(fa).name}"
    ident, mx = True, 0.0
    for k in A:
        a, b = A[k], B[k]
        if a.shape != b.shape or a.dtype != b.dtype:
            return False, len(A), float("nan"), f"shape/dtype differs for {k}"
        if not np.array_equal(a, b, equal_nan=a.dtype.kind in "fc"):   # strings (expB keys): plain equality
            ident = False
            if a.dtype.kind not in "fciu":
                mx = float("nan")
            elif a.dtype.kind in "fc" or a.dtype.kind in "iu":
                mx = max(mx, float(np.nanmax(np.abs(a.astype(np.float64) - b.astype(np.float64)))))
    return ident, len(A), mx, ""


def cmp_weights(fa, fb):
    A = torch.load(fa, map_location="cpu", weights_only=False)
    B = torch.load(fb, map_location="cpu", weights_only=False)

    def sd(x):
        if isinstance(x, dict):
            for k in ("model_state_dict", "state_dict", "model"):
                if k in x and isinstance(x[k], dict):
                    return x[k]
            if all(torch.is_tensor(v) for v in x.values()):
                return x
        return None
    a, b = sd(A), sd(B)
    if a is None or b is None or sorted(a) != sorted(b):
        return float("nan")
    return max(float((a[k].double() - b[k].double()).abs().max()) if a[k].numel() else 0.0 for k in a)


def files_cmp(da, db, pattern):
    fa = sorted(glob.glob(str(Path(da) / pattern), recursive=True))
    rel = [os.path.relpath(f, da) for f in fa]
    ident, n, mx, notes = True, 0, 0.0, []
    for r in rel:
        fb = Path(db) / r
        if not fb.exists():
            return False, n, float("nan"), f"missing {r} in re-run"
        i, k, m, note = cmp_npz(Path(da) / r, fb)
        ident &= i
        n += k
        mx = max(mx, m) if m == m else float("nan")
        if note:
            notes.append(note)
    if not rel:
        return False, 0, float("nan"), f"no {pattern} in original"
    return ident, n, mx, "; ".join(notes)


def wcmp(da, db, pattern="**/model.pt"):
    m = 0.0
    for fa in glob.glob(str(Path(da) / pattern), recursive=True):
        fb = Path(db) / os.path.relpath(fa, da)
        if not fb.exists():
            return float("nan")
        m = max(m, cmp_weights(fa, fb))
    return m


def jload(p):
    return json.loads(Path(p).read_text())


def row_cv_like(j, metric="auc_official_testfold_q25", epoch="selected_epoch", scorefiles="*scores.npz"):
    da, db = RUN / j["orig"], RUN / j["out"]
    done = (RUN / j["done"]).exists()
    r = dict(group=j["group"], job=j["id"], original=j["orig"], rerun=j["out"], rerun_complete=done)
    if not done:
        return r
    ident, n, mx, note = files_cmp(da, db, scorefiles)
    ra, rb = jload(da / "result.json"), jload(db / "result.json")
    r.update(scores_bit_identical=ident, n_score_arrays=n, max_abs_score_diff=mx, weights_max_abs_diff=wcmp(da, db),
             metric_name=metric, metric_before=ra.get(metric), metric_after=rb.get(metric),
             epoch_before=ra.get(epoch), epoch_after=rb.get(epoch), note=note)
    if isinstance(r["metric_before"], (int, float)) and isinstance(r["metric_after"], (int, float)):
        r["metric_diff"] = r["metric_after"] - r["metric_before"]
    return r


def row_hs(j):
    r = row_cv_like(j, metric="best_val_auc", epoch="best_epoch", scorefiles="*.npz")
    return r


def row_t1(j):
    da, db = RUN / j["orig"], RUN / j["out"]
    done = (RUN / j["done"]).exists()
    r = dict(group=j["group"], job=j["id"], original=j["orig"], rerun=j["out"], rerun_complete=done)
    if not done:
        return r
    ident, n, mx, note = files_cmp(da, db, "**/predictions.npz")
    b = j["id"].split("/")[1].rsplit("_", 1)[0]
    aa, ab = [], []
    ea, eb = [], []
    for run in sorted(glob.glob(str(da / b / "*_run_*"))):
        rn = os.path.basename(run)
        x, y = jload(Path(run) / "result.json"), jload(db / b / rn / "result.json")
        key = next((k for k in ("auc", "test_auc", "auroc", "roc_auc") if k in x), None)
        aa.append(x.get(key) if key else None)
        ab.append(y.get(key) if key else None)
        ea.append(x.get("selected_epoch", x.get("best_epoch")))
        eb.append(y.get("selected_epoch", y.get("best_epoch")))
    r.update(scores_bit_identical=ident, n_score_arrays=n, max_abs_score_diff=mx, weights_max_abs_diff=wcmp(da, db),
             metric_name="per-run test AUROC (run_1/2/3)", metric_before=json.dumps(aa), metric_after=json.dumps(ab),
             epoch_before=json.dumps(ea), epoch_after=json.dumps(eb), note=note)
    try:
        r["metric_diff"] = max(abs(p - q) for p, q in zip(aa, ab))
    except TypeError:
        pass
    return r


def rows_expB(jobs):
    """J4: embedding (bit-identity of the 87 vectors) and the 90 trainings (test_scores.npz)."""
    out = []
    emb = [j for j in jobs if j["id"] == "expB_embed"][0]
    done = (RUN / emb["done"]).exists()
    r = dict(group="J4", job="expB_embed", original=emb["orig"], rerun=emb["done"], rerun_complete=done)
    if done:
        import pickle
        A = pickle.load(open(RUN / emb["orig"], "rb"))
        B = pickle.load(open(RUN / emb["done"], "rb"))
        same_keys = sorted(A) == sorted(B)
        mx = max(float(np.abs(np.asarray(A[k], np.float64) - np.asarray(B[k], np.float64)).max()) for k in A) if same_keys else float("nan")
        va, vb = jload(RUN / "results/expB/embedding_validation.json"), jload(RUN / emb["out"] / "embedding_validation.json")
        r.update(scores_bit_identical=same_keys and all(np.array_equal(A[k], B[k]) for k in A), n_score_arrays=len(A),
                 max_abs_score_diff=mx, metric_name="validation cos mean (pi0_libero, hf_doc)",
                 metric_before=va["pi0_libero"]["hf_doc"]["mean"], metric_after=vb["pi0_libero"]["hf_doc"]["mean"],
                 note=f"chosen {va['chosen']} -> {vb['chosen']}; device {va['device']} -> {vb['device']}")
        r["metric_diff"] = r["metric_after"] - r["metric_before"]
    out.append(r)
    for da in sorted(glob.glob(str(RUN / "results/expB/train/*/fold*"))):
        rel = os.path.relpath(da, RUN / "results/expB/train")
        db = RUN / "results/gpu0_rerun/jobs/J4/train" / rel
        done = (db / "summary.json").exists()
        r = dict(group="J4", job=rel, original=os.path.relpath(da, RUN), rerun=os.path.relpath(db, RUN), rerun_complete=done)
        if done:
            ident, n, mx, note = files_cmp(da, db, "*.npz")
            sa, sb = jload(Path(da) / "summary.json"), jload(db / "summary.json")
            r.update(scores_bit_identical=ident, n_score_arrays=n, max_abs_score_diff=mx, weights_max_abs_diff=wcmp(da, db),
                     metric_name="best_val_auc", metric_before=sa.get("best_val_auc"), metric_after=sb.get("best_val_auc"),
                     epoch_before=sa.get("selected_epoch"), epoch_after=sb.get("selected_epoch"), note=note)
            if r["metric_before"] is not None and r["metric_after"] is not None:
                r["metric_diff"] = r["metric_after"] - r["metric_before"]
        out.append(r)
    return out


def jobs_of(g):
    return [json.loads(l) for l in open(RUN / "logs/gpu0_rerun" / g / "jobs.jsonl")]


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


if sys.argv[1:] == ["--merge"]:
    rows = []
    for g in ["J2", "J1", "J5", "J4", "J3", "J6"]:
        p = OUTD / f"jobs_effect_{g}.csv"
        if p.exists():
            rows += list(csv.DictReader(open(p)))
    write(OUTD / "jobs_effect.csv", rows)
    print(len(rows), "rows -> results/gpu0_rerun/jobs_effect.csv")
    import subprocess   # also refresh the summary (results/gpu0_rerun/jobs_effect.md)
    subprocess.run([sys.executable, "-B", str(RUN / "scripts/g0j_effect_md.py")], check=False)
    sys.exit(0)
for g in sys.argv[1:]:
    if g == "J4":
        rows = rows_expB(jobs_of("J4"))
    else:
        f = dict(J1=row_cv_like, J2=row_cv_like, J6=row_cv_like, J5=row_hs, J3=row_t1)[g]
        if g == "J6":
            rows = [row_cv_like(j, metric="test_official_q25_sigmoid_f", epoch="selected_epoch", scorefiles="*.npz")
                    for j in jobs_of(g)]
        elif g == "J1":
            rows = [row_cv_like(j, metric="auc_taskmax_q25", epoch="selected_epoch", scorefiles="*scores.npz") for j in jobs_of(g)]
        else:
            rows = [f(j) for j in jobs_of(g)]
    write(OUTD / f"jobs_effect_{g}.csv", rows)
    comp = [r for r in rows if r.get("rerun_complete")]
    nid = sum(bool(r.get("scores_bit_identical")) for r in comp)
    print(f"{g}: {len(rows)} jobs, {len(comp)} re-run complete, bit-identical {nid}, different {len(comp) - nid}")
