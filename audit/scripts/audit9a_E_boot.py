"""[exp-Audit9a] fork E: own re-derivation of the round-7 own-rollout test-evaluation intervals (rounds/07 §10 erratum).

Own code (not e3_eval.panel / metrics.stat): reads the SAVED per-call test/val scores (results/method_own/eval/scores/*.npz
for the own rows; results/own/audit/runs/all40/<fold>/<det>/seed<s>/ for the baselines), the fold files, and the
episode meta (meta_json inside cache/e3/features/c1/*.npz; asserts gpu == '1'). Nothing is fitted except the
2-parameter Platt + task-prior calibration on the saved val scores (my own re-implementation of the registered formula),
needed for the 'pooled with prior' rows.

Definitions (from the docstring of src/method_own/metrics.py and e3_eval.py, re-implemented):
  window c = min(L, max(1, ceil(q * limit_calls))), score = running max over calls 0..c-1
  same-task AUROC: failure x at-risk success (L >= max(1, ceil(q*limit))) of the same task inside one fold unit; probe
  rows' windows tie-snapped at 1e-6 over the fold's whole test set; ties 0.5; ratio of pair sums.
  pooled: all failure x success pairs within a unit (fold x suite), q = .25, raw windows, no at-risk restriction.
  bootstrap: 'task' = tasks resampled with replacement within the suite (multiplicity weights; pooled: pair (t,u)
  weighted m_t m_u, diagonal m_t); 'scene' = scenes resampled within task (pair (g,h!=g) weighted w_g w_h, diagonal w_g).
  Four-suite mean per draw; differences paired inside a draw; seed means = mean of the three seeds' statistics per draw.
Schemes: 'coupled' = rep_common.boot_weights(gt, 2000, 20261118) in every suite (registered; checks my implementation),
  'own<r>' = my own independent draws per suite (seed 9a000 + 100 r + suite index), r = 0..N-1.

  CUDA_VISIBLE_DEVICES="" nice -n 15 env/bin/python -B scripts/audit9a_E_boot.py [--runs 20]
Output: scratch/audit9a/E_boot.json
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "scratch/audit9a/E_boot.json"
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]   # e3_eval.SUITES order (mean is order-free)
FOLDS = [f"{p}_{k}" for p in ("seen", "unseen") for k in range(5)]
BASE = {"actprobe": "full", "safe_mlp": "safe_mlp", "safe_lstm": "safe_lstm"}
OURS = ["stac_single", "all_gbt", "all_stack"]
B = 2000


def load_npz_scores(path):
    z = np.load(path, allow_pickle=False)
    off, vals = z["off"], z["values"]
    out = defaultdict(dict)
    for j, (k, f) in enumerate(zip(z["keys"], z["fold"])):
        out[str(f)][str(k)] = np.asarray(vals[off[j]:off[j + 1]], float)
    return dict(out)


def load_meta(uids):
    idx = {r["uid"]: r for r in json.loads((RUN / "cache/e3/features/index.json").read_text())["episodes"]}
    M = {}
    for u in uids:
        r = idx[u]
        with np.load(RUN / "cache/e3/features" / f"c{r['campaign']}" / f"{r['stem']}.npz", allow_pickle=False) as z:
            m = json.loads(str(z["meta_json"]))
        assert m["uid"] == u
        M[u] = dict(label=int(m["label"]), L=int(m["n_calls"]), limit=int(m["limit_calls"]), task=m["task"],
                    suite=m["suite"], scene=f"{m['task']}|init{m['init']}", gpu=str(m["gpu"]), campaign=m["campaign"])
    return M


def snap(v, tol=1e-6):
    o = np.argsort(v, kind="stable")
    sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]
    out = np.empty_like(v)
    out[o] = first
    return out


def win(S, ids, M, q):
    return np.array([float(np.max(S[i][:min(M[i]["L"], max(1, math.ceil(q * M[i]["limit"])))])) for i in ids])


def prior_scores(Sf, fx, M):
    from sklearn.linear_model import LogisticRegression
    n, fl = defaultdict(int), defaultdict(int)
    for i in fx["train"]:
        n[M[i]["task"]] += 1
        fl[M[i]["task"]] += M[i]["label"]
    glob = sum(fl.values()) / max(sum(n.values()), 1)

    def lg_pr(t):
        p = (fl[t] + 1) / (n[t] + 2) if n[t] else glob
        return math.log(p / (1 - p))
    val = fx["val"]
    v = win(Sf, val, M, 0.25)
    y = np.array([M[i]["label"] for i in val])
    off = np.array([lg_pr(M[i]["task"]) for i in val])
    sd = float(np.std(v)) or 1.0
    m = LogisticRegression(C=1e6, max_iter=2000).fit(np.column_stack([v / sd, off]), y)
    a, b = m.coef_[0]
    return {i: lg_pr(M[i]["task"]) * b + a * Sf[i] / sd + m.intercept_[0] for i in fx["test"]}


def cmp(a, b):
    d = a[:, None] - b[None, :]
    return np.where(d > 0, 1.0, np.where(d == 0, 0.5, 0.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=20)
    a = ap.parse_args()
    t0 = time.time()
    folds = {f: json.loads((RUN / f"results/own/audit/folds/all40/{f}.json").read_text()) for f in FOLDS}
    uids = sorted({i for fx in folds.values() for p in ("train", "val", "test") for i in fx[p]})
    M = load_meta(uids)
    gpu_ok = all(m["gpu"] == "1" for m in M.values())
    print(f"meta {len(M)} episodes, all gpu '1': {gpu_ok}, campaigns {sorted({m['campaign'] for m in M.values()})} "
          f"({time.time() - t0:.0f} s)", flush=True)
    assert gpu_ok
    # ---- scores {row: {fold: {uid: per-call array}}}
    rows = {n: load_npz_scores(RUN / f"results/method_own/eval/scores/{n}.npz") for n in OURS}
    for nm, det in BASE.items():
        per = {s: {} for s in range(3)}
        for f in FOLDS:
            for s in range(3):
                p = RUN / f"results/own/audit/runs/all40/{f}/{det}/seed{s}"
                d = {}
                for pre in ("", "val_"):
                    eps = json.loads((p / f"{pre}episodes.json").read_text())
                    z = np.load(p / f"{pre}scores.npz")
                    for j, e in enumerate(eps):
                        d[e["audit_id"]] = np.asarray(z[f"episode_{j}"], float)
                per[s][f] = d
        for s in range(3):
            rows[f"{nm}_seed{s}"] = per[s]
        rows[nm] = {f: {i: np.mean([per[s][f][i] for s in range(3)], 0) for i in per[0][f]} for f in FOLDS}
    # input check: ensemble = saved ens npz
    chk = {}
    for nm in BASE:
        sv = load_npz_scores(RUN / f"results/method_own/eval/scores/{nm}_ens.npz")
        chk[nm] = max(float(np.max(np.abs(sv[f][i] - rows[nm][f][i]))) for f in sv for i in sv[f])
    print("ens vs saved npz max abs diff", chk, f"({time.time() - t0:.0f} s)", flush=True)
    probe = lambda r: any(r == b or r.startswith(b + "_") for b in BASE)  # noqa: E731
    # ---- per-row window values on test ids
    Wst, Wpool, Wprior = {}, {}, {}
    for r, S in rows.items():
        for f in FOLDS:
            ids = folds[f]["test"]
            v = win(S[f], ids, M, 0.25)
            Wpool[(r, f)] = dict(zip(ids, v))
            Wst[(r, f)] = dict(zip(ids, snap(v) if probe(r) else v))
            Sp = prior_scores(S[f], folds[f], M)
            Wprior[(r, f)] = dict(zip(ids, win(Sp, ids, M, 0.25)))
    print(f"windows + priors done ({time.time() - t0:.0f} s)", flush=True)
    # ---- structures per (prot, suite)
    cells = {}
    for prot in ("seen", "unseen"):
        fl = [f for f in FOLDS if f.startswith(prot)]
        for s in SUITES:
            units = [(f, [i for i in folds[f]["test"] if M[i]["suite"] == s]) for f in fl]
            scenes = sorted({M[i]["scene"] for _, ids in units for i in ids},
                            key=lambda g: (g.rsplit("|init", 1)[0], int(g.rsplit("|init", 1)[1])))
            six = {g: j for j, g in enumerate(scenes)}
            tasks = sorted({M[i]["task"] for _, ids in units for i in ids})
            tix = {t: j for j, t in enumerate(tasks)}
            gt = np.array([tix[g.rsplit("|init", 1)[0]] for g in scenes])
            cells[(prot, s)] = dict(units=units, scenes=scenes, six=six, tasks=tasks, tix=tix, gt=gt)
    # ---- pair-sum tensors per (row, prot, suite) for same-task q .25, pooled raw, pooled prior
    def st_blocks(r, cell):
        out = []
        for f, ids in cell["units"]:
            v = np.array([Wst[(r, f)][i] for i in ids])
            y = np.array([M[i]["label"] for i in ids])
            L = np.array([M[i]["L"] for i in ids])
            raw = np.array([max(1, math.ceil(0.25 * M[i]["limit"])) for i in ids])
            risk = L >= raw
            tk = np.array([M[i]["task"] for i in ids])
            sc = np.array([cell["six"][M[i]["scene"]] for i in ids])
            for t in sorted(set(tk)):
                Fm = np.flatnonzero((tk == t) & (y == 1))
                Sm = np.flatnonzero((tk == t) & (y == 0) & risk)
                if not len(Fm) or not len(Sm):
                    continue
                gs = sorted(set(sc[Fm]) | set(sc[Sm]))
                ix = {g: j for j, g in enumerate(gs)}
                U = np.zeros((len(gs), len(gs)))
                N = np.zeros_like(U)
                C = cmp(v[Fm], v[Sm])
                gF = np.array([ix[g] for g in sc[Fm]])
                gS = np.array([ix[g] for g in sc[Sm]])
                np.add.at(U, (gF[:, None], gS[None, :]), C)
                np.add.at(N, (gF[:, None], gS[None, :]), 1.0)
                out.append((cell["tix"][t], np.array(gs), U, N))
        return out

    def pool_blocks(Wd, r, cell):
        out = []
        for f, ids in cell["units"]:
            v = np.array([Wd[(r, f)][i] for i in ids])
            y = np.array([M[i]["label"] for i in ids])
            sc = np.array([cell["six"][M[i]["scene"]] for i in ids])
            Fm, Sm = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
            gs = sorted(set(sc))
            ix = {g: j for j, g in enumerate(gs)}
            U = np.zeros((len(gs), len(gs)))
            N = np.zeros_like(U)
            C = cmp(v[Fm], v[Sm])
            gF = np.array([ix[g] for g in sc[Fm]])
            gS = np.array([ix[g] for g in sc[Sm]])
            np.add.at(U, (gF[:, None], gS[None, :]), C)
            np.add.at(N, (gF[:, None], gS[None, :]), 1.0)
            gsa = np.array(gs)
            tg = cell["gt"][gsa]
            nt = len(cell["tasks"])
            A = np.zeros((len(gs), nt))
            A[np.arange(len(gs)), tg] = 1.0
            out.append((gsa, U, N, A.T @ U @ A, A.T @ N @ A))
        return out

    allrows = list(rows)
    blocks = {}
    for r in allrows:
        for key, cell in cells.items():
            blocks[(r, "run25") + key] = st_blocks(r, cell)
            blocks[(r, "paper") + key] = pool_blocks(Wpool, r, cell)
            blocks[(r, "paper_prior") + key] = pool_blocks(Wprior, r, cell)
    print(f"blocks done ({time.time() - t0:.0f} s)", flush=True)

    def quad(Wg, U):
        dU = np.diag(U)
        return Wg @ dU + ((Wg @ (U - np.diag(dU))) * Wg).sum(1)

    def stats(r, metric, key, Wi, Wt):
        """point, boot_scene (B,), boot_task (B,) in %"""
        bl = blocks[(r, metric) + key]
        num = den = 0.0
        ni, di, nt_, dt_ = (np.zeros(Wi.shape[0]) for _ in range(4))
        if metric == "run25":
            for ti, gs, U, N in bl:
                num += U.sum()
                den += N.sum()
                W = Wi[:, gs]
                ni += quad(W, U)
                di += quad(W, N)
                nt_ += Wt[:, ti] * U.sum()
                dt_ += Wt[:, ti] * N.sum()
        else:
            for gs, U, N, Ut, Nt in bl:
                num += U.sum()
                den += N.sum()
                W = Wi[:, gs]
                ni += quad(W, U)
                di += quad(W, N)
                nt_ += quad(Wt, Ut)
                dt_ += quad(Wt, Nt)
        return 100 * num / den, 100 * ni / di, 100 * nt_ / dt_

    def draws(scheme, key, ri):
        cell = cells[key]
        gt = cell["gt"]
        if scheme in ("coupled", "perm"):
            sys.path.insert(0, str(RUN / "scripts"))
            import rep_common as RC
            W = RC.boot_weights(gt, B, 20261118)
            Wi = W["init"]
            # task weights per task (columns = tasks), from the per-scene task-multiplicity matrix
            first = [int(np.flatnonzero(gt == j)[0]) for j in range(len(cell["tasks"]))]
            Wt = W["task"][:, first]
            si = SUITES.index(key[1])
            if scheme == "perm" and si:   # [exp-Boot]'s 2,000-draw column: registered draws, independent order
                p = np.random.default_rng(20261121 + si).permutation(B)
                Wi, Wt = Wi[p], Wt[p]
            return Wi, Wt
        si = SUITES.index(key[1])
        rng = np.random.default_rng(0x9A000 + 100 * ri + si)
        Wi = np.zeros((B, len(gt)))
        for t in np.unique(gt):
            ix = np.flatnonzero(gt == t)
            Wi[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=B)
        nt = len(cell["tasks"])
        Wt = rng.multinomial(nt, np.full(nt, 1 / nt), size=B).astype(float)
        return Wi, Wt

    base_rows = OURS + list(BASE)
    QUANT = []   # (name, row, metric, ref, refmetric)
    for row in base_rows + ["actprobe_seedmean", "safe_mlp_seedmean", "safe_lstm_seedmean"]:
        for ref in base_rows + ["actprobe_seedmean", "safe_mlp_seedmean", "safe_lstm_seedmean"]:
            if ref == row:
                continue
            for m, mr in (("run25", "run25"), ("paper", "paper"), ("paper_prior", "paper"), ("paper_prior", "paper_prior")):
                QUANT.append((f"{row}|{m}|{ref}|{mr}", row, m, ref, mr))
    for row in base_rows + ["actprobe_seedmean", "safe_mlp_seedmean", "safe_lstm_seedmean"]:
        for m in ("run25", "paper", "paper_prior"):
            QUANT.append((f"{row}|{m}", row, m, None, None))

    def one_scheme(scheme, ri):
        res = {}
        for prot in ("seen", "unseen"):
            per_suite = {}
            for s in SUITES:
                Wi, Wt = draws(scheme, (prot, s), ri)
                d = {}
                for r in allrows:
                    for m in ("run25", "paper", "paper_prior"):
                        d[(r, m)] = stats(r, m, (prot, s), Wi, Wt)
                for b in BASE:
                    for m in ("run25", "paper", "paper_prior"):
                        xs = [d[(f"{b}_seed{k}", m)] for k in range(3)]
                        d[(f"{b}_seedmean", m)] = tuple(np.mean([x[j] for x in xs], 0) for j in range(3))
                per_suite[s] = d
            for name, row, m, ref, mr in QUANT:
                pts, bs, bt = [], [], []
                for s in SUITES:
                    x = per_suite[s][(row, m)]
                    if ref is None:
                        pts.append(x[0]); bs.append(x[1]); bt.append(x[2])
                    else:
                        y = per_suite[s][(ref, mr)]
                        pts.append(x[0] - y[0]); bs.append(x[1] - y[1]); bt.append(x[2] - y[2])
                ms, mt = np.mean(bs, 0), np.mean(bt, 0)
                res[f"{prot}|{name}"] = dict(point=float(np.mean(pts)),
                                             scene=[float(np.percentile(ms[np.isfinite(ms)], 2.5)),
                                                    float(np.percentile(ms[np.isfinite(ms)], 97.5))],
                                             task=[float(np.percentile(mt[np.isfinite(mt)], 2.5)),
                                                   float(np.percentile(mt[np.isfinite(mt)], 97.5))])
        return res

    out = dict(meta=dict(date=time.strftime("%Y-%m-%d %H:%M:%S"), n_eps=len(M), all_gpu1=gpu_ok, ens_check=chk,
                         runs=a.runs, B=B, seeds="0x9A000 + 100 r + suite index (SUITES order)"),
               schemes={})
    out["schemes"]["coupled"] = one_scheme("coupled", 0)
    print(f"coupled done ({time.time() - t0:.0f} s)", flush=True)
    out["schemes"]["perm"] = one_scheme("perm", 0)
    for r in range(a.runs):
        out["schemes"][f"own{r}"] = one_scheme("own", r)
        print(f"own{r} done ({time.time() - t0:.0f} s)", flush=True)
        OUT.write_text(json.dumps(out))
    OUT.write_text(json.dumps(out))
    print("written", OUT, f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
