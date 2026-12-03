"""[exp-an] Stage 2: partitions, official ActProbe trainings (+ masked variants), training-free detectors, metrics,
aggregation and bootstrap for one feature set and one protocol.

Usage: python scripts/wm_an_run.py <tag> --protocol A|B [--workers 12] [--no-flush-denormal] [--stage all|metrics]
  A : paper protocol (cohort = 50 episodes per task, noise seed 0 only), official split_allseen / split_unseen with
      seeds 0, 1, 2, model seed 0 (official recipe); for pi0_released also the released fixed partitions ("Afixed").
  B : 5-fold cross-validation on all episodes ((task, init) groups), seen and unseen tasks, model seeds 0, 1, 2.
Out:  $RUN/data/an/pred/<tag>/<protocol>/<kind>/<fold>/{partition.json, <detector>/<seed>/...},
      $RUN/data/an/pred/<tag>/window_scores_<protocol>.csv.gz (per-episode window scores of every run),
      results/an/<tag>/{metrics.csv, metrics_agg.csv, alpha_sweep.csv, timeliness.csv, timeliness_agg.csv,
      bootstrap.csv, folds_<protocol>.csv, timing_<protocol>.json} (rows of the protocol replaced on every run).
"""
import argparse
import json
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def protocols_for(tag, protocol):
    if protocol == "A":
        return ["A", "Afixed"] if tag == "pi0_released" else ["A"]
    return ["B"]


def model_seeds(protocol):
    return [0] if protocol in ("A", "Afixed") else [0, 1, 2]


def build_partitions(tag, protocol, cohort, rebuild_on_change=False):
    from wm_an import folds as F
    parts = F.BUILD[protocol](cohort)
    notes = F.check(parts, cohort, protocol)
    changed = [k for k, fx in parts.items() if (C.PRED / tag / protocol / k[0] / k[1] / "partition.json").exists() and
               (C.PRED / tag / protocol / k[0] / k[1] / "partition.json").read_text() != json.dumps(fx, indent=0)]
    if changed:
        if not rebuild_on_change:
            raise RuntimeError(f"partitions changed for {tag}/{protocol} (cohort changed?); use --rebuild-on-change")
        old = C.PRED / tag / protocol
        stale = old.with_name(f"{protocol}.stale_{time.strftime('%Y%m%d_%H%M%S')}")
        old.rename(stale)
        print(f"[{protocol}] cohort changed: old predictions moved to {stale}", flush=True)
    for (kind, fold), fx in parts.items():
        d = C.PRED / tag / protocol / kind / fold
        d.mkdir(parents=True, exist_ok=True)
        (d / "partition.json").write_text(json.dumps(fx, indent=0))
    pd.DataFrame(F.counts(parts, cohort)).to_csv(C.RES / tag / f"folds_{protocol}.csv", index=False)
    return parts, notes


def run_dir(tag, protocol, kind, fold, det, seed):
    return C.PRED / tag / protocol / kind / fold / det / (f"seed{seed}" if det in C.DETECTORS_LEARNED else "det")


def free_detectors(tag, protocol, parts, cohort):
    from wm_an.detectors import free_scores
    E = {e["audit_id"]: e for e in cohort}
    for (kind, fold), fx in parts.items():
        part = {g: [E[i] for i in fx[g]] for g in ["train", "val", "test"]}
        for det in C.DETECTORS_FREE:
            d = run_dir(tag, protocol, kind, fold, det, None)
            d.mkdir(parents=True, exist_ok=True)
            for g in ["test", "val"]:
                sc = free_scores(det, part[g], part["train"])
                np.savez_compressed(d / f"{g}_scores.npz", **{f"episode_{j}": s for j, s in enumerate(sc)})
                C.dump(d / f"{g}_episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"],
                                                      label=int(e["label"]), length=int(e["length"]))
                                                 for e in part[g]])


def train_all(tag, protocol, parts, workers, flush, overwrite=False):
    from wm_an.train import init_worker, run
    jobs = []
    for (kind, fold) in parts:
        for det in C.DETECTORS_LEARNED:
            for s in model_seeds(protocol):
                jobs.append(dict(tag=tag, protocol=protocol, kind=kind, fold=fold, detector=det, seed=s,
                                 out=str(run_dir(tag, protocol, kind, fold, det, s)), overwrite=overwrite))
    todo = [j for j in jobs if overwrite or not (Path(j["out"]) / "result.json").exists()]
    print(f"[{protocol}] {len(jobs)} trainings, {len(todo)} to run, {workers} workers, flush_denormal={flush}",
          flush=True)
    t0 = time.monotonic()
    if todo:
        ctx = mp.get_context("spawn")
        with ProcessPoolExecutor(max_workers=min(workers, len(todo)), mp_context=ctx, initializer=init_worker,
                                 initargs=(flush,)) as ex:
            futs = {ex.submit(run, j): j for j in todo}
            for n, f in enumerate(as_completed(futs), 1):
                j = futs[f]
                r = f.result()
                print(f"  [{n}/{len(todo)}] {j['kind']}/{j['fold']}/{j['detector']}/seed{j['seed']}: "
                      f"q25={r['auc_official_q25']:.2f} epoch={r['selected_epoch']} ({r['epochs_run']} ep, "
                      f"{r['train_seconds']:.0f}s)  elapsed {time.monotonic() - t0:.0f}s", flush=True)
    wall = time.monotonic() - t0
    res = [json.loads((Path(j["out"]) / "result.json").read_text()) for j in jobs]
    secs = np.array([r["train_seconds"] for r in res])
    timing = dict(protocol=protocol, n_trainings=len(jobs), n_run_now=len(todo), workers=workers,
                  wall_seconds_this_invocation=wall, train_seconds_sum=float(secs.sum()),
                  train_seconds_mean=float(secs.mean()), train_seconds_median=float(np.median(secs)),
                  train_seconds_max=float(secs.max()), epochs_run_mean=float(np.mean([r["epochs_run"] for r in res])),
                  flush_denormal=sorted({str(r["flush_denormal"]) for r in res}),
                  per_detector={d: float(np.mean([r["train_seconds"] for r in res if r["job"]["detector"] == d]))
                                for d in C.DETECTORS_LEARNED})
    return timing


def load_scores(d, g):
    eps = json.loads((d / f"{g}_episodes.json").read_text())
    z = np.load(d / f"{g}_scores.npz")
    # float64: the probes' float32 scores are compared with thresholds that np.quantile interpolates in float64; with
    # float32 arrays NumPy compares in float32 (python-float scalar is cast down), with the float64 window maxima in
    # float64 -> a threshold within half a float32 ulp above a score gave "no alarm" in the window decision but an
    # alarm in detect_step (bug found on smS_env7, 2026-11-20). Casting once here makes every comparison float64.
    sc = [np.asarray(z[f"episode_{j}"], dtype=np.float64) for j in range(len(eps))]
    for s, e in zip(sc, eps):
        assert len(s) == e["length"]
    return [dict(scores=s, length=e["length"], label=e["label"], task_id=e["task_id"], audit_id=e["audit_id"])
            for s, e in zip(sc, eps)]


def phys_info(tag, cohort):
    """s, control rate, env length per episode (recorded, or calls x s when not recorded = pi0 release), and the
    median env length of the successful episodes of each task in the cohort."""
    fm = C.load_feature_meta(tag)
    s, hz = int(fm["s"]), int(fm.get("control_hz", 20))
    Le = {e["audit_id"]: (e["length_env"] if e.get("length_env", -1) > 0 else e["length"] * s) for e in cohort}
    med = {}
    for t in {e["task_id"] for e in cohort}:
        v = [Le[e["audit_id"]] for e in cohort if e["task_id"] == t and e["label"] == 0]
        if v:
            med[t] = float(np.median(v))
    return dict(s=s, hz=hz, Le=Le, med_succ_env=med)


def evaluate_all(tag, protocol, parts, cohort, dets=None):
    from wm_an.metrics import evaluate
    E = {e["audit_id"]: e for e in cohort}
    PI = phys_info(tag, cohort)
    M, S, T, W = [], [], [], []
    for (kind, fold), fx in sorted(parts.items()):
        for det in (dets or C.DETECTORS):
            for s in (model_seeds(protocol) if det in C.DETECTORS_LEARNED else ["det"]):
                d = run_dir(tag, protocol, kind, fold, det, s)
                test, val = load_scores(d, "test"), load_scores(d, "val")
                assert [p["audit_id"] for p in test] == fx["test"] and [p["audit_id"] for p in val] == fx["val"]
                ids = dict(audit_id=[p["audit_id"] for p in test], group=[E[p["audit_id"]]["group"] for p in test])
                phys = dict(s=PI["s"], hz=PI["hz"], med_succ_env=PI["med_succ_env"],
                            length_env=[PI["Le"][p["audit_id"]] for p in test])
                rows, sw, tl, wr = evaluate(test, val, det in C.DETECTORS_LEARNED, ids, phys)
                key = dict(tag=tag, protocol=protocol, kind=kind, fold=fold, seed=str(s), detector=det)
                M += [{**key, **r} for r in rows]
                S += [{**key, **r} for r in sw]
                T += [{**key, **r} for r in tl]
                W += [{**key, **r} for r in wr]
    return pd.DataFrame(M), pd.DataFrame(S), pd.DataFrame(T), pd.DataFrame(W)


def aggregate(m, w):
    """Mean / population std over runs; pair-pooled sum U / sum pairs; protocol B: concatenated out-of-fold AUROC."""
    from sklearn.metrics import roc_auc_score
    rows = []
    for k, d in m.groupby(["tag", "protocol", "kind", "detector", "metric", "q", "subset"], sort=False):
        v = d["value"].to_numpy(float)
        ok = np.isfinite(v)
        r = dict(zip(["tag", "protocol", "kind", "detector", "metric", "q", "subset"], k),
                 mean_runs=float(v[ok].mean()) if ok.any() else np.nan,
                 std_runs_pop=float(v[ok].std()) if ok.any() else np.nan, n_runs=int(ok.sum()), n_runs_total=len(v),
                 min_runs=float(v[ok].min()) if ok.any() else np.nan, max_runs=float(v[ok].max()) if ok.any() else np.nan)
        if k[4] in ("auroc", "auroc_same_task"):
            P = d["n_pairs"].sum()
            r["pair_pooled"] = float(100 * d["U"].sum() / P) if P else np.nan
            r["n_pairs_total"] = float(P)
        rows.append(r)
    agg = pd.DataFrame(rows)
    if (w["protocol"] == "B").any():
        extra = []
        for (tag, prot, kind, det), d in w[w["protocol"] == "B"].groupby(["tag", "protocol", "kind", "detector"]):
            for q in C.QS:
                col = f"v_q{int(round(q * 100)):03d}"
                per_seed = [100 * roc_auc_score(ds["label"], ds[col]) for _, ds in d.groupby("seed")]
                extra.append(dict(tag=tag, protocol=prot, kind=kind, detector=det, metric="auroc", q=q, subset="all",
                                  oof_concat=float(np.mean(per_seed)),
                                  oof_concat_seeds=" ".join(f"{x:.4f}" for x in per_seed)))
        agg = agg.merge(pd.DataFrame(extra), on=["tag", "protocol", "kind", "detector", "metric", "q", "subset"],
                        how="left")
    return agg


def timeliness_agg(t):
    rows = []
    for k, d in t.groupby(["tag", "protocol", "kind", "detector", "task"], sort=False):
        nf, ns, na = d["n_fail"].sum(), d["n_succ"].sum(), d["n_fail_alarmed"].sum()
        wmean = lambda c, wcol: float(np.nansum(d[c] * d[wcol]) / d[wcol].sum()) if d[wcol].sum() else np.nan  # noqa
        rows.append(dict(zip(["tag", "protocol", "kind", "detector", "task"], k), n_runs=len(d), n_fail=int(nf),
                         n_succ=int(ns), n_fail_alarmed=int(na),
                         first_alarm_mean=float(np.nansum(d["first_alarm_mean"] * d["n_fail_alarmed"]) / na) if na else np.nan,
                         first_alarm_frac_mean_detected=float(np.nansum(d["first_alarm_frac_mean_detected"] * d["n_fail_alarmed"]) / na) if na else np.nan,
                         tdet_official=wmean("tdet_official", "n_fail"),
                         share_fail_alarmed_q25=wmean("share_fail_alarmed_q25", "n_fail"),
                         share_fail_alarmed_any=wmean("share_fail_alarmed_any", "n_fail"),
                         false_alarm_rate_any=wmean("false_alarm_rate_any", "n_succ"),
                         false_alarm_rate_q25=wmean("false_alarm_rate_q25", "n_succ"),
                         **({} if "first_alarm_s_mean" not in d else dict(
                             s=d["s"].iloc[0], med_succ_env=float(d["med_succ_env"].iloc[0]),
                             first_alarm_env_mean=wmean("first_alarm_env_mean", "n_fail_alarmed"),
                             first_alarm_s_mean=wmean("first_alarm_s_mean", "n_fail_alarmed"),
                             lead_env_mean=wmean("lead_env_mean", "n_fail_alarmed"),
                             lead_s_mean=wmean("lead_s_mean", "n_fail_alarmed"),
                             lead_frac_mean=wmean("lead_frac_mean", "n_fail_alarmed"),
                             n_fail_medsucc=int(d["n_fail_medsucc"].sum()),
                             share_fail_before_medsucc=wmean("share_fail_before_medsucc", "n_fail_medsucc"),
                             full_share_fail_alarmed_any=wmean("full_share_fail_alarmed_any", "n_fail"),
                             full_false_alarm_rate_any=wmean("full_false_alarm_rate_any", "n_succ"),
                             full_tdet=wmean("full_tdet", "n_fail"),
                             full_share_fail_before_medsucc=wmean("full_share_fail_before_medsucc", "full_n_fail_medsucc"),
                             full_first_alarm_s_mean=float(np.nansum(d["full_first_alarm_s_mean"] *
                                                                     d["full_share_fail_alarmed_any"] * d["n_fail"]) /
                                                           (d["full_share_fail_alarmed_any"] * d["n_fail"]).sum())
                             if (d["full_share_fail_alarmed_any"] * d["n_fail"]).sum() else np.nan))))
    return pd.DataFrame(rows)


def replace_rows(path, new, protocols):
    if path.exists():
        old = pd.read_csv(path, dtype={"seed": str, "fold": str})
        old = old[~old["protocol"].isin(protocols)]
        new = pd.concat([old, new], ignore_index=True)
    new.to_csv(path, index=False, float_format="%.10g")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--protocol", choices=["A", "B"], required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--no-flush-denormal", action="store_true")
    ap.add_argument("--stage", choices=["all", "metrics"], default="all")
    ap.add_argument("--overwrite", action="store_true", help="retrain even if result.json exists")
    ap.add_argument("--allow-incomplete", action="store_true", help="partial campaigns only (labelled 'partial')")
    ap.add_argument("--learned", choices=["all", "none"], default="all",
                    help="none = training-free detectors only (no ActProbe training)")
    ap.add_argument("--rebuild-on-change", action="store_true",
                    help="if the cohort (hence the partitions) changed, move old predictions aside and retrain")
    a = ap.parse_args()
    assert a.workers <= 12
    fm = C.load_feature_meta(a.tag)
    if fm.get("complete") is False and not a.allow_incomplete:
        sys.exit(f"REFUSED: feature set {a.tag} is incomplete ({fm.get('counts', {}).get('n')} of "
                 f"{fm.get('counts', {}).get('n_expected')} keys). Rebuild it with wm_an_features.py when complete.")
    if fm["n_fail"] == 0 or fm["n_fail"] == fm["n_episodes"]:
        sys.exit(f"REFUSED: feature set {a.tag} has only one outcome class ({fm['n_fail']} failures of "
                 f"{fm['n_episodes']}); nothing to train or score.")
    from wm_an.dataset import load_cohort
    (C.RES / a.tag).mkdir(parents=True, exist_ok=True)
    t_all = time.monotonic()
    prots = protocols_for(a.tag, a.protocol)
    allM, allS, allT, allW, allB, timing = [], [], [], [], [], {}
    for prot in prots:
        cohort = load_cohort(a.tag, seeds=C.protocol_a_seeds(a.tag) if prot in ("A", "Afixed") else None)
        if prot in ("A", "Afixed"):
            tasks = {}
            for e in cohort:
                tasks[e["task_id"]] = tasks.get(e["task_id"], 0) + 1
            assert set(tasks.values()) == {50}, tasks
        parts, notes = build_partitions(a.tag, prot, cohort, a.rebuild_on_change)
        print(f"[{prot}] cohort {len(cohort)} episodes ({sum(e['label'] for e in cohort)} failures), "
              f"{len(parts)} partitions; notes: {notes}", flush=True)
        dets = C.DETECTORS if a.learned == "all" else C.DETECTORS_FREE
        if a.stage == "all":
            if a.learned == "all":
                timing[prot] = train_all(a.tag, prot, parts, a.workers, not a.no_flush_denormal, a.overwrite)
                timing[prot]["partition_notes"] = notes
            free_detectors(a.tag, prot, parts, cohort)
        t1 = time.monotonic()
        m, s, t, w = evaluate_all(a.tag, prot, parts, cohort, dets)
        from wm_an.bootstrap import run_bootstrap
        groups = {e["group"]: e["task_id"] for e in cohort}
        for kind, wk in w.groupby("kind"):
            for r in run_bootstrap(wk, groups):
                allB.append(dict(tag=a.tag, protocol=prot, kind=kind, **r))
        allM.append(m)
        allS.append(s)
        allT.append(t)
        allW.append(w)
        w.to_csv(C.PRED / a.tag / f"window_scores_{prot}.csv.gz", index=False, float_format="%.10g")
        if a.learned == "all":      # cohort stamp: renderers refuse in-domain numbers of an earlier cohort
            C.write_indomain_stamp(a.tag, prot, len(cohort), int(sum(e["label"] for e in cohort)))
        print(f"[{prot}] metrics + bootstrap {time.monotonic() - t1:.0f}s", flush=True)
    M, S, T, W = (pd.concat(x, ignore_index=True) for x in (allM, allS, allT, allW))
    out = C.RES / a.tag
    replace_rows(out / "metrics.csv", M, prots)
    replace_rows(out / "alpha_sweep.csv", S, prots)
    replace_rows(out / "timeliness.csv", T, prots)
    replace_rows(out / "timeliness_agg.csv", timeliness_agg(T), prots)
    replace_rows(out / "metrics_agg.csv", aggregate(M, W), prots)
    replace_rows(out / "bootstrap.csv", pd.DataFrame(allB), prots)
    for prot, tm in timing.items():
        tm["total_wall_seconds_invocation"] = time.monotonic() - t_all
        C.dump(out / f"timing_{prot}.json", tm)
    # console summary
    agg = pd.read_csv(out / "metrics_agg.csv")
    sel = agg[(agg.protocol.isin(prots)) & (agg.metric.isin(["auroc", "auroc_same_task"])) & (agg.q == 0.25)
              & (agg.subset == "all")]
    print(sel.pivot_table(index=["protocol", "kind", "detector"], columns="metric", values="mean_runs").round(2))
    print(f"total {time.monotonic() - t_all:.0f}s")


if __name__ == "__main__":
    main()
