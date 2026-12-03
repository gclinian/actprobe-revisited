"""[exp-an] Cross-policy transfer: detectors trained on SRC applied to EVERY episode of DST (all DST episodes = test).

Usage: python scripts/wm_an_transfer.py SRC DST [--workers 8]
  SRC = a feature-set tag with protocol-B results (its 15 seen-fold models of each of actprobe, tce_only, acm_only,
        feat_time: 5 folds x model seeds 0-2), or `pi0_bundled` = the paper's shipped checkpoints
        artifacts/table1/pi0_libero/allseen_run_{1,2,3}.pt (actprobe only; the paper's detector unchanged).
  DST = a feature-set tag (complete, both outcome classes).
Inference: official ActProbeNet + _table1_core.loader / predict (input masks of the variant applied after z-scoring,
as in training). Two input normalisations:
  src : the source model's own norm_mean / norm_std (zero-shot),
  dst : lib.splits.fit_norm over ALL DST episodes (label-free adaptation).
Metrics on DST:
  auroc q = 0.25 / 0.5 / 1.0 : lib_shared q_auc(mode="taskmax") over all DST episodes (window from DST task maxima);
  same-task AUROC q = 0.25   : sum U / sum pairs within DST tasks (scores snapped at 1e-6);
  zero-shot threshold        : the source run's own alpha = 0.15 threshold (f1_at_alpha tau on its SRC fold =
                               fcp_tau of SRC validation successes' window maxima; for pi0_bundled computed on the
                               released partition); F1 / balanced accuracy from the DST q = 0.25 window max >= tau,
                               T-det / detection rate from detection_metrics on DST, + physical earliness;
  DST-half threshold         : 20 repetitions; the DST (task, init) groups are split at random in two halves; tau =
                               fcp_tau(alpha = 0.15) of the window maxima of the SUCCESSES of half 1; evaluated on all
                               failures + the successes of half 2; mean over the 20 repetitions.
Reference values for DST: lookup table and STAC-Single (protocol-B seen pair-pooled, cross-validated), STAC-Single on
all DST episodes, and DST's own in-domain ActProbe (protocol-B seen pair-pooled).
NOTE: the model's clock input is call index / 100, so policies with different s see different physical time per
call; s of SRC and DST are written in every row.
Out: results/an/transfer/<SRC>__<DST>.csv (one row per source model x normalisation), and the transfer table in
     results/an/summary_transfer.md (rebuilt from all csv files in results/an/transfer/).
"""
import argparse
import json
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DETS = ["actprobe", "tce_only", "acm_only", "feat_time"]
N_REP = 20
_W = {}


def source_models(src):
    out = []
    if src == "pi0_bundled":
        for r in [1, 2, 3]:
            out.append(dict(src=src, model=f"run_{r}", detector="actprobe",
                            ckpt=str(C.REPO / f"artifacts/table1/pi0_libero/allseen_run_{r}.pt"),
                            partition=str(C.REPO / f"artifacts/table1/partitions/pi0_libero/allseen_run_{r}.json")))
        return out
    m = pd.read_csv(C.RES / src / "metrics.csv", dtype={"seed": str, "fold": str})
    m = m[(m.protocol == "B") & (m.kind == "seen") & (m.metric == "tau_a015")]
    for det in DETS:
        for k in range(5):
            for s in [0, 1, 2]:
                d = C.PRED / src / "B" / "seen" / f"fold{k}" / det / f"seed{s}"
                tau = m[(m.fold == f"fold{k}") & (m.seed == str(s)) & (m.detector == det)].value
                assert len(tau) == 1, (src, k, s, det)
                out.append(dict(src=src, model=f"fold{k}/seed{s}", detector=det, ckpt=str(d / "model.pt"),
                                tau_src=float(tau.iloc[0])))
    return out


def rate_correlation(src, dst):
    """Spearman / Pearson over the ten tasks between the source policy's per-task failure rate (pi0_bundled /
    pi0_released: the released pi0 cohort; otherwise the source set itself) and the target's."""
    from scipy.stats import pearsonr, spearmanr
    from wm_an.dataset import load_cohort
    stag = "pi0_released" if src in ("pi0_bundled", "pi0_released") else src

    def rates(t):
        d = {}
        for e in load_cohort(t):
            n, f = d.get(e["task_id"], (0, 0))
            d[e["task_id"]] = (n + 1, f + e["label"])
        return {k: f / n for k, (n, f) in d.items()}
    rs, rd = rates(stag), rates(dst)
    ks = sorted(set(rs) & set(rd))
    a, b = np.array([rs[k] for k in ks]), np.array([rd[k] for k in ks])
    ok = len(ks) >= 3 and a.std() > 0 and b.std() > 0
    return dict(rate_n_tasks=len(ks), rate_spearman=float(spearmanr(a, b).statistic) if ok else np.nan,
                rate_pearson=float(pearsonr(a, b).statistic) if ok else np.nan)


def src_space(src):
    return "env7" if src == "pi0_bundled" else C.load_feature_meta(src).get("space", "env7")


def src_s(src):
    return 5 if src == "pi0_bundled" else int(C.load_feature_meta(src)["s"])


def init(dst, flush):
    from wm_an.train import init_worker
    init_worker(flush)
    from wm_an.dataset import embeddings, load_cohort
    _W["dst"] = load_cohort(dst)
    _W["emb"] = embeddings(dst)
    _W["dst_tag"] = dst


def scores_for(model, eps, mean, std, det, emb=None):
    """Official loader + predict; mask of variant `det` applied after z-scoring; `emb` overrides the instruction
    embeddings ({task_id: vector}, e.g. one vector for every task)."""
    from wm_an.train import patched_core
    core = patched_core(0)
    core.CachedDataset.keep = C.MASKS[det]
    pr = core.predict(model, core.loader(eps, emb or _W["emb"], mean, std, C.OFFICIAL_BENCH))
    for p in pr:   # float64 so that threshold comparisons are float64 everywhere (see wm_an_run.load_scores)
        p["scores"] = np.asarray(p["scores"], np.float64)
    return pr


def bundled_tau(model, mean, std, partition):
    """alpha = 0.15 threshold of a bundled checkpoint on its released partition (f1_at_alpha, taskmax)."""
    from wm_an.dataset import embeddings, load_cohort
    from lib_shared import metrics
    coh = {e["audit_id"]: e for e in load_cohort("pi0_released")}
    fx = json.loads(Path(partition).read_text())
    emb_save = _W["emb"]
    _W["emb"] = embeddings("pi0_released")
    te = scores_for(model, [coh[i] for i in fx["test"]], mean, std, "actprobe")
    va = scores_for(model, [coh[i] for i in fx["val"]], mean, std, "actprobe")
    _W["emb"] = emb_save
    return metrics.f1_at_alpha(te, va, mode="taskmax", alpha=C.ALPHA, q=0.25)["tau"]


def evaluate_tau(pr, tau, idx, phys, full=True):
    """At threshold tau on pr[idx]: success-only quantities always (share of successes with an alarm at any time over
    the whole episode = false_alarm_any, and inside the q = 0.25 DST window = false_alarm_window); with full=True also
    F1 / bal. acc. (window max >= tau), T-det (detection_metrics), earliness."""
    from sklearn.metrics import balanced_accuracy_score, f1_score
    from lib_shared import metrics
    from wm_an.metrics import phys_summary, physical
    sub = [pr[i] for i in idx]
    y = np.array([p["label"] for p in sub])
    w = np.array([p["_w25"] for p in sub])
    pred = (w >= tau).astype(int)
    dm = metrics.detection_metrics(sub, tau)
    succ = [e["det_step"] is not None for e in dm["per_ep"] if e["label"] == 0]
    out = dict(false_alarm_any=float(np.mean(succ)) if succ else np.nan,
               false_alarm_window=float(pred[y == 0].mean()) if (y == 0).any() else np.nan)
    if not full:
        return out
    P = physical([e["det_step"] for e in dm["per_ep"]], y, [p["task_id"] for p in sub],
                 dict(phys, length_env=[phys["length_env"][i] for i in idx]))
    ps = phys_summary(P, y == 1)
    out.update(f1=float(f1_score(y, pred) * 100) if (pred.sum() + y.sum()) else 0.0,
               balacc=float(balanced_accuracy_score(y, pred) * 100), tdet=float(dm["tdet"]),
               det_rate=float(dm["det_rate"]), fpr_window=float(pred[y == 0].mean() * 100),
               fail_alarm_window=float(pred[y == 1].mean()) if (y == 1).any() else np.nan,
               early_share=ps["share_fail_before_medsucc"], first_alarm_s=ps["first_alarm_s_mean"])
    return out


def halves(groups, y, rep):
    """Random half of the (task, init) groups (rep = seed): calibration successes / evaluation indices (all failures
    + successes of the other half)."""
    ug = np.unique(groups)
    rng = np.random.default_rng(rep)
    half = set(rng.permutation(ug)[: len(ug) // 2].tolist())
    in1 = np.array([g in half for g in groups])
    return np.flatnonzero(in1 & (y == 0)), np.flatnonzero((y == 1) | (~in1 & (y == 0)))


def run(job):
    import torch
    from lib import splits
    from lib.methods import actprobe
    from lib_shared import metrics
    from wm_an.metrics import fold_stats, snap
    eps = _W["dst"]
    ck = torch.load(job["ckpt"], map_location="cpu", weights_only=True)
    model = actprobe.ActProbeNet()
    model.load_state_dict(ck["model_state_dict"])
    model.eval()
    smean = np.array(ck["norm_mean"], np.float32)
    sstd = np.array(ck["norm_std"], np.float32)
    tau_src = job.get("tau_src")
    if tau_src is None:
        tau_src = bundled_tau(model, smean, sstd, job["partition"])
    dmean, dstd = splits.fit_norm(eps, key="raw")
    y = np.array([e["label"] for e in eps])
    tasks = np.array([e["task_id"] for e in eps])
    groups = np.array([e["group"] for e in eps])
    phys = job["phys"]
    full = job["full"]
    rows, detail = [], []
    for norm, (mu, sd) in [("src", (smean, sstd)), ("dst", (dmean, dstd))]:
        pr = scores_for(model, eps, mu, sd, job["detector"])
        for p, e in zip(pr, eps):
            assert p["length"] == e["length"] and p["label"] == e["label"]
        tm = {}
        for p in pr:
            tm[p["task_id"]] = max(tm.get(p["task_id"], 0), p["length"])
        for p in pr:
            p["_w25"] = metrics.quantile_max(p["scores"], p["length"],
                                             metrics.task_max_cutoff(tm[p["task_id"]], 0.25, p["length"]))
        r = dict(src=job["src"], dst=_W["dst_tag"], model=job["model"], detector=job["detector"], norm=norm,
                 s_src=job["s_src"], s_dst=phys["s"], n_dst=len(eps), n_fail_dst=int(y.sum()))
        w = np.array([p["_w25"] for p in pr])
        if full:
            for q in C.QS:
                r[f"auroc_q{int(round(q * 100)):03d}"] = 100 * metrics.q_auc(pr, mode="taskmax", q=q)
            st = fold_stats(w, snap(w), y, tasks)
            r["same_task_q025"] = 100 * st["u_within"] / st["p_within"]
        r["zs_tau"] = tau_src
        r.update({f"zs_{k}": v for k, v in evaluate_tau(pr, tau_src, np.arange(len(eps)), phys, full).items()})
        reps, det_dh = [], []
        if (y == 0).sum() >= 2:
            for rep in range(N_REP):
                cal, ev = halves(groups, y, rep)
                tau = metrics.fcp_tau(w[cal], C.ALPHA)
                reps.append(dict(tau=tau, **evaluate_tau(pr, tau, ev, phys, full)))
                det_dh.append([metrics.detect_step(p["scores"], tau, max_step=p["length"]) if p["label"] == 1 else None
                               for p in pr])
            R = pd.DataFrame(reps)
            for k in R.columns:
                r[f"dh_{k}"] = float(R[k].mean())
                r[f"dh_{k}_sd_reps"] = float(R[k].std(ddof=0))
        r["inputs"] = "full"
        rows.append(r)
        if job["detector"] == "actprobe":
            for j_, (p, e) in enumerate(zip(pr, eps)):
                d0 = metrics.detect_step(p["scores"], tau_src, max_step=p["length"])
                rec = dict(src=job["src"], model=job["model"], norm=norm, audit_id=e["audit_id"], key=e["key"],
                           task_id=e["task_id"], init=e["init"], label=int(e["label"]), length=int(e["length"]),
                           w25=float(p["_w25"]), det_zs=-1 if d0 is None else int(d0))
                if e["label"] == 1 and det_dh:
                    dd = [np.inf if x[j_] is None else x[j_] for x in det_dh]
                    rec["det_dh_median"] = float(np.median(dd))
                    rec["dh_alarm_share"] = float(np.mean(np.isfinite(dd)))
                detail.append(rec)
    if job["detector"] == "actprobe" and full:
        rows += ablations(model, eps, y, tasks, (smean, sstd), (dmean, dstd), job)
    return rows, detail


def _auc_pair(pr, y, tasks):
    from lib_shared import metrics
    from wm_an.metrics import fold_stats, snap
    tm = {}
    for p in pr:
        tm[p["task_id"]] = max(tm.get(p["task_id"], 0), p["length"])
    w = np.array([metrics.quantile_max(p["scores"], p["length"], metrics.task_max_cutoff(tm[p["task_id"]], 0.25,
                                                                                         p["length"])) for p in pr])
    st = fold_stats(w, snap(w), y, tasks)
    return 100 * metrics.q_auc(pr, mode="taskmax", q=0.25), (100 * st["u_within"] / st["p_within"]
                                                              if st["p_within"] else np.nan)


def ablations(model, eps, y, tasks, src_norm, dst_norm, job):
    """Test-time input ablations of an ActProbe checkpoint (no retraining):
    'no action features' = both action features set to 0 after z-scoring (= the normalisation mean) at every call,
      instruction and clock kept (lang_time mask; the normalisation is irrelevant);
    'action only (mean emb)' = instruction embedding replaced by the mean of the ten LIBERO-10 task embeddings;
    'action only (each emb, avg)' = the embedding of each of the ten tasks used for every episode in turn; pooled and
      same-task AUROC averaged over the ten."""
    base = dict(src=job["src"], dst=_W["dst_tag"], model=job["model"], detector="actprobe", s_src=job["s_src"],
                s_dst=job["phys"]["s"], n_dst=len(eps), n_fail_dst=int(y.sum()))
    out = []
    pr = scores_for(model, eps, *src_norm, "lang_time")
    a, b = _auc_pair(pr, y, tasks)
    out.append(dict(base, norm="-", inputs="no action features", auroc_q025=a, same_task_q025=b))
    keys = sorted(_W["emb"], key=lambda t: int(t.split("_")[1]))
    mean_emb = np.mean([_W["emb"][k] for k in keys], 0).astype(np.float32)
    for norm, nrm in [("src", src_norm), ("dst", dst_norm)]:
        pr = scores_for(model, eps, *nrm, "actprobe", emb={k: mean_emb for k in keys})
        a, b = _auc_pair(pr, y, tasks)
        out.append(dict(base, norm=norm, inputs="action only (mean emb)", auroc_q025=a, same_task_q025=b))
        ab = []
        for k0 in keys:
            pr = scores_for(model, eps, *nrm, "actprobe", emb={k: _W["emb"][k0] for k in keys})
            ab.append(_auc_pair(pr, y, tasks))
        ab = np.array(ab, float)
        out.append(dict(base, norm=norm, inputs="action only (each emb, avg)", auroc_q025=float(np.nanmean(ab[:, 0])),
                        same_task_q025=float(np.nanmean(ab[:, 1])), auroc_q025_min=float(np.nanmin(ab[:, 0])),
                        auroc_q025_max=float(np.nanmax(ab[:, 0]))))
    return out


def references(dst):
    """Reference values on DST: lookup table by 5-fold cross-fitting over (task, init) groups (protocol-B seen fold
    construction; out-of-fold prior (n_fail+1)/(n+2) of the task on the other folds; AUROC of the concatenated
    out-of-fold priors over all DST episodes = same evaluation set as the transferred detectors; its same-task AUROC is
    50 by construction within a fold), STAC-Single on all DST episodes (pooled and same-task), and DST's own
    in-domain protocol-B results when they exist."""
    from lib_shared import metrics
    from wm_an.dataset import load_cohort
    from wm_an.detectors import free_scores
    from wm_an.folds import protocol_B
    from wm_an.metrics import fold_stats
    out = {}
    eps = load_cohort(dst)
    E = {e["audit_id"]: e for e in eps}
    y = np.array([e["label"] for e in eps])
    tasks = np.array([e["task_id"] for e in eps])
    try:
        parts = protocol_B(eps, kinds=("seen",))     # the unseen split is not needed here
    except ValueError as ex:                          # too few episodes per (task, outcome) for 5 folds (tiny sets)
        print(f"cross-fitted lookup not computable: {ex}")
        parts = {}
    oof = {}
    U = P = 0.0
    for (_, fold), fx in parts.items():
        tr = [E[i] for i in fx["train"] + fx["val"]]
        te = [E[i] for i in fx["test"]]
        sc = free_scores("task_prior", te, tr)
        v = np.array([x[0] for x in sc])
        for e, x in zip(te, v):
            oof[e["audit_id"]] = x
        st = fold_stats(v, v, np.array([e["label"] for e in te]), np.array([e["task_id"] for e in te]))
        U += st["u_pooled"]
        P += st["p_pooled"]
    from sklearn.metrics import roc_auc_score
    if parts:
        w_lk = np.array([oof[e["audit_id"]] for e in eps])
        out["crossfit_lookup_auroc"] = 100 * roc_auc_score(y, w_lk)
    else:
        out["crossfit_lookup_auroc"] = np.nan
    out["crossfit_lookup_auroc_pairpooled"] = 100 * U / P if P else np.nan
    sc = free_scores("stac", eps, eps)
    pr = [dict(scores=s_, length=e["length"], label=e["label"], task_id=e["task_id"]) for s_, e in zip(sc, eps)]
    out["all_stac_auroc_q025"] = 100 * metrics.q_auc(pr, mode="taskmax", q=0.25)
    tm = {}
    for p in pr:
        tm[p["task_id"]] = max(tm.get(p["task_id"], 0), p["length"])
    w = np.array([metrics.quantile_max(p["scores"], p["length"], metrics.task_max_cutoff(tm[p["task_id"]], .25,
                                                                                          p["length"])) for p in pr])
    st = fold_stats(w, w, y, tasks)
    out["all_stac_same_task_q025"] = 100 * st["u_within"] / st["p_within"] if st["p_within"] else np.nan
    return out


def indomain_refs(dst):
    """DST's own in-domain protocol-B (seen) values, read at RENDER time from results/an/<dst>/ and only if the
    in-domain results belong to the current cohort (C.indomain_state); otherwise a reason string."""
    state = C.indomain_state(dst)
    if state is None:
        p = C.RES / dst / "indomain_status.json"
        return json.loads(p.read_text()).get("message", "not trained") if p.exists() else "not trained"
    if state == "stale":
        return "stale (in-domain results of an earlier cohort)"
    out = {}
    b = pd.read_csv(C.RES / dst / "bootstrap.csv")
    b = b[(b.protocol == "B") & (b.kind == "seen") & (b.kind_of_row == "single") & (b.q == 0.25) & (b.subset == "all")]
    for det in ["task_prior", "stac", "actprobe"]:
        for met in ["auroc", "auroc_same_task"]:
            v = b[(b.detector == det) & (b.metric == met)].point
            out[f"B_seen_{det}_{met}"] = float(v.iloc[0]) if len(v) else np.nan
    a = pd.read_csv(C.RES / dst / "metrics_agg.csv")
    a = a[(a.protocol == "B") & (a.kind == "seen") & (a.q == 0.25) & (a.subset == "all")]
    for det in ["actprobe", "stac"]:
        for met in ["f1_a015", "tdet_a015", "early_share_a015"]:
            v = a[(a.detector == det) & (a.metric == met)].mean_runs
            out[f"B_seen_{det}_{met}"] = float(v.iloc[0]) if len(v) else np.nan
    return out


def fmt(v, nd=1):
    return "n/a" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{nd}f}"


EXCLUDE_PREFIX = ("fmtcheck_", "smolvla_cpucheck")   # format tests never enter the summaries


def transfer_tables(dst_filter=None):
    """Markdown lines of the transfer tables (all csv files, or only those whose DST is in dst_filter). Failure-
    dependent cells say "n/a (k failures)" for DST sets with < 15 failures (C.MIN_FAIL_METRICS); the success-only alarm shares are always
    given (FA any = successes with an alarm anywhere in the episode; FA window = inside the q = 0.25 window)."""
    files = sorted((C.RES / "transfer").glob("*__*.csv"))
    L = []
    hdr = ["SRC → DST", "DST status", "space src/dst", "s src/dst", "detector", "inputs", "norm", "n models", "AUROC",
           "same-task", "F1 zero-shot", "T-det zero-shot", "FA any zero-shot", "FA window zero-shot", "F1 DST-half",
           "T-det DST-half", "early share DST-half", "FA any DST-half", "FA window DST-half"]
    L += ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    refs = []
    for f in files:
        d = pd.read_csv(f, keep_default_na=False, na_values=[""])
        if "dst_status" not in d:      # pre-campaign csv format
            continue
        if d.dst.iloc[0].startswith(EXCLUDE_PREFIX) or (dst_filter is not None and d.dst.iloc[0] not in dst_filter):
            continue
        dst_tce = bool(C.load_feature_meta(d.dst.iloc[0]).get("tce_defined", True))
        if "inputs" not in d:
            d["inputs"] = "full"
        d["inputs"] = d["inputs"].fillna("full")
        d["norm"] = d["norm"].fillna("-")
        for (det, inp, norm), g in d.groupby(["detector", "inputs", "norm"], sort=False):
            head = [f"{g.src.iloc[0]} → {g.dst.iloc[0]}", str(d.dst_status.iloc[0]),
                    f"{d.src_space.iloc[0]}/{d.dst_space.iloc[0]}", f"{d.s_src.iloc[0]}/{d.s_dst.iloc[0]}", det, inp,
                    norm]
            note = str(g.note.iloc[0]) if "note" in g and isinstance(g.note.iloc[0], str) and g.note.iloc[0] else ""

            def ms(c, nd=1):
                if note and c.split("_")[1] not in ("false",) and not c.endswith(("alarm_any", "alarm_window")):
                    return note
                if c not in g or g[c].isna().all():
                    return "n/a"
                return f"{g[c].mean():.{nd}f} ± {g[c].std(ddof=0):.{nd}f}"
            n_models = str(g.model.nunique()) if "model" in g else str(len(g))
            L.append("| " + " | ".join(head + [n_models, ms("auroc_q025"), ms("same_task_q025"),
                                               ms("zs_f1"), ms("zs_tdet", 3), ms("zs_false_alarm_any", 2),
                                               ms("zs_false_alarm_window", 2), ms("dh_f1"), ms("dh_tdet", 3),
                                               ms("dh_early_share", 2), ms("dh_false_alarm_any", 2),
                                               ms("dh_false_alarm_window", 2)]) + " |")
        refs.append((f.stem, d.iloc[0], dst_tce))
    L += ["", "Reference values on DST: lookup table cross-fitted over 5 (task, init)-group folds (AUROC of the "
          "concatenated out-of-fold task priors over all DST episodes; same-task AUROC 50 by construction) and "
          "STAC-Single on all DST episodes (both computed with the transfer run, on the same DST cohort), and DST's own "
          "in-domain protocol-B results (seen tasks, pair-pooled), read when this table is rendered and shown only if "
          "they belong to the current DST cohort:", "",
          "| pair | DST status | lookup (cross-fit) | STAC-Single | STAC-Single same-task | in-domain ActProbe | "
          "in-domain same-task | in-domain lookup | in-domain F1@0.15 | in-domain T-det | per-task failure rate src vs "
          "dst: Spearman / Pearson (tasks) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, r, tce in refs:
        rc = (f"{fmt(r.get('rate_spearman', np.nan), 2)} / {fmt(r.get('rate_pearson', np.nan), 2)} "
              f"({int(r.get('rate_n_tasks', 0)) if np.isfinite(r.get('rate_n_tasks', np.nan)) else 'n/a'})")
        if isinstance(r.get("note"), str) and r.get("note"):
            L.append(f"| {name.replace('__', ' → ')} | {r.dst_status} | " + " | ".join([r.note] * 8) + f" | {rc} |")
            continue
        g = lambda k, nd=1: fmt(r.get(f"ref_{k}", np.nan), nd)  # noqa: E731
        st, sts = (g("all_stac_auroc_q025"), g("all_stac_same_task_q025")) if tce else ("TCE undefined (no overlap)",) * 2
        ind = indomain_refs(r.dst)
        if isinstance(ind, str):
            idc = [ind] * 5
        else:
            idc = [fmt(ind.get("B_seen_actprobe_auroc", np.nan)), fmt(ind.get("B_seen_actprobe_auroc_same_task", np.nan)),
                   fmt(ind.get("B_seen_task_prior_auroc", np.nan)), fmt(ind.get("B_seen_actprobe_f1_a015", np.nan)),
                   fmt(ind.get("B_seen_actprobe_tdet_a015", np.nan), 3)]
        L.append(f"| {name.replace('__', ' → ')} | {r.dst_status} | {g('crossfit_lookup_auroc')} | {st} | {sts} | "
                 + " | ".join(idc) + f" | {rc} |")
    return L


def write_summary():
    L = ["# Cross-policy transfer of ActProbe detectors", "",
         f"Generated by `scripts/wm_an_transfer.py` on {time.strftime('%Y-%m-%d %H:%M %Z')} from "
         "results/an/transfer/*.csv. Detectors trained on SRC (protocol-B seen folds: 5 folds x 3 model seeds = 15 "
         "models per variant; `pi0_bundled` = the paper's 3 shipped allseen checkpoints) applied to ALL DST episodes. "
         "Values: mean ± std over source models. AUROC x100, q = 0.25, taskmax window on DST. norm `src` = the "
         "model's own z-scoring (zero-shot), `dst` = z-scoring fitted on all DST episodes (label-free). F1 / T-det "
         "at alpha = 0.15: `zero-shot` threshold = the source run's own calibrated threshold; `DST-half` = threshold "
         "from a random half of DST (task, init) groups' successes, evaluated on all failures + the other half's "
         "successes, mean of 20 repetitions. Early share = share of failures alarmed before the median env length "
         "of successful DST episodes of the same task; read it together with the false-alarm rate (share of DST "
         "successes with any alarm during the whole episode), which a timer would also make large. Cells say "
         "'n/a (k failures)' when DST has one outcome class or fewer than 15 failures (the evaluability rule of predictions.tsv).", "",
         "**Clock caveat:** the model's clock input is the call index / 100; with different s (env steps between "
         "consecutive detector calls) the same index is a different physical time (s is listed per pair).", ""]
    L += transfer_tables()
    (C.RES / "summary_transfer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--no-flush-denormal", action="store_true")
    ap.add_argument("--allow-incomplete", action="store_true", help="partial campaign sets (labelled 'partial')")
    a = ap.parse_args()
    assert a.workers <= 8
    fm = C.load_feature_meta(a.dst)
    if fm.get("complete") is False and not a.allow_incomplete:
        sys.exit(f"REFUSED: {a.dst} is incomplete ({C.status_label(fm)}); use --allow-incomplete for a partial campaign")
    t0 = time.time()
    out = C.RES / "transfer"
    out.mkdir(parents=True, exist_ok=True)
    common = dict(src=a.src, dst=a.dst, dst_status=C.status_label(fm), src_space=src_space(a.src),
                  dst_space=fm.get("space", "env7"), s_src=src_s(a.src), s_dst=int(fm["s"]), n_dst=fm["n_episodes"],
                  n_fail_dst=fm["n_fail"])
    na = C.na_cell(fm)
    full = na is None
    common.update(rate_correlation(a.src, a.dst))
    if na:
        print(f"{a.src} -> {a.dst}: {na}: AUROC / F1 / T-det not computed; success-only alarm shares and the "
              "failure case details are computed")
    from wm_an.dataset import load_cohort
    sys.path.insert(0, str(C.REPO / "scripts"))
    from wm_an_run import phys_info
    coh = load_cohort(a.dst)
    PI = phys_info(a.dst, coh)
    phys = dict(s=PI["s"], hz=PI["hz"], med_succ_env=PI["med_succ_env"], length_env=[PI["Le"][e["audit_id"]] for e in coh])
    jobs = [dict(j, phys=phys, s_src=src_s(a.src), full=full) for j in source_models(a.src)]
    print(f"{a.src} -> {a.dst}: {len(jobs)} source models x 2 normalisations, {len(coh)} DST episodes", flush=True)
    with ProcessPoolExecutor(min(a.workers, len(jobs)), mp_context=mp.get_context("spawn"), initializer=init,
                             initargs=(a.dst, not a.no_flush_denormal)) as ex:
        res = list(ex.map(run, jobs))
    rows = [r for rs, _ in res for r in rs]
    detail = pd.DataFrame([d for _, ds in res for d in ds])
    dd = C.DATA_AN / "transfer"
    dd.mkdir(parents=True, exist_ok=True)
    detail.to_csv(dd / f"{a.src}__{a.dst}_episodes.csv.gz", index=False, float_format="%.10g")
    df = pd.DataFrame(rows)
    for k, v in common.items():
        df[k] = v
    df["note"] = "" if full else na
    if full:
        for k, v in references(a.dst).items():
            df[f"ref_{k}"] = v
    df["wall_seconds"] = time.time() - t0
    df.to_csv(out / f"{a.src}__{a.dst}.csv", index=False, float_format="%.6g")
    cols = [c for c in ["auroc_q025", "same_task_q025", "zs_f1", "zs_tdet", "zs_false_alarm_any", "zs_false_alarm_window",
                        "dh_f1", "dh_tdet", "dh_false_alarm_any", "dh_false_alarm_window"] if c in df]
    print(df.groupby(["detector", "norm"])[cols].agg(["mean", "std"]).round(3).to_string())
    print(f"wall {time.time() - t0:.0f}s")
    write_summary()


if __name__ == "__main__":
    main()
