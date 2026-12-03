"""[exp-Boot] Panel bootstrap of the round-7 test evaluation (results/method_own/eval) re-drawn from SAVED scores, under
three draw schemes; nothing is fitted except the 2-parameter Platt + task-prior calibration of e3_eval.with_prior
(prior scores are not saved; refitted on the saved val scores with the registered code, as the auditor did).

The driver loads the saved per-call scores (results/method_own/eval/scores/*.npz for the four own rows; the J7 seed
score files via e3_eval.base_scores for the baselines; the rep_probes cache for the replicate panel), the fold files and
the episode meta, and calls the library function e3_eval.panel() (view 'all' only) with metrics.Boot replaced by a
scheme-aware subclass. e3_eval.main() is never called (import only; its __main__ guard was checked).

Schemes (per (protocol, suite) cell of the panel; the all40 cell keeps the registered draws in every scheme):
  coupled      the registered draws: rep_common.boot_weights(gt, 2000, BOOT_SEED) in every suite (as e3_eval)
  perm         independent per suite with per-suite draws UNCHANGED: suite i > 0 uses the registered 2,000 draws in an
               independent random order (permutation seed PERM_SEED + i; libero_10 keeps the identity), so the per-suite
               interval is identical by construction and the four-suite mean combines draws of different indices
  fresh<r>     independent per suite, fresh draws: boot_weights(gt, 2000, FRESH_SEED + 1000 r + i), r = 0..19
Within a cell all rows share the draw (paired differences), and the seed-mean rows average the three seeds' statistic
inside every draw (e3_eval.panel code path).

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/boot_run.py [--n-fresh 20] [--procs 4]
Output: scratch/boot/runs.pkl ({scheme: {'panel': view-all panel, 'replicate': view-all replicate, 'cells': draw
fingerprints}}), scratch/boot/run_meta.json.
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_eval as E  # noqa: E402  (import only: main() is behind the __main__ guard)
import rep_common as RC  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import store as ST  # noqa: E402

OUTD = RUN / "scratch/boot"
EV = RUN / "results/method_own/eval"
PERM_SEED = 20261121
FRESH_SEED = 20261121 + 500000
ORIG_BOOT = MO.Boot
G = {}          # globals shared with forked workers


def fp(a):
    return hashlib.md5(np.ascontiguousarray(a).tobytes()).hexdigest()[:12]


class SchemeBoot(ORIG_BOOT):
    def __init__(self, scene_task, n_boot=MO.N_BOOT, seed=MO.BOOT_SEED):
        super().__init__(scene_task, n_boot, seed)
        assert n_boot == 2000 and seed == MO.BOOT_SEED, (n_boot, seed)   # the panel's registered call
        suites = sorted({G["task_suite"][t] for t in scene_task.values()})
        scheme = G["scheme"]
        tasks = sorted(set(scene_task.values()))
        gt = np.array([self.tix[scene_task[g]] for g in self.scenes])
        note = dict(suites=suites, n_tasks=len(tasks), n_scenes=len(self.scenes), scheme=scheme)
        if len(suites) == 1 and scheme != "coupled":
            si = E.SUITES.index(suites[0])
            if scheme == "perm":
                if si:
                    p = np.random.default_rng(PERM_SEED + si).permutation(self.B)
                    self.Wi, self.Wt = self.Wi[p], self.Wt[p]
            else:
                r = int(scheme[5:])
                W = RC.boot_weights(gt, n_boot, FRESH_SEED + 1000 * r + si)
                self.Wi, self.Wt = W["init"], W["task"]
        first = [int(np.flatnonzero(gt == j)[0]) for j in range(len(tasks))]
        note.update(task_fp=fp(self.Wt[:, first]), scene_fp=fp(self.Wi))
        G["cells"].append(note)


def load_all():
    t0 = time.time()
    ST.set_lock([], name="none (boot_run: read-only re-draw of the saved test evaluation)")
    idx, _ = ST.index()
    eps_all = {r["uid"]: ST.episode(r["uid"]) for r in idx}
    assert all(e["gpu"] == "1" for e in eps_all.values())
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    # keep the meta only (panel reads label, length, limit_calls, task, scene, suite, campaign)
    eps_all = {u: {k: v for k, v in e.items() if not isinstance(v, np.ndarray)} for u, e in eps_all.items()}
    ST._CACHE.clear()
    folds = E.build_folds()
    lock, _ = PR.load(RUN / "cache/e3/protocol")
    locked = set(lock["locked_uids"])
    rows = {n: E.load_scores(EV / "scores" / f"{n}.npz") for n in E.OURS}
    checks = {}
    for nm, det in E.BASE.items():
        bs = E.base_scores(det, folds)
        rows[nm] = E.pick(bs, "ens")
        for s in E.SEEDS:
            rows[f"{nm}_seed{s}"] = E.pick(bs, f"s{s}")
        saved = E.load_scores(EV / "scores" / f"{nm}_ens.npz")
        d = max(float(np.max(np.abs(saved[f][i] - rows[nm][f][i]))) for f in saved for i in saved[f])
        same_keys = all(set(saved[f]) == set(rows[nm][f]) for f in saved) and set(saved) == set(rows[nm])
        checks[f"{nm}_ens: saved npz vs mean of the J7 seed files"] = dict(max_abs_diff=d, same_keys=same_keys)
    rp_ok = E.rep_ok_marker()
    rep_saved = {}
    for nm in E.BASE:
        sv = E.load_scores(EV / "scores" / f"{nm}_ens_replicates.npz")
        rc = E.rep_probe_scores(nm, folds, "ens")
        rep_saved[nm] = max(float(np.max(np.abs(sv[f][i] - rc[f][i]))) for f in sv for i in sv[f])
    checks["replicate ens: saved npz vs rep_probes cache (max abs diff)"] = rep_saved
    checks["rep_ok_marker"] = rp_ok
    task_suite = {e["task"]: e["suite"] for e in eps_all.values()}
    G.update(eps_all=eps_all, folds=folds, locked=locked, rows=rows, rp_ok=rp_ok, inE=inE, task_suite=task_suite)
    print(f"loaded {len(eps_all)} episodes, {len(rows)} rows ({time.time() - t0:.0f} s)", flush=True)
    return checks


def one(scheme):
    t0 = time.time()
    G["scheme"] = scheme
    G["cells"] = []
    MO.Boot = SchemeBoot
    E.VIEWS = ["all"]
    R, rep = E.panel(G["rows"], G["folds"], G["eps_all"], G["locked"], G["rp_ok"], G["inE"], log=lambda m: None)
    keep = {row: {prot: d[prot]["all"] for prot in d if "all" in d[prot]} for row, d in R.items()}
    krep = {row: (x["all"] if isinstance(x, dict) and "all" in x else x) for row, x in rep.items()}
    return scheme, dict(panel=keep, replicate=krep, cells=G["cells"], seconds=round(time.time() - t0, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-fresh", type=int, default=20)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--only", default=None, help="comma list of schemes (debug)")
    a = ap.parse_args()
    OUTD.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    checks = load_all()
    schemes = ["coupled", "perm"] + [f"fresh{r}" for r in range(a.n_fresh)]
    if a.only:
        schemes = a.only.split(",")
    out = {}
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(a.procs, 4, len(schemes))) as pool:
        for s, res in pool.imap_unordered(one, schemes):
            out[s] = res
            print(f"  {s}: {res['seconds']} s ({time.time() - t0:.0f} s elapsed)", flush=True)
    tag = "" if not a.only else "_" + a.only.replace(",", "_")
    with open(OUTD / f"runs{tag}.pkl", "wb") as fh:
        pickle.dump(out, fh)
    meta = dict(date=time.strftime("%Y-%m-%d %H:%M:%S"), schemes=schemes, perm_seed=PERM_SEED, fresh_seed=FRESH_SEED,
                boot_seed=MO.BOOT_SEED, n_boot=MO.N_BOOT, checks=checks, seconds=round(time.time() - t0, 1))
    (OUTD / f"run_meta{tag}.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
