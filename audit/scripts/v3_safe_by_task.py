"""v3 item S (docs/plan/PLAN_1223_V3.md section 4). EXPLORATORY: proposed after the earlier results were seen.

SAFE-LSTM (configuration lstm_encoded_mean, the stored reproduction of audit/scripts/safeown_g4_analyze.py) against
STAC-Single (SAFE's compute_stac_metrics_single on the stored actions, exec_horizon = replan_steps) on SAFE's own
pi0-FAST x LIBERO-10 rollouts, by split (SAFE seed 0, 1, 2), evaluation set (val_seen, val_unseen) and task.
No model is trained; only stored per-call scores and stored actions are read.

Scoring (as in the existing reproduction): per-rollout score = max(s[:task_min_step]) (SAFE's falert_early cut);
pair value h = 1 if failure score > success score, 0.5 if equal (exact equality, as sklearn's roc_auc_score and
the existing within_auc), 0 otherwise. AUROC = mean of h over the pairs.

Outputs (all in --out-dir):
  safe_by_task.csv          rows per split x set x task + summary rows (pooled, same_task, cross_task, macro)
  safe_decomposition.csv    Delta_pool = w * Delta_same + (1 - w) * Delta_cross per split x set, means over splits
  task5_check.csv           task 5 rollouts in splits 0 and 1: STAC-Single and SAFE-LSTM. The STAC-Single columns are
                            identical by construction (the score needs no training and task_min_step is computed over
                            all 500 rollouts, so it does not depend on the split); they are not an independent check
  sensitivity.csv           (a) common window of the first W calls, (b) task-equal macro, (c) leave-one-task-out
  bootstrap.csv             2,000 resamples of rollout ids within task x outcome (same id = same weight in all splits)
  repro_check.csv           comparison with results/safe_own/g4_lstm/g4_per_seed.csv
  run_info.json             inputs (sha256), parameters, timings, and how often the task-equal macro of a resample
                            averages over fewer tasks than the point estimate (macro_task_set_by_draw)
Usage: python -I -B v3_safe_by_task.py --data-dir D --cfg-dir C --g4-csv G --out-dir O [--nboot 2000] [--window 29]
       [--stac-variant raw|rmean]   (rmean: not pre-specified; repro_check.csv then compares against the raw values)
"""
import argparse, hashlib, json, os, sys, time
import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_safeimport import load_meta_rollouts, safe_split, safe_falert, compute_stac_metrics_single  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--data-dir", required=True)
ap.add_argument("--cfg-dir", required=True)
ap.add_argument("--g4-csv", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--nboot", type=int, default=2000)
ap.add_argument("--rng-seed", type=int, default=20261118)
ap.add_argument("--window", type=int, default=29)
ap.add_argument("--stac-variant", choices=["raw", "rmean"], default="raw",
                help="raw = the project's STAC-Single (pre-specified); rmean = its running mean, the variant that\n                     reproduces SAFE's published numbers (step-5 check; NOT pre-specified)")
args = ap.parse_args()
os.makedirs(args.out_dir, exist_ok=True)
T0 = time.time()
SPLITS, SETS = [0, 1, 2], ["val_seen", "val_unseen"]
CFG = os.path.basename(args.cfg_dir.rstrip("/"))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


meta, rolls = load_meta_rollouts(args.data_dir)
by_idx = {int(r.mp4_path): r for r in rolls}
mby = {m["idx"]: m for m in meta}
desc = {m["task_id"]: m["task_description"] for m in meta}
TMS = {r.task_id: r.task_min_step for r in rolls}


def stac_series(idx):
    a = torch.from_numpy(np.load(os.path.join(args.data_dir, "rollouts", f"r{idx:04d}.npz"))["actions"].astype(np.float32))
    v = compute_stac_metrics_single(a, mby[idx]["replan_steps"]).numpy()
    if args.stac_variant == "rmean":  # SAFE loader's <metric>_rmean (failure_prob/data/pizero_fast.py:85)
        v = np.cumsum(v) / (np.arange(len(v)) + 1)
    return v


STAC = {m["idx"]: stac_series(m["idx"]) for m in meta}

# ---------------------------------------------------------------- load splits and stored SAFE-LSTM per-call scores
D = {}  # (split, set) -> dict of arrays / lists
for s in SPLITS:
    sp = safe_split(rolls, s)
    z = np.load(os.path.join(args.cfg_dir, f"scores_seed{s}.npz"))
    for st in SETS:
        idx = z[f"{st}_idx"]; L = z[f"{st}_len"]; flat = z[f"{st}_scores"]
        assert list(idx) == [int(r.mp4_path) for r in sp[st]], "split mismatch"
        off = np.concatenate([[0], np.cumsum(L)])
        ser = [flat[off[i]:off[i + 1]] for i in range(len(L))]
        R = [by_idx[int(i)] for i in idx]
        assert all(len(x) == len(r.hidden_states) for x, r in zip(ser, R))
        D[(s, st)] = dict(idx=np.array([int(i) for i in idx]), rolls=R, lstm=ser, stac=[STAC[int(i)] for i in idx],
                          lab=np.array([1 - r.episode_success for r in R]), task=np.array([r.task_id for r in R]),
                          tms=np.array([r.task_min_step for r in R]))


def cut(series, ends):
    return np.array([float(np.max(x[:e])) for x, e in zip(series, ends)])


def hmat(sc, lab):
    f, s = sc[lab == 1], sc[lab == 0]
    return (f[:, None] > s[None, :]).astype(float) + 0.5 * (f[:, None] == s[None, :])


class Pairs:
    """All failure x success pairs of one split x set, for two methods at one window."""

    def __init__(self, d, ends, keep=None):
        k = np.ones(len(d["lab"]), bool) if keep is None else keep
        self.lab, self.task, self.idx = d["lab"][k], d["task"][k], d["idx"][k]
        sel = [i for i in range(len(k)) if k[i]]
        self.cl = cut([d["lstm"][i] for i in sel], ends[k])
        self.cs = cut([d["stac"][i] for i in sel], ends[k])
        F, S = self.lab == 1, self.lab == 0
        self.tf, self.ts = self.task[F], self.task[S]
        self.if_, self.is_ = self.idx[F], self.idx[S]
        self.same = self.tf[:, None] == self.ts[None, :]
        self.Hl, self.Hs = hmat(self.cl, self.lab), hmat(self.cs, self.lab)
        self.tasks = np.unique(self.task)

    def summary(self, wf=None, ws=None):
        """weighted (or unweighted) sums -> dict of AUROCs / pair counts."""
        W = np.ones(self.same.shape) if wf is None else wf[:, None] * ws[None, :]
        out = {}
        for nm, M in [("pooled", np.ones_like(self.same)), ("same_task", self.same), ("cross_task", ~self.same)]:
            den = (W * M).sum()
            out[nm] = dict(n=den, l=(W * M * self.Hl).sum() / den if den > 0 else np.nan,
                           s=(W * M * self.Hs).sum() / den if den > 0 else np.nan)
        pt = {}
        for t in self.tasks:
            M = (self.tf[:, None] == t) & (self.ts[None, :] == t)
            den = (W * M).sum()
            pt[int(t)] = dict(n=den, l=(W * M * self.Hl).sum() / den if den > 0 else np.nan,
                              s=(W * M * self.Hs).sum() / den if den > 0 else np.nan)
        out["per_task"] = pt
        ok = [v for v in pt.values() if v["n"] > 0]
        out["macro"] = dict(n=len(ok), l=float(np.mean([v["l"] for v in ok])) if ok else np.nan,
                            s=float(np.mean([v["s"] for v in ok])) if ok else np.nan)
        return out


timing = {}
# ---------------------------------------------------------------- main table (per-task minimal window)
t1 = time.time()
P = {k: Pairs(d, d["tms"]) for k, d in D.items()}
rows, dec = [], []
near_ties = []
for (s, st), p in P.items():
    d = D[(s, st)]
    sm = p.summary()
    npool, nsame = sm["pooled"]["n"], sm["same_task"]["n"]
    for t in p.tasks:
        v = sm["per_task"][int(t)]
        mk = p.task == t
        rows.append(dict(split=s, eval_set=st, row_type="task", task_id=int(t), task_description=desc[int(t)],
                         task_min_step=int(TMS[int(t)]), n_fail=int(p.lab[mk].sum()), n_success=int((1 - p.lab[mk]).sum()),
                         n_pairs=int(v["n"]), share_of_same_task_pairs=v["n"] / nsame if nsame else np.nan,
                         share_of_pooled_pairs=v["n"] / npool,
                         auroc_safe_lstm=v["l"], auroc_stac_single=v["s"],
                         delta=(v["l"] - v["s"]) if v["n"] > 0 else np.nan))
    for nm in ["pooled", "same_task", "cross_task"]:
        v = sm[nm]
        rows.append(dict(split=s, eval_set=st, row_type=nm, task_id=np.nan, task_description=np.nan, task_min_step=np.nan,
                         n_fail=int(p.lab.sum()), n_success=int((1 - p.lab).sum()), n_pairs=int(v["n"]),
                         share_of_same_task_pairs=(1.0 if nm == "same_task" else (np.nan if nm == "cross_task" else np.nan)),
                         share_of_pooled_pairs=v["n"] / npool, auroc_safe_lstm=v["l"], auroc_stac_single=v["s"],
                         delta=v["l"] - v["s"]))
    v = sm["macro"]
    rows.append(dict(split=s, eval_set=st, row_type="macro_task_equal", task_id=np.nan, task_description=np.nan,
                     task_min_step=np.nan, n_fail=int(p.lab.sum()), n_success=int((1 - p.lab).sum()), n_pairs=int(nsame),
                     share_of_same_task_pairs=np.nan, share_of_pooled_pairs=np.nan, auroc_safe_lstm=v["l"],
                     auroc_stac_single=v["s"], delta=v["l"] - v["s"]))
    w = nsame / npool
    dp = sm["pooled"]["l"] - sm["pooled"]["s"]; ds = sm["same_task"]["l"] - sm["same_task"]["s"]
    dc = sm["cross_task"]["l"] - sm["cross_task"]["s"]
    rec = w * ds + (1 - w) * dc
    dec.append(dict(split=str(s), eval_set=st, n_pairs_pooled=int(npool), n_pairs_same_task=int(nsame),
                    n_pairs_cross_task=int(npool - nsame), w_same_task=w, share_cross_task=1 - w,
                    auroc_safe_lstm_pooled=sm["pooled"]["l"], auroc_stac_single_pooled=sm["pooled"]["s"],
                    auroc_safe_lstm_same=sm["same_task"]["l"], auroc_stac_single_same=sm["same_task"]["s"],
                    auroc_safe_lstm_cross=sm["cross_task"]["l"], auroc_stac_single_cross=sm["cross_task"]["s"],
                    delta_pooled=dp, delta_same=ds, delta_cross=dc, w_delta_same=w * ds, one_minus_w_delta_cross=(1 - w) * dc,
                    reconstructed_delta_pooled=rec, identity_residual=dp - rec))
    for nm, sc in [("safe_lstm", p.cl), ("stac_single", p.cs)]:
        f, su = sc[p.lab == 1], sc[p.lab == 0]
        dd = np.abs(f[:, None] - su[None, :])
        near_ties.append(dict(split=s, eval_set=st, method=nm, exact_ties=int((dd == 0).sum()),
                              ties_within_1e6_nonzero=int(((dd > 0) & (dd <= 1e-6)).sum())))
bt = pd.DataFrame(rows)
dec = pd.DataFrame(dec)
# means over splits (computed per split first, then averaged)
mean_rows = []
for st in SETS:
    q = bt[(bt.eval_set == st) & bt.row_type.isin(["pooled", "same_task", "cross_task", "macro_task_equal"])]
    for nm, g in q.groupby("row_type", sort=False):
        mean_rows.append(dict(split="mean", eval_set=st, row_type=nm, n_fail=g.n_fail.mean(), n_success=g.n_success.mean(),
                              n_pairs=g.n_pairs.mean(), share_of_same_task_pairs=g.share_of_same_task_pairs.mean(),
                              share_of_pooled_pairs=g.share_of_pooled_pairs.mean(), auroc_safe_lstm=g.auroc_safe_lstm.mean(),
                              auroc_stac_single=g.auroc_stac_single.mean(), delta=g.delta.mean()))
bt["split"] = bt["split"].astype(str)
bt = pd.concat([bt, pd.DataFrame(mean_rows)], ignore_index=True)
bt.insert(0, "config", CFG)
bt.insert(1, "window", "task_min_step")
bt.to_csv(os.path.join(args.out_dir, "safe_by_task.csv"), index=False, float_format="%.10g")
num = [c for c in dec.columns if c not in ("split", "eval_set")]
extra = []
for st in SETS:
    g = dec[dec.eval_set == st]
    m = g[num].mean(); m["split"] = "mean"; m["eval_set"] = st
    m["identity_residual"] = m["delta_pooled"] - (m["w_delta_same"] + m["one_minus_w_delta_cross"])
    m["reconstructed_delta_pooled"] = np.nan  # w * Delta_same of means is not the mean of products; see residual
    extra.append(m)
    if st == "val_unseen":
        g2 = g[g.split != "1"]
        m2 = g2[num].mean(); m2["split"] = "mean_without_split1"; m2["eval_set"] = st
        m2["identity_residual"] = np.nan; m2["reconstructed_delta_pooled"] = np.nan
        extra.append(m2)
dec = pd.concat([dec, pd.DataFrame(extra)], ignore_index=True)
dec.insert(0, "config", CFG)
dec.to_csv(os.path.join(args.out_dir, "safe_decomposition.csv"), index=False, float_format="%.10g")
pd.DataFrame(near_ties).to_csv(os.path.join(args.out_dir, "ties.csv"), index=False)
timing["main_table_s"] = time.time() - t1

# ---------------------------------------------------------------- reproduction check against the stored G4 table
g4 = pd.read_csv(args.g4_csv)
g4 = g4[g4.config == CFG]
rc = []
for (s, st), p in P.items():
    sm = p.summary()
    r = g4[(g4.seed == s) & (g4.split == st)].iloc[0]
    # SAFE's own metric function on the same scores (sklearn roc_curve + auc)
    lg = safe_falert({st: D[(s, st)]["rolls"]}, {st: D[(s, st)]["lstm"]}, "l")
    lgs = safe_falert({st: D[(s, st)]["rolls"]}, {st: D[(s, st)]["stac"]}, "s")
    for name, ours, theirs in [("pooled_safe_lstm", sm["pooled"]["l"], r.a_pooled_auc_check),
                               ("pooled_safe_lstm_vs_safe_metric_fn", sm["pooled"]["l"], lg[f"falert_early_roc_auc/l_{st}"]),
                               ("pooled_safe_lstm_vs_logged", sm["pooled"]["l"], r.a_falert_early_logged),
                               ("pooled_stac_single", sm["pooled"]["s"], r.e_stac_pooled_check),
                               ("pooled_stac_single_vs_safe_metric_fn", sm["pooled"]["s"], lgs[f"falert_early_roc_auc/s_{st}"]),
                               ("same_task_safe_lstm", sm["same_task"]["l"], r.c_within_pairweighted),
                               ("same_task_stac_single", sm["same_task"]["s"], r.e_stac_within),
                               ("n_same_task_pairs", sm["same_task"]["n"], r.c_n_within_pairs),
                               ("n_pooled_pairs", sm["pooled"]["n"], r.n_pairs),
                               ("delta_pooled", sm["pooled"]["l"] - sm["pooled"]["s"], r.e_diff_pooled),
                               ("delta_same_task", sm["same_task"]["l"] - sm["same_task"]["s"], r.e_diff_within)]:
        rc.append(dict(split=s, eval_set=st, quantity=name, v3=float(ours), stored=float(theirs),
                       abs_diff=abs(float(ours) - float(theirs))))
pd.DataFrame(rc).to_csv(os.path.join(args.out_dir, "repro_check.csv"), index=False, float_format="%.12g")

# ---------------------------------------------------------------- task 5 in splits 0 and 1
t5 = []
ids0 = set(D[(0, "val_unseen")]["idx"][D[(0, "val_unseen")]["task"] == 5]) | set(D[(0, "val_seen")]["idx"][D[(0, "val_seen")]["task"] == 5])
ids1 = set(D[(1, "val_unseen")]["idx"][D[(1, "val_unseen")]["task"] == 5]) | set(D[(1, "val_seen")]["idx"][D[(1, "val_seen")]["task"] == 5])


def where(s, i):
    for st in SETS:
        d = D[(s, st)]
        j = np.where(d["idx"] == i)[0]
        if len(j):
            return st, int(j[0])
    return None, None


for i in sorted(ids0 & ids1):
    st0, j0 = where(0, i); st1, j1 = where(1, i)
    e = TMS[5]
    # STAC-Single does not depend on the split (no training; T_task over all 500 rollouts): s0 and s1 are the same
    # computation repeated, so the STAC columns of task5_check.csv are identical by construction, not a test
    s0 = stac_series(i); s1 = stac_series(i)
    l0 = D[(0, st0)]["lstm"][j0]; l1 = D[(1, st1)]["lstm"][j1]
    t5.append(dict(rollout_id=int(i), success=int(mby[i]["episode_success"]), set_split0=st0, set_split1=st1,
                   stac_single_split0=float(np.max(s0[:e])), stac_single_split1=float(np.max(s1[:e])),
                   stac_single_diff=float(np.max(s0[:e]) - np.max(s1[:e])),
                   stac_single_series_max_abs_diff=float(np.max(np.abs(s0 - s1))),
                   stac_single_used_split0=float(np.max(D[(0, st0)]["stac"][j0][:e])),
                   stac_single_used_split1=float(np.max(D[(1, st1)]["stac"][j1][:e])),
                   safe_lstm_split0=float(np.max(l0[:e])), safe_lstm_split1=float(np.max(l1[:e])),
                   safe_lstm_diff=float(np.max(l0[:e]) - np.max(l1[:e]))))
t5 = pd.DataFrame(t5)
t5.to_csv(os.path.join(args.out_dir, "task5_check.csv"), index=False, float_format="%.10g")

# ---------------------------------------------------------------- sensitivity (a)-(c), point estimates
W = args.window
min_calls = min(m["n_calls"] for m in meta)
sens = []
PW = {k: Pairs(d, np.full(len(d["lab"]), W)) for k, d in D.items()}
for lbl, PP in [("task_min_step", P), (f"first_{W}_calls", PW)]:
    for (s, st), p in PP.items():
        sm = p.summary()
        for nm in ["pooled", "same_task", "cross_task", "macro"]:
            v = sm[nm]
            sens.append(dict(analysis="window" if nm != "macro" else "macro_task_equal", window=lbl, split=str(s), eval_set=st,
                             left_out_task=np.nan, metric=nm, n_pairs_or_tasks=float(v["n"]),
                             auroc_safe_lstm=v["l"], auroc_stac_single=v["s"], delta=v["l"] - v["s"]))
# (c) leave one task out (dropped in every split where it is in the set); per split, then mean over splits
for st in SETS:
    alltasks = sorted(set(np.concatenate([D[(s, st)]["task"] for s in SPLITS])))
    for t in alltasks:
        for s in SPLITS:
            d = D[(s, st)]
            keep = d["task"] != t
            p = Pairs(d, d["tms"], keep)
            sm = p.summary()
            for nm in ["pooled", "same_task"]:
                v = sm[nm]
                sens.append(dict(analysis="leave_one_task_out", window="task_min_step", split=str(s), eval_set=st,
                                 left_out_task=int(t), metric=nm, n_pairs_or_tasks=float(v["n"]),
                                 auroc_safe_lstm=v["l"], auroc_stac_single=v["s"],
                                 delta=(v["l"] - v["s"]) if v["n"] > 0 else np.nan))
sens = pd.DataFrame(sens)
mrows = []
for keys, g in sens.groupby(["analysis", "window", "eval_set", "left_out_task", "metric"], dropna=False, sort=False):
    gg = g[np.isfinite(g.delta)]
    mrows.append(dict(analysis=keys[0], window=keys[1], split="mean", eval_set=keys[2], left_out_task=keys[3], metric=keys[4],
                      n_pairs_or_tasks=gg.n_pairs_or_tasks.mean(), auroc_safe_lstm=gg.auroc_safe_lstm.mean(),
                      auroc_stac_single=gg.auroc_stac_single.mean(), delta=gg.delta.mean(), n_splits_used=len(gg)))
sens["n_splits_used"] = np.nan
sens = pd.concat([sens, pd.DataFrame(mrows)], ignore_index=True)
sens.insert(0, "status", "sensitivity")
sens.to_csv(os.path.join(args.out_dir, "sensitivity.csv"), index=False, float_format="%.10g")

# ---------------------------------------------------------------- (d) bootstrap
t2 = time.time()
ids = np.array([m["idx"] for m in meta]); pos = {int(i): k for k, i in enumerate(ids)}
cells = {}
for m in meta:
    cells.setdefault((m["task_id"], 1 - int(m["episode_success"])), []).append(pos[m["idx"]])
cell_keys = sorted(cells)
NB = args.nboot
Wt = np.zeros((NB, len(ids)))  # weight of each rollout id in each resample; shared by every split and set
rng = np.random.default_rng(args.rng_seed)
for b in range(NB):
    for ck in cell_keys:  # cells in sorted (task, failure) order; draw n_c ids with replacement
        c = np.asarray(cells[ck])
        np.add.at(Wt[b], c[rng.integers(0, len(c), len(c))], 1.0)
MACRO_DROP = {}  # (tag, split, set) -> (NB, n_tasks_with_pairs) bool: task has pairs at the point but none in the draw


def bstats(PP, tag):
    out = {}
    for (s, st), p in PP.items():
        wf_all = Wt[:, [pos[int(i)] for i in p.if_]]; ws_all = Wt[:, [pos[int(i)] for i in p.is_]]
        Wb = wf_all[:, :, None] * ws_all[:, None, :]  # (NB, nf, ns)
        for nm, M in [("pooled", np.ones_like(p.same)), ("same_task", p.same), ("cross_task", ~p.same)]:
            den = (Wb * M).sum((1, 2))
            with np.errstate(invalid="ignore", divide="ignore"):
                l = (Wb * (M * p.Hl)).sum((1, 2)) / den; sv = (Wb * (M * p.Hs)).sum((1, 2)) / den
            out[(tag, nm, "delta", s, st)] = l - sv
            out[(tag, nm, "safe_lstm", s, st)] = l
            out[(tag, nm, "stac_single", s, st)] = sv
            if nm == "same_task":
                out[(tag, "w_same_task", "w", s, st)] = den / (Wb.sum((1, 2)))
        # macro over tasks with both classes present in the draw
        ml, ms, drop = [], [], []
        for t in p.tasks:
            M = (p.tf[:, None] == t) & (p.ts[None, :] == t)
            if not M.any():
                continue
            den = (Wb * M).sum((1, 2))
            drop.append(den == 0)
            with np.errstate(invalid="ignore", divide="ignore"):
                ml.append((Wb * (M * p.Hl)).sum((1, 2)) / den); ms.append((Wb * (M * p.Hs)).sum((1, 2)) / den)
        ml, ms = np.array(ml), np.array(ms)
        MACRO_DROP[(tag, s, st)] = np.array(drop).T
        out[(tag, "macro", "delta", s, st)] = np.nanmean(ml, 0) - np.nanmean(ms, 0)
    return out


BS = {}
BS.update(bstats(P, "task_min_step"))
BS.update(bstats(PW, f"first_{W}_calls"))
brow = []
pt_all = {}
for (s, st), p in P.items():
    sm = p.summary()
    for nm in ["pooled", "same_task", "cross_task"]:
        pt_all[("task_min_step", nm, "delta", s, st)] = sm[nm]["l"] - sm[nm]["s"]
    pt_all[("task_min_step", "w_same_task", "w", s, st)] = sm["same_task"]["n"] / sm["pooled"]["n"]
    pt_all[("task_min_step", "macro", "delta", s, st)] = sm["macro"]["l"] - sm["macro"]["s"]
for (s, st), p in PW.items():
    sm = p.summary()
    for nm in ["pooled", "same_task", "cross_task"]:
        pt_all[(f"first_{W}_calls", nm, "delta", s, st)] = sm[nm]["l"] - sm[nm]["s"]
    pt_all[(f"first_{W}_calls", "w_same_task", "w", s, st)] = sm["same_task"]["n"] / sm["pooled"]["n"]
    pt_all[(f"first_{W}_calls", "macro", "delta", s, st)] = sm["macro"]["l"] - sm["macro"]["s"]
keys = sorted({k[:3] for k in pt_all})
for tag, nm, q in keys:
    for st in SETS:
        for agg, sp_ in [("per_split_0", [0]), ("per_split_1", [1]), ("per_split_2", [2]), ("mean", [0, 1, 2]),
                         ("mean_without_split1", [0, 2])]:
            if agg == "mean_without_split1" and st != "val_unseen":
                continue
            v = np.mean([BS[(tag, nm, q, s, st)] for s in sp_], 0)
            v_ok = v[np.isfinite(v)]
            pe = float(np.mean([pt_all[(tag, nm, q, s, st)] for s in sp_]))
            brow.append(dict(status="sensitivity", window=tag, metric=nm, quantity=q, eval_set=st, aggregate=agg,
                             point=pe, ci_lo=float(np.percentile(v_ok, 2.5)) if len(v_ok) else np.nan,
                             ci_hi=float(np.percentile(v_ok, 97.5)) if len(v_ok) else np.nan,
                             boot_mean=float(np.mean(v_ok)) if len(v_ok) else np.nan, n_valid=int(len(v_ok)), n_boot=NB))
pd.DataFrame(brow).to_csv(os.path.join(args.out_dir, "bootstrap.csv"), index=False, float_format="%.10g")
timing["bootstrap_s"] = time.time() - t2
timing["total_s"] = time.time() - T0

def macro_drop_summary(tag="task_min_step"):
    """Share of the resamples in which the task-equal macro averages over fewer tasks than at the point estimate
    (a task with same-task pairs loses all its failures or all its successes in the draw)."""
    res = {}
    for st in SETS:
        anyd = np.zeros(NB, bool)
        per = {}
        for s in SPLITS:
            dm = MACRO_DROP[(tag, s, st)]
            p = P[(s, st)]
            tw = [int(t) for t in p.tasks if ((p.tf[:, None] == t) & (p.ts[None, :] == t)).any()]
            anyd |= dm.any(1)
            per[str(s)] = dict(n_tasks_with_pairs=len(tw), share_draws_some_task_dropped=float(dm.any(1).mean()),
                               max_tasks_dropped=int(dm.sum(1).max()),
                               share_draws_dropped_by_task={str(t): float(dm[:, k].mean()) for k, t in enumerate(tw)})
        res[st] = dict(window=tag, n_boot=NB, share_draws_some_task_dropped_in_any_split=float(anyd.mean()),
                       per_split=per)
    return res


inputs = {"meta.jsonl": os.path.join(args.data_dir, "meta.jsonl"), "g4_per_seed.csv": args.g4_csv}
for s in SPLITS:
    inputs[f"scores_seed{s}.npz"] = os.path.join(args.cfg_dir, f"scores_seed{s}.npz")
info = dict(config=CFG, stac_variant=args.stac_variant, nboot=NB, rng_seed=args.rng_seed, window=W, min_n_calls_all_rollouts=int(min_calls),
            task_min_step={int(k): int(v) for k, v in sorted(TMS.items())},
            min_task_min_step=int(min(TMS.values())),
            bootstrap_cells=[[int(a), int(b), len(cells[(a, b)])] for a, b in cell_keys],
            n_rollouts_actions_hashed=len(meta),
            actions_sha256_of_concat=hashlib.sha256(b"".join(
                bytes.fromhex(sha256(os.path.join(args.data_dir, "rollouts", f"r{m['idx']:04d}.npz"))) for m in meta)).hexdigest(),
            inputs_sha256={k: sha256(v) for k, v in inputs.items()}, timing_s=timing,
            task5_stac_identical=bool((t5.stac_single_diff == 0).all()) if len(t5) else None,
            task5_n_common=int(len(t5)),
            task5_stac_note="identical by construction: STAC-Single needs no training and task_min_step uses all 500 "
                            "rollouts, so the split does not enter; not an independent check",
            macro_task_set_by_draw=macro_drop_summary())
json.dump(info, open(os.path.join(args.out_dir, "run_info.json"), "w"), indent=1)
print(json.dumps({k: info[k] for k in ["timing_s", "task5_n_common", "task5_stac_identical", "min_task_min_step", "min_n_calls_all_rollouts"]}))
print(dec.round(4).to_string())
