"""[exp-P5] GPU-0 fault check, part C: original campaign-6 episodes vs their re-runs on GPU 1 (CPU only).

  python scripts/gpu_check_rerun.py [--rerun data/pi05_nominal/campaign6_gpucheck] [--selection results/gpu_check/selection]
                                    [--out results/gpu_check] [--n-boot 2000]

Inputs: selection.csv (scripts/gpu_check_select.py: key, original GPU, period, outcome, role), the original episode
files of data/pi05_nominal/campaign6, the re-run files of <rerun> (+ <rerun>_rerun_b* for its crashed keys).
Per re-run episode: re-run outcome; bit-identical (action, chunks, chunks_env, emb, sim_state, call_state all equal
with equal shapes); scene identity (sim_state_settled, fixture_pos); if not identical: first policy call whose
EXECUTED chunk (chunks_env row 0) differs, its max |diff| (env units) and in normalised units (chunks row 0), whether
the inputs of that call were identical (call_state equal -> the policy returned a different chunk for the same input),
and the first env step whose simulator state differs.
Tables: by original GPU x original outcome x period: outcome agreement and share bit-identical (Wilson 95 %); key
contrast: share of original FAILURES that succeed in the re-run, GPU 0 vs GPU 1, difference with a Newcombe hybrid
score interval (also GPU 0 by period); the same for original SUCCESSES that fail in the re-run.
Campaign-wide: failure of GPU-0 vs GPU-1 episodes of the complete campaign 6 (campaign6 + campaign6_rerun_b*, last
error-free record per key) within task x noise-seed strata, Mantel-Haenszel odds ratio, bootstrap over scenes
(task, init) within task; also for GPU-0 episodes started before / from 10:24 separately against all GPU-1 episodes.
Out: <out>/rerun.md, rerun_episodes.csv, rerun_tables.csv, rerun_mh.csv.
"""
from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
C6 = RUN / "data/pi05_nominal/campaign6"
T_FAULT = time.mktime(time.strptime("2026-11-19 10:24:00", "%Y-%m-%d %H:%M:%S"))
CMP = ["action", "chunks", "chunks_env", "emb", "sim_state", "call_state"]


def last_ok(camp):
    last = {}
    if not (camp / "episodes.jsonl").exists():
        return {}
    for l in open(camp / "episodes.jsonl"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        last[r["key"]] = r
    return {k: r for k, r in last.items() if not r.get("error")}


def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe(k1, n1, k2, n2):
    if not n1 or not n2:
        return (np.nan, np.nan, np.nan)
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return (d, d - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))


def fr(k, n):
    if not n:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k} / {n} = {100 * k / n:.1f} % [{100 * lo:.1f}, {100 * hi:.1f}]"


def compare(fa, fb):
    with np.load(fa, allow_pickle=False) as A, np.load(fb, allow_pickle=False) as B:
        same = all(A[k].shape == B[k].shape and np.array_equal(A[k], B[k]) for k in CMP)
        out = dict(bit_identical=bool(same),
                   scene_settled_diff=float(np.abs(A["sim_state_settled"] - B["sim_state_settled"]).max()),
                   scene_fixture_diff=float(np.abs(A["fixture_pos"] - B["fixture_pos"]).max()) if A["fixture_pos"].size else 0.0,
                   n_calls_orig=int(len(A["call_t"])), n_calls_rerun=int(len(B["call_t"])))
        if same:
            out.update(first_diff_call=None, first_diff_env_maxabs=0.0, first_diff_norm_maxabs=0.0, inputs_identical_at_first_diff=None,
                       first_diff_step=None)
            return out
        K = min(len(A["chunks_env"]), len(B["chunks_env"]))
        ce = np.abs(A["chunks_env"][:K, 0].astype(np.float64) - B["chunks_env"][:K, 0].astype(np.float64)).max((1, 2))
        cn = np.abs(A["chunks"][:K, 0].astype(np.float64) - B["chunks"][:K, 0].astype(np.float64)).max((1, 2))
        i = np.flatnonzero((ce > 0) | (cn > 0))
        T = min(len(A["sim_state"]), len(B["sim_state"]))
        ss = np.flatnonzero(np.abs(A["sim_state"][:T, 1:].astype(np.float64) - B["sim_state"][:T, 1:].astype(np.float64)).max(1) > 0)
        if len(i):
            k = int(i[0])
            out.update(first_diff_call=k, first_diff_env_maxabs=float(ce[k]), first_diff_norm_maxabs=float(cn[k]),
                       inputs_identical_at_first_diff=bool(np.array_equal(A["call_state"][k], B["call_state"][k])))
        else:
            out.update(first_diff_call=None, first_diff_env_maxabs=0.0, first_diff_norm_maxabs=0.0,
                       inputs_identical_at_first_diff=None)
        out["first_diff_step"] = int(ss[0]) if len(ss) else None
        return out


def mh_campaign(n_boot, rng):
    E = dict(last_ok(C6))
    for d in sorted((RUN / "data/pi05_nominal").glob("campaign6_rerun_b*")):
        E.update(last_ok(d))
    df = pd.DataFrame([dict(task=r["task_id"], init=r["init"], seed=r["seed"], gpu=str(r["gpu"]),
                            after=bool(r["t_start"] >= T_FAULT), fail=int(not r["success"])) for r in E.values()])
    res = []
    cells = sorted({(t, i) for t, i in zip(df.task, df.init)})
    cix = {c: j for j, c in enumerate(cells)}
    df["cell"] = [cix[(t, i)] for t, i in zip(df.task, df.init)]
    by_task = defaultdict(list)
    for c, j in cix.items():
        by_task[c[0]].append(j)
    W = np.zeros((n_boot, len(cells)))
    for t, js in by_task.items():
        js = np.array(js)
        draw = rng.integers(0, len(js), size=(n_boot, len(js)))
        for b in range(n_boot):
            np.add.at(W[b], js[draw[b]], 1)
    for name, m0 in (("GPU 0 (all) vs GPU 1", df.gpu == "0"), ("GPU 0 before 10:24 vs GPU 1", (df.gpu == "0") & ~df.after),
                     ("GPU 0 from 10:24 vs GPU 1", (df.gpu == "0") & df.after)):
        d = df[m0 | (df.gpu == "1")].copy()
        d["g0"] = (d.gpu == "0").astype(int)
        num = np.zeros(n_boot + 1)
        den = np.zeros(n_boot + 1)
        Wf = np.vstack([np.ones(len(cells)), W])
        strata = 0
        for (t, s), ds in d.groupby(["task", "seed"]):
            w = Wf[:, ds.cell.values]                  # (B+1, n_eps) weights from the cell resampling
            g0, f = ds.g0.values, ds.fail.values
            a = (w * (g0 & f)).sum(1); b = (w * (g0 & (1 - f))).sum(1)
            c = (w * ((1 - g0) & f)).sum(1); dd = (w * ((1 - g0) & (1 - f))).sum(1)
            n = a + b + c + dd
            ok = n > 0
            num += np.where(ok, a * dd / np.maximum(n, 1e-12), 0)
            den += np.where(ok, b * c / np.maximum(n, 1e-12), 0)
            strata += int((g0.sum() > 0) and ((1 - g0).sum() > 0))
        orr = np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
        bo = orr[1:]
        lo, hi = (np.nanpercentile(bo, 2.5), np.nanpercentile(bo, 97.5)) if np.isfinite(bo).any() else (np.nan, np.nan)
        k0, n0 = int(d[d.g0 == 1].fail.sum()), int((d.g0 == 1).sum())
        k1, n1 = int(d[d.g0 == 0].fail.sum()), int((d.g0 == 0).sum())
        res.append(dict(contrast=name, gpu0_fail=k0, gpu0_n=n0, gpu1_fail=k1, gpu1_n=n1, strata_with_both=strata,
                        mh_or=float(orr[0]), lo=float(lo), hi=float(hi), boot_defined=int(np.isfinite(bo).sum())))
    return pd.DataFrame(res), len(df)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun", default=str(RUN / "data/pi05_nominal/campaign6_gpucheck"))
    ap.add_argument("--selection", default=str(RUN / "results/gpu_check/selection"))
    ap.add_argument("--out", default=str(RUN / "results/gpu_check"))
    ap.add_argument("--n-boot", type=int, default=2000)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rr = Path(a.rerun)
    sel = pd.read_csv(Path(a.selection) / "selection.csv")
    orig = last_ok(C6)
    rer, rdir = {}, {}
    for d in [rr] + sorted(rr.parent.glob(rr.name + "_rerun_b*")):
        for k, r in last_ok(d).items():
            rer[k], rdir[k] = r, d
    rows = []
    for s in sel.itertuples():
        o = orig[s.key]
        row = dict(key=s.key, task_id=s.task_id, seed=s.seed, init=s.init, role=s.role, orig_gpu=str(o["gpu"]),
                   orig_worker=o["worker"], orig_time=time.strftime("%H:%M:%S", time.localtime(o["t_start"])),
                   period="from 10:24" if o["t_start"] >= T_FAULT else "before 10:24", orig_success=bool(o["success"]),
                   orig_T=o["T"], rerun_done=s.key in rer)
        if s.key in rer:
            r = rer[s.key]
            row.update(rerun_success=bool(r["success"]), rerun_T=r["T"], rerun_gpu=str(r["gpu"]), rerun_dir=rdir[s.key].name,
                       **compare(C6 / o["file"], rdir[s.key] / r["file"]))
            row["outcome_agree"] = row["rerun_success"] == row["orig_success"]
        rows.append(row)
    D = pd.DataFrame(rows)
    D.to_csv(out / "rerun_episodes.csv", index=False)
    done = D[D.rerun_done]
    L = ["# GPU-0 fault check C: campaign-6 episodes re-run on GPU 1\n",
         f"Built {time.strftime('%Y-%m-%d %H:%M')} by `bash scripts/pi05_gpu_check.sh` (scripts/gpu_check_rerun.py). "
         f"Re-runs: {a.rerun} (one pi0.5 worker on GPU 1, subset plan of campaign 6: same key, noise seed, reset seed and "
         f"reset index). Selection: {a.selection}/selection.csv (scripts/gpu_check_select.py, seed 20261119). "
         f"Selected {len(D)}, re-run finished {len(done)}" + ("" if len(done) == len(D) else " -- **PARTIAL**") + ".\n",
         "Bit-identical = action, chunks, chunks_env, emb, sim_state and call_state all equal. Reference from the "
         "validation (results/rep_pi05/validation.md (e)): pi0.5 here is mostly, not always, bit-reproducible on a "
         "healthy GPU (a GPU-1 re-run diverged at call 52 with identical inputs), so the GPU-1 control rows give the "
         "baseline rate of non-identical re-runs and outcome flips.\n"]
    tab = []
    L.append("## By original GPU x original outcome x period\n")
    L.append("| original GPU | original outcome | period | re-runs | outcome agrees [Wilson 95 %] | bit-identical [Wilson 95 %] | scene identical | median first differing call (non-identical) | inputs identical at first difference |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for (g, so, p), d in done.groupby(["orig_gpu", "orig_success", "period"]):
        n = len(d)
        ka, kb = int(d.outcome_agree.sum()), int(d.bit_identical.sum())
        sc = int(((d.scene_settled_diff == 0) & (d.scene_fixture_diff == 0)).sum())
        ni = d[~d.bit_identical]
        med = f"{ni.first_diff_call.median():.0f}" if len(ni) and ni.first_diff_call.notna().any() else "-"
        inp = f"{int(ni.inputs_identical_at_first_diff.fillna(False).sum())} / {len(ni)}" if len(ni) else "-"
        L.append(f"| {g} | {'success' if so else 'failure'} | {p} | {n} | {fr(ka, n)} | {fr(kb, n)} | {sc} / {n} | {med} | {inp} |")
        tab.append(dict(orig_gpu=g, orig_success=so, period=p, n=n, agree=ka, bit_identical=kb, scene_identical=sc,
                        agree_lo=wilson(ka, n)[0], agree_hi=wilson(ka, n)[1], bit_lo=wilson(kb, n)[0], bit_hi=wilson(kb, n)[1]))
    pd.DataFrame(tab).to_csv(out / "rerun_tables.csv", index=False)
    # key contrasts
    L.append("\n## Key contrasts\n")
    con = []
    for lab, so, flip in (("original FAILURES that SUCCEED in the re-run", False, True),
                          ("original SUCCESSES that FAIL in the re-run", True, False)):
        def kn(m):
            d = done[m & (done.orig_success == so)]
            return int((d.rerun_success == flip).sum()), len(d)
        g0, g1 = kn(done.orig_gpu == "0"), kn(done.orig_gpu == "1")
        g0b, g0a = kn((done.orig_gpu == "0") & (done.period == "before 10:24")), kn((done.orig_gpu == "0") & (done.period == "from 10:24"))
        L.append(f"**Share of {lab}:** GPU 0 {fr(*g0)} (before 10:24 {fr(*g0b)}; from 10:24 {fr(*g0a)}); GPU 1 {fr(*g1)}.")
        for nm, x in (("GPU 0 - GPU 1", g0), ("GPU 0 before 10:24 - GPU 1", g0b), ("GPU 0 from 10:24 - GPU 1", g0a)):
            d_, lo, hi = newcombe(x[0], x[1], g1[0], g1[1])
            L.append(f"- difference {nm}: {100 * d_:+.1f} points [{100 * lo:+.1f}, {100 * hi:+.1f}] (Newcombe 95 %)" if np.isfinite(d_) else f"- difference {nm}: -")
            con.append(dict(statistic=lab, contrast=nm, k_a=x[0], n_a=x[1], k_gpu1=g1[0], n_gpu1=g1[1], diff=d_, lo=lo, hi=hi))
        L.append("")
    pd.DataFrame(con).to_csv(out / "rerun_contrasts.csv", index=False)
    # non-identical details
    ni = done[~done.bit_identical].sort_values(["orig_gpu", "period", "key"])
    L.append(f"\n## Re-runs that are not bit-identical ({len(ni)} of {len(done)})\n")
    if len(ni):
        L.append("| key | orig GPU | period | orig -> re-run outcome | first differing call | max diff env / normalised | inputs identical | first differing env step |\n|---|---|---|---|---|---|---|---|")
        for r in ni.itertuples():
            L.append(f"| {r.key.split('/', 1)[1][:60]} | {r.orig_gpu} | {r.period} | {'S' if r.orig_success else 'F'} -> {'S' if r.rerun_success else 'F'} | "
                     f"{'' if pd.isna(r.first_diff_call) else int(r.first_diff_call)} | {r.first_diff_env_maxabs:.4f} / {r.first_diff_norm_maxabs:.4f} | "
                     f"{r.inputs_identical_at_first_diff} | {'' if pd.isna(r.first_diff_step) else int(r.first_diff_step)} |")
    # campaign-wide MH
    MH, n_eps = mh_campaign(a.n_boot, np.random.default_rng(20261119))
    MH.to_csv(out / "rerun_mh.csv", index=False)
    L.append(f"\n## Campaign 6 failure rate by GPU within task x noise seed ({n_eps} finished episodes at build time)\n")
    L.append("Mantel-Haenszel odds ratio of failure, GPU 0 vs GPU 1, strata = task x noise seed; 95 % percentile "
             f"bootstrap over scenes (task, init) resampled within task ({a.n_boot} resamples). Units were assigned to the "
             "workers by the queue, so the GPUs saw different scenes; the strata remove the task and seed mix only.\n")
    L.append("| contrast | GPU-0 failures | GPU-1 failures | strata with both GPUs | MH OR [bootstrap 95 %] |\n|---|---|---|---|---|")
    for r in MH.itertuples():
        L.append(f"| {r.contrast} | {fr(r.gpu0_fail, r.gpu0_n)} | {fr(r.gpu1_fail, r.gpu1_n)} | {r.strata_with_both} | "
                 f"{r.mh_or:.2f} [{r.lo:.2f}, {r.hi:.2f}] ({r.boot_defined} defined) |")
    L.append(f"\nFiles: {out}/rerun.md, rerun_episodes.csv, rerun_tables.csv, rerun_contrasts.csv, rerun_mh.csv. "
             f"{time.time() - t0:.0f} s.\n")
    (out / "rerun.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
