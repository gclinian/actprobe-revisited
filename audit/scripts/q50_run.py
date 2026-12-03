"""[exp-Q50] Step 3 (coordinator's decision, predictions.tsv commit c8eb8b1): per-task standardisation from k
successes, control = same removal without standardisation, then the unchanged frontier (m_frontier test procedure)
and the panel (fpr / far_sd at alpha .15, same-task AUROC q .25). Jobs:
  q50   (Q50 as written; cell = setting, fold, role, task): unseen protocol of all settings, k = 5, 10, 20; seen
        protocol of GR00T only, k = 10; seeds 0-19. RNG stream per (k, seed) over ALL Q50 cells (all settings, both
        protocols) in sorted order.
  q50b  (Q50b; seen; cell = setting, fold, task pooling val and test roles): all settings, k = 3, 5, 10; seeds 0-19;
        RNG stream per (k, seed) over all Q50b cells (all settings) in sorted order.
  loo   (Q50b (g) and unseen information): leave-one-out standardisation, nothing removed; seen with the Q50b cell,
        unseen with the Q50 cell; compared with the registered (unstandardised, nothing removed) run.

  export CUDA_VISIBLE_DEVICES=""; nice -n 15 env/bin/python -B scripts/q50_run.py [--nproc 3] [--only q50b ...]
Out: scratch/q50/jobs/<design>_<B>_<prot>_k<k>_s<seed>.pkl (existing files skipped = resume)
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"          # before numpy is imported (one thread per worker)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import multiprocessing as mp  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q50_lib as L  # noqa: E402

RUN = L.RUN
JOBS = RUN / "scratch/q50/jobs"
G = {}


def setup():
    G["recd"], G["R"], G["scores"], G["gsd"] = {}, {}, {}, {}
    G["succ"] = {"q50": {}, "q50b": {}}
    G["member"] = {}
    for b in L.SETTINGS:
        G["recd"][b] = L.records(b)
        allv = {}
        for prot in L.PROTOCOLS:
            R = L.roles_full(b, prot)
            G["R"][(b, prot)] = R
            sc = L.load_scores(b, prot)
            G["scores"][(b, prot)] = sc
            for det, per_seed in sc.items():
                for s, per_f in per_seed.items():
                    allv.setdefault((det, s), []).extend(per_f[f][g][i] for f in R for g in ("val", "test") for i in R[f][g])
            su, me = L.cells("q50", b, prot, R, G["recd"][b])
            G["succ"]["q50"].update(su)
            G["member"][("q50", b, prot)] = me
            if prot == "seen":
                su, me = L.cells("q50b", b, prot, R, G["recd"][b])
                G["succ"]["q50b"].update(su)
                G["member"][("q50b", b, prot)] = me
        for key, xs in allv.items():
            G["gsd"][(b,) + key] = float(np.std(np.concatenate(xs)))


def std_all(b, prot, design, cal):
    out, nfl = {}, 0
    for det, per_seed in G["scores"][(b, prot)].items():
        out[det] = {}
        for s, per_f in per_seed.items():
            out[det][s], n = L.standardise(per_f, G["R"][(b, prot)], G["member"][(design, b, prot)], cal,
                                           G["gsd"][(b, det, s)])
            nfl += n
    return out, nfl


def job(a):
    design, b, prot, k, seed = a
    p = JOBS / f"{design}_{b}_{prot}_k{k}_s{seed}.pkl"
    if p.exists():
        return str(p), 0.0
    t0 = time.time()
    recd, R = G["recd"][b], G["R"][(b, prot)]
    raw = G["scores"][(b, prot)]
    res = dict(design=design, setting=b, protocol=prot, k=k, seed=seed)
    if design == "loo":
        cd = "q50b" if prot == "seen" else "q50"
        succ = {key: v for key, v in G["succ"][cd].items() if key[0] == b and key[1] in R}
        me = G["member"][(cd, b, prot)]
        z, nfb_eps, nfl = {}, 0, 0
        for det, per_seed in raw.items():
            z[det] = {}
            for s, per_f in per_seed.items():
                z[det][s], n1, n2 = L.standardise_loo(per_f, R, me, succ, G["gsd"][(b, det, s)])
                nfb_eps, nfl = n1, nfl + n2
        fr_s = L.frontier(b, prot, z, R, R, recd, gt=True)
        fr_c = L.frontier(b, prot, raw, R, R, recd, gt=False)
        fr_c[L.GT] = fr_s[L.GT]
        res.update(std=dict(frontier=L.summarise(fr_s), panel=L.panel(b, z, R, list(R))),
                   control=dict(frontier=L.summarise(fr_c), panel=L.panel(b, raw, R, list(R))),
                   n_fallback_episodes=nfb_eps, n_floor=nfl, n_cells=len(succ),
                   n_eval=dict(val=sum(len(R[f]["val"]) for f in R), test=sum(len(R[f]["test"]) for f in R)))
    else:
        cal, kind = L.draw(G["succ"][design], k, seed)
        calb = {key: v for key, v in cal.items() if key[0] == b and key[1] in R}
        kindb = {key: v for key, v in kind.items() if key[0] == b and key[1] in R}
        Rr = L.reduce_roles(R, calb, b)
        z, nfl = std_all(b, prot, design, calb)
        fr_s = L.frontier(b, prot, z, Rr, R, recd, gt=True)
        fr_c = L.frontier(b, prot, raw, Rr, R, recd, gt=False)
        fr_c[L.GT] = fr_s[L.GT]                    # gate + timer uses no score: one computation for both conditions
        ri = L.role_index(R)
        res.update(std=dict(frontier=L.summarise(fr_s), panel=L.panel(b, z, Rr, list(R))),
                   control=dict(frontier=L.summarise(fr_c), panel=L.panel(b, raw, Rr, list(R))),
                   n_removed=dict(val=sum(1 for key, v in calb.items() for i in v if ri[(key[1], i)] == "val"),
                                  test=sum(1 for key, v in calb.items() for i in v if ri[(key[1], i)] == "test")),
                   n_eval=dict(val=sum(len(Rr[f]["val"]) for f in Rr), test=sum(len(Rr[f]["test"]) for f in Rr)),
                   kinds=dict(Counter(kindb.values())), kinds_by_role=dict(Counter((key[2] if design == "q50" else "pooled", v)
                                                                                for key, v in kindb.items())),
                   pooled_cells=sorted("|".join(key) for key, v in kindb.items() if v == "pooled_other_tasks"),
                   n_floor=nfl, n_cells=len(kindb))
    res["seconds"] = time.time() - t0
    JOBS.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".tmp"), "wb") as f:
        pickle.dump(res, f, protocol=4)
    p.with_suffix(".tmp").rename(p)
    return str(p), time.time() - t0


def joblist(only):
    S = L.SETTINGS
    order = ["groot_robocasa", "pi05_robocasa", "pi0_libero", "openvla_libero", "pi05_robocasa_multistage"]
    J = []
    J += [("loo", b, p, 0, 0) for b in order for p in L.PROTOCOLS]
    J += [("q50b", b, "seen", 5, s) for s in range(20) for b in order]
    J += [("q50", b, "unseen", 10, s) for s in range(20) for b in order]
    J += [("q50", "groot_robocasa", "seen", 10, s) for s in range(20)]
    J += [("q50b", b, "seen", k, s) for k in (3, 10) for s in range(20) for b in order]
    J += [("q50", b, "unseen", k, s) for k in (5, 20) for s in range(20) for b in order]
    assert len(set(J)) == len(J) and set(b for _, b, *_ in J) == set(S)
    return [j for j in J if not only or j[0] in only]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nproc", type=int, default=3)
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--test", action="store_true", help="one q50b job without writing (timing check)")
    a = ap.parse_args()
    t0 = time.time()
    setup()
    jobs = joblist(a.only)
    print(f"[{time.strftime('%H:%M:%S')}] setup {time.time() - t0:.0f} s; {len(jobs)} jobs", flush=True)
    with mp.get_context("fork").Pool(min(a.nproc, 3)) as pool:
        for n, (p, dt) in enumerate(pool.imap_unordered(job, jobs), 1):
            print(f"[{time.strftime('%H:%M:%S')}] {n}/{len(jobs)} {Path(p).name} {dt:.0f} s (total {time.time() - t0:.0f} s)",
                  flush=True)


if __name__ == "__main__":
    main()
