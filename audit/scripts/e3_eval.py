"""[exp-E3] Full evaluation of the variants promoted by DR-E2 (all_gbt, all_stack) on the TEST folds of our own SmolVLA
rollouts (rule DR-E1 (6)), once. PREPARED by [exp-E3], EXTENDED by [exp-E3c] before any test number existed
(original: scratch/e3c/orig/e3_eval.py; the list of changes is at the end of this docstring).

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/e3_eval.py --dry-run-guard            checks only (no fit, no test outcome is read)
  nice -n 15 python -B scripts/e3_eval.py --selftest                 code path on DEVELOPMENT parts as pseudo-folds
                                                                     (lock guard ON, pseudo baselines; scratch output)
  nice -n 15 python -B scripts/e3_eval.py --token <HEAD short hash>  THE run (refused if results/method_own/eval/
                                                                     RESULT.json exists: one run only; a crashed run
                                                                     is resumed with the SAME token: row scores already
                                                                     saved in eval/scores/ are loaded, not refitted)

Guards (all modes): run token = current HEAD commit (read from .git); both valid sets and the protocol built on the
complete data; J7_COMPLETE present in results/own/audit/runs (the retrained ActProbe / SAFE probes on the valid own
rollouts); the folds rebuilt here (src/method_own/folds.py) equal results/own/audit/folds/all40 (the probes' folds).
Folds: the own-audit folds of the four suites, all40 union (5 seen, 5 unseen), test parts INCLUDING the locked ones.
Roles (as scripts/m_eval.py): fit on train (campaign-1 episodes of all four suites), selection / calibration on val,
evaluation on test; every episode is a test episode once per protocol. LIBERO-10 campaign-2 replicates of a test
scene are scored by the model of the fold whose test part holds the scene (seen protocol; unseen: its task).
Rows: all_gbt, all_stack (promoted), STAC-Single, lookup table, gate + timer, and the baselines ActProbe (full),
SAFE-MLP, SAFE-LSTM (results/own/audit/runs/all40/<fold>/<det>/seed{0,1,2}; main row = seed ensemble = mean of the
three seeds' per-call scores; '<det>_seed<k>' = one seed; '<det>_seedmean' = mean over the three seeds of the
statistic, recomputed per bootstrap draw).
Views: 'all' test episodes; by EPISODE: 'locked' = episodes of the lock (never read by any development run: test
episodes of seen_4 / unseen_4 extended to their scenes and tasks, so 160 test episodes of each other fold are locked
too) / 'other' = the rest; by FOLD: 'lockfold' = test parts of seen_4 / unseen_4 / 'otherfolds' = folds 0-3. Pairs
are formed inside one fold and one view.
Metrics (per suite, and 'mean4' = mean of the four suites, intervals from the mean per bootstrap draw):
  run25 / run50   same-task still-running AUROC at q = .25 / .50 (src/method_own/metrics.py); learned probes'
                  window scores tie-snapped at 1e-6 over the fold's test set before within-task ranking (cv_lib
                  convention for float32 sigmoid outputs, incl. the seed ensemble); unsnapped value = run*_exact.
  paper           pooled AUROC at q = .25, window = ceil(q * the suite's step limit) (cohort T_g; raw scores).
  paper_prior     the same on Platt(logit task prior of train + a * score / sd + c), fitted on the fold's val.
  paper_official  pooled AUROC with the released code's window (ceil(.25 * max length of the task among the unit's
                  episodes), 'taskmax'); for the all40 cell of one fold this is result.json's auc_official_testfold_q25.
  intervals       'scene' = scenes resampled within task, 'task' = tasks resampled (rep_common.boot_weights, 2,000
                  draws, MO.Boot); differences paired inside every draw. Pooled-pair weights: pair of scenes g != h
                  w_g w_h, same scene w_g; task level: different tasks m_t m_u, same task m_t (metrics.stat rule).
  far_sd / far_max per-task false-alarm spread (alpha .15, tau from val successes, alarms on test).
  replicate       LIBERO-10 exact replicates (rep_common set E), seen folds: same-task ('all'), matched pairs inside
                  a scene ('within'), between scenes, within - between; baselines from results/rep_probes/cache only
                  when results/rep_probes carries REBUILT_FROM_VALID.txt (else 'not available'). Tie rule for probes
                  as above (snap over the fold's replicate episodes).
  frontier        DR-M5 (src/method_own/frontier.py procedure): per suite (units = the folds restricted to the suite;
                  parameters on val, evaluated on test), mean of the four suites per draw = primary; differences A - B
                  over realised loss 3-12 %, at 5 % and at 10 %, for gate + timer + X alarm against gate + timer +
                  {ActProbe, SAFE-LSTM, SAFE-MLP, STAC-Single} alarm and gate + timer; scene- and task-level
                  intervals (aggregation by (fold, scene) column; draw 0 = point; task draws stratified into
                  test-holding / validation-only tasks where a view has validation-only tasks, i.e. the unseen fold
                  views; draws without a test success are left out and counted); all five views. The original
                  script's pooled-over-suites frontier (40 tasks in one setting) is kept as 'frontier_pooled' (view
                  'all', task draws). Seed-mean frontier of a baseline = mean of its three seeds' curves per draw.
Out: results/method_own/eval/{RESULT.json, eval.md, scores/<row>.npz, RUN_STARTED.json}.

CHANGES BY [exp-E3c] (2026-11-20, before any test number; the original is scratch/e3c/orig/e3_eval.py):
  (1) every row's per-call scores (val, test, campaign-2 replicates) saved to eval/scores/ (the report needs no second
      scoring); a crashed run resumes from them with the same token; (2) references of the differences: + SAFE-MLP,
      SAFE-LSTM and the baselines' seed means; seed-mean rows; (3) probes' within-task tie snapping (the audited
      cv_lib convention; the original compared float32 sigmoid outputs exactly); (4) intervals on the pooled metric
      (with and without prior) and the official-window pooled metric; (5) views by fold added to the views by
      episode; (6) replicate panel: task-level intervals, within - between, views, seed rows; (7) frontier per suite
      with the four-suite mean (as the development screen, rule DR-M5), scene-level intervals, all views, against
      SAFE-MLP too; the original pooled frontier kept; (8) row fitting / frontier cells in up to 3 worker processes.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402
import warnings  # noqa: E402

warnings.filterwarnings("ignore", message="Mean of empty slice")         # frontier.curve on an all-NaN draw
warnings.filterwarnings("ignore", message="invalid value encountered in scalar divide")

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_screen as SC  # noqa: E402
import opv_analysis2 as A2  # noqa: E402
from method_own import decision as DC  # noqa: E402
from method_own import folds as FO  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import valid as VD  # noqa: E402
from method_own import variants as VR  # noqa: E402

OUT = RUN / "results/method_own/eval"
RUNS = RUN / "results/own/audit/runs"
OURS = ["stac_single", "lookup", "all_gbt", "all_stack"]
BASE = {"actprobe": "full", "safe_mlp": "safe_mlp", "safe_lstm": "safe_lstm"}
SEEDS = [0, 1, 2]
SUITES = FO.SUITES
VIEWS = ["all", "locked", "other", "lockfold", "otherfolds"]
REFS = ["stac_single", "actprobe", "actprobe_seedmean", "safe_mlp", "safe_mlp_seedmean", "safe_lstm",
        "safe_lstm_seedmean"]
FR_REFS = ["actprobe", "safe_lstm", "safe_mlp", "stac_single", "gate_timer"]
TIE_TOL = 1e-6
N_PROC = 3
INF = math.inf


def is_probe(row):
    return any(row == b or row.startswith(b + "_") for b in BASE)


def snap(v, tol=TIE_TOL):
    """cv_lib.snap (copied): sorted scores with consecutive gaps <= tol merged into one tie group (value = group min)."""
    if tol <= 0 or len(v) == 0:
        return v
    o = np.argsort(v, kind="stable")
    sv = v[o]
    gid = np.concatenate([[0], np.cumsum(np.diff(sv) > tol)])
    first = sv[np.searchsorted(gid, gid)]
    out = np.empty_like(v)
    out[o] = first
    return out


# ------------------------------------------------------------------------------------------------ guards
def head_commit():
    ref = (RUN / ".git/HEAD").read_text().strip()
    if ref.startswith("ref: "):
        p = RUN / ".git" / ref[5:]
        if p.exists():
            return p.read_text().strip()
        for line in (RUN / ".git/packed-refs").read_text().splitlines():
            if line.endswith(" " + ref[5:]):
                return line.split()[0]
    return ref


def rep_ok_marker():
    rp = RUN / "results/rep_probes/REBUILT_FROM_VALID.txt"
    return rp.exists() and "partial" not in rp.read_text().lower() and \
        all((RUN / "results/rep_probes/cache" / REP_CACHE[r]).exists() for r in REP_CACHE)


RESUME_PATHS = ["scripts/e3_eval.py", "scripts/e3_screen.py", "src/method_own", "scripts/opv_analysis2.py",
                "scripts/opv_analysis.py", "scripts/rep_common.py"]


def resume_ok(token):
    """A resumed run (RUN_STARTED.json present) accepts its own token when it is an ancestor of HEAD and none of the
    evaluation code changed since (other agents commit to this repository)."""
    import subprocess
    anc = subprocess.run(["git", "-C", str(RUN), "merge-base", "--is-ancestor", token, "HEAD"]).returncode == 0
    same = subprocess.run(["git", "-C", str(RUN), "diff", "--quiet", token, "--"] + RESUME_PATHS).returncode == 0
    clean = subprocess.run(["git", "-C", str(RUN), "diff", "--quiet", "HEAD", "--"] + RESUME_PATHS).returncode == 0
    return anc and same and clean


def guards(token, need_j7=True, resuming=False):
    msgs = []
    full = head_commit()
    if token is not None:
        if resuming and not full.startswith(token):
            assert resume_ok(token), f"resume: token {token} is not an ancestor of HEAD {full} with unchanged evaluation code"
            msgs.append(f"run token {token} (RESUMED at HEAD {full}; evaluation code unchanged since the token)")
        else:
            assert len(token) >= 7 and full.startswith(token), f"run token {token} is not HEAD {full}"
            msgs.append(f"run token {token} = HEAD {full}")
    for c in (1, 2):
        i = VD.valid_info(c)
        assert i["complete"], f"campaign{c}_valid incomplete"
    lock, devd = PR.load(RUN / "cache/e3/protocol")
    assert devd["info"]["n_keys_present"] == devd["info"]["planned"], "protocol not built on complete data"
    msgs.append(f"valid sets complete; protocol keys md5 {devd['info']['keys_md5']}; lock {len(lock['locked_uids'])} episodes")
    j7 = (RUNS / "J7_COMPLETE").exists()
    msgs.append(f"J7_COMPLETE {'present' if j7 else 'ABSENT'}")
    if need_j7:
        assert j7, "results/own/audit/runs/J7_COMPLETE is absent: the retrained baselines are not complete"
    rp_ok = rep_ok_marker()
    msgs.append(f"results/rep_probes rebuilt from valid data: {rp_ok} (baseline matched pairs {'on' if rp_ok else 'not available'})")
    return lock, devd, msgs, j7, rp_ok


def build_folds():
    recs = VD.records(1)
    E = {r["uid"]: dict(suite=r["bench"], task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                        label=int(not r["success"]), group=f"{r['task']}|init{r['init']}") for r in recs}
    per_suite, _ = FO.all_folds(E)
    folds = {}
    for prot in ("seen", "unseen"):
        for k in range(5):
            f = f"{prot}_{k}"
            folds[f] = {p: sorted(i for s in SUITES for i in per_suite[s][f][p]) for p in ("train", "val", "test")}
    ref = RUN / "results/own/audit/folds/all40"
    for f, fx in folds.items():
        j = json.loads((ref / f"{f}.json").read_text())
        assert all(sorted(j[p]) == fx[p] for p in ("train", "val", "test")), f"fold {f} differs from the probes' fold file"
    return folds


# ------------------------------------------------------------------------------------------------ scores
def c2_of_test(test_ids, eps_all, prot):
    """campaign-2 LIBERO-10 replicates belonging to the test part (seen: same scene; unseen: same task)."""
    sc = {eps_all[i]["scene"] for i in test_ids}
    tk = {eps_all[i]["task"] for i in test_ids}
    return sorted(u for u, e in eps_all.items() if e["campaign"] == 2 and
                  ((e["scene"] in sc) if prot == "seen" else (e["task"] in tk)))


_G = {}     # globals shared with forked workers


def our_scores(name, folds, eps_all, twin=None):
    """{fold: {uid: per-call score}} for val, test (campaign 1) and the test part's campaign-2 replicates."""
    out = {}
    for f, fx in folds.items():
        prot, k = f.split("_")
        v = VR.make(name)
        ctx = SC.Ctx(prot, int(k), twin)
        v.fit([eps_all[i] for i in fx["train"]], ctx)
        tgt = fx["val"] + fx["test"] + c2_of_test(fx["test"], eps_all, prot)
        sc = v.score([SC.strip(eps_all[i]) for i in tgt], ctx)
        out[f] = {}
        for i, s in zip(tgt, sc):
            s = np.asarray(s, float)
            assert s.shape == (eps_all[i]["n_calls"],) and np.isfinite(s).all(), (name, f, i)
            out[f][i] = s
    return out


def _our_worker(name):
    c0 = time.process_time()
    S = our_scores(name, _G["folds"], _G["eps_all"])
    return name, S, time.process_time() - c0


def base_scores(det, folds):
    out = {}
    for f, fx in folds.items():
        d = {}
        for split, pre in (("test", ""), ("val", "val_")):
            per_seed = []
            for s in SEEDS:
                p = RUNS / "all40" / f / det / f"seed{s}"
                eps = json.loads((p / f"{pre}episodes.json").read_text())
                z = np.load(p / f"{pre}scores.npz")
                per_seed.append({e["audit_id"]: np.asarray(z[f"episode_{j}"], float) for j, e in enumerate(eps)})
            ids = fx[split]
            assert all(set(ids) <= set(ps) for ps in per_seed), (det, f, split, "missing episodes")
            for i in ids:
                d[i] = dict(ens=np.mean([ps[i] for ps in per_seed], 0), **{f"s{s}": per_seed[j][i] for j, s in enumerate(SEEDS)})
        out[f] = d
    return out


REP_CACHE = {"actprobe": "scores_full.npz", "safe_mlp": "scores_safe_mlp.npz", "safe_lstm": "scores_safe_lstm_tf32emu.npz"}
REP_DIR = [RUN / "results/rep_probes/cache"]


def rep_probe_scores(row, folds, which="ens"):
    """Per-call scores of the LIBERO-10 replicates from the REBUILT results/rep_probes cache (format of
    rep_decomp.load_probe: keys, off, seed0..2, fold = the fold model that scored the scene); {fold: {uid: score}};
    which = 'ens' (mean of the three seeds' per-call scores) or 's<k>'."""
    z = np.load(REP_DIR[0] / REP_CACHE[row], allow_pickle=False)
    off = z["off"]
    seeds = {s: z[f"seed{s}"] for s in SEEDS}
    out = defaultdict(dict)
    for i, k in enumerate(z["keys"]):
        lo, hi = int(off[i]), int(off[i + 1])
        f = str(z["fold"][i])
        assert f in folds, (row, f)
        x = np.mean([seeds[s][lo:hi] for s in SEEDS], 0) if which == "ens" else np.asarray(seeds[int(which[1:])][lo:hi], float)
        out[f][str(k)] = x
    return dict(out)


def pick(scores, which=None):
    return {f: {i: (v[which] if which else v) for i, v in d.items()} for f, d in scores.items()}


def save_scores(path, S):
    keys, fl, arrs = [], [], []
    for f in sorted(S):
        for i in sorted(S[f]):
            keys.append(i)
            fl.append(f)
            arrs.append(np.asarray(S[f][i], float))
    off = np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, keys=np.array(keys, dtype=str), fold=np.array(fl, dtype=str), off=off,
                        values=np.concatenate(arrs) if arrs else np.zeros(0))
    os.replace(tmp, path)


def load_scores(path):
    z = np.load(path, allow_pickle=False)
    out = defaultdict(dict)
    off = z["off"]
    vals = z["values"]
    for j, (k, f) in enumerate(zip(z["keys"], z["fold"])):
        out[str(f)][str(k)] = np.asarray(vals[off[j]:off[j + 1]], float)
    return dict(out)


# ------------------------------------------------------------------------------------------------ metrics
def with_prior(scores_f, fx, eps_all):
    """Platt with the task prior, fitted on val: logit(prior_train(task)) + a * window max(q .25) + c."""
    from sklearn.linear_model import LogisticRegression
    n, f_ = defaultdict(int), defaultdict(int)
    for i in fx["train"]:
        n[eps_all[i]["task"]] += 1
        f_[eps_all[i]["task"]] += eps_all[i]["label"]
    glob = sum(f_.values()) / max(sum(n.values()), 1)
    pr = lambda t: (f_[t] + 1) / (n[t] + 2) if n[t] else glob  # noqa: E731
    lg = lambda p: math.log(p / (1 - p))  # noqa: E731
    val = fx["val"]
    v = MO.window([scores_f[i] for i in val], MO.cut([eps_all[i] for i in val], 0.25)[0])
    y = np.array([eps_all[i]["label"] for i in val])
    off = np.array([lg(pr(eps_all[i]["task"])) for i in val])
    sd = float(np.std(v)) or 1.0
    m = LogisticRegression(C=1e6, max_iter=2000).fit(np.column_stack([v / sd, off]), y)
    a, b = m.coef_[0]
    return {i: lg(pr(eps_all[i]["task"])) * b + a * scores_f[i] / sd + m.intercept_[0] for i in scores_f}


def view_ids(ids, view, locked, f, lockfold_suffix):
    if view == "all":
        return list(ids)
    if view in ("locked", "other"):
        return [i for i in ids if (i in locked) == (view == "locked")]
    lf = f.endswith(lockfold_suffix)
    if view == "lockfold":
        return list(ids) if lf else []
    return [] if lf else list(ids)


def task_of_scene(g):
    return g.rsplit("|init", 1)[0]


def same_task_blocks(units, q):
    """units: list of (window values array, eps list). metrics.pair_sums with precomputed window values."""
    blocks = []
    for v, eps in units:
        y = np.array([int(e["label"]) for e in eps])
        L = np.array([e["length"] for e in eps])
        _, raw = MO.cut(eps, q)
        risk = L >= raw
        tasks = np.array([e["task"] for e in eps])
        scn = np.array([e["scene"] for e in eps])
        for t in sorted(set(tasks)):
            m = tasks == t
            F = np.flatnonzero(m & (y == 1))
            S = np.flatnonzero(m & (y == 0) & risk)
            if not len(F) or not len(S):
                continue
            scenes = sorted(set(scn[F]) | set(scn[S]))
            ix = {g: j for j, g in enumerate(scenes)}
            gF = np.array([ix[g] for g in scn[F]])
            gS = np.array([ix[g] for g in scn[S]])
            M = MO.cmp(v[F], v[S])
            G = len(scenes)
            U = np.zeros((G, G))
            N = np.zeros((G, G))
            np.add.at(U, (gF[:, None], gS[None, :]), M)
            np.add.at(N, (gF[:, None], gS[None, :]), 1.0)
            blocks.append(dict(task=t, scenes=scenes, U=U, N=N))
    return blocks


def pooled_stat(units, boot):
    """Pooled (paper) AUROC over all failure-success pairs of every unit (cross-task), units: list of (window values,
    eps); point and, if boot, scene / task bootstrap arrays (%)."""
    num = den = 0.0
    B = boot.B if boot else 0
    ni, di, nt, dt = (np.zeros(B) for _ in range(4))
    for v, eps in units:
        y = np.array([int(e["label"]) for e in eps])
        F, S = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
        if not len(F) or not len(S):
            continue
        M = MO.cmp(v[F], v[S])
        num += M.sum()
        den += M.size
        if not boot:
            continue
        scn = np.array([e["scene"] for e in eps])
        scenes = sorted(set(scn))
        ix = {g: j for j, g in enumerate(scenes)}
        gF = np.array([ix[g] for g in scn[F]])
        gS = np.array([ix[g] for g in scn[S]])
        G = len(scenes)
        U = np.zeros((G, G))
        N = np.zeros((G, G))
        np.add.at(U, (gF[:, None], gS[None, :]), M)
        np.add.at(N, (gF[:, None], gS[None, :]), 1.0)
        gi = np.array([boot.six[g] for g in scenes])
        W = boot.Wi[:, gi]
        dU, dN = np.diag(U), np.diag(N)
        Uo, No = U - np.diag(dU), N - np.diag(dN)
        ni += W @ dU + ((W @ Uo) * W).sum(1)
        di += W @ dN + ((W @ No) * W).sum(1)
        tl = sorted({task_of_scene(g) for g in scenes})
        tx = {t: j for j, t in enumerate(tl)}
        A = np.zeros((G, len(tl)))
        A[np.arange(G), [tx[task_of_scene(g)] for g in scenes]] = 1.0
        Ut, Nt = A.T @ U @ A, A.T @ N @ A
        first = [next(j for j, g in enumerate(scenes) if task_of_scene(g) == t) for t in tl]
        Wt = boot.Wt[:, gi[first]]
        dUt, dNt = np.diag(Ut), np.diag(Nt)
        nt += Wt @ dUt + ((Wt @ (Ut - np.diag(dUt))) * Wt).sum(1)
        dt += Wt @ dNt + ((Wt @ (Nt - np.diag(dNt))) * Wt).sum(1)
    out = dict(value=100 * num / den if den else math.nan, pairs=int(den))
    if boot:
        with np.errstate(invalid="ignore", divide="ignore"):
            out["boot_scene"], out["boot_task"] = 100 * ni / di, 100 * nt / dt
    return out


def official_pooled(units_scores):
    """Released code's q-AUC ('taskmax' window: ceil(.25 * max length of the task among the unit's episodes))."""
    up = pp = 0.0
    for sc, eps in units_scores:
        tmax = defaultdict(int)
        for e in eps:
            tmax[e["task"]] = max(tmax[e["task"]], e["length"])
        L = np.array([e["length"] for e in eps])
        c = np.minimum(np.array([max(1, math.ceil(0.25 * tmax[e["task"]])) for e in eps]), L)
        v = MO.window(sc, c)
        u, p = MO.u_pairs(v, np.array([int(e["label"]) for e in eps]))
        up += u
        pp += p
    return 100 * up / pp if pp else math.nan


METRIC_BOOT = {"run25": ("_bs25", "_bt25"), "run50": ("_bs50", "_bt50"), "paper": ("_bsP", "_btP"),
               "paper_prior": ("_bsPP", "_btPP")}


def window_tables(rows_scores, folds, eps_all, prior):
    """{(row, fold, q): (raw {uid: v}, snapped {uid: v})} on the fold's test ids (snap over the whole test fold),
    and {(row, fold): {uid: v}} prior-score windows (q .25)."""
    Wv, Wp = {}, {}
    for row, S in rows_scores.items():
        for f, fx in folds.items():
            ids = fx["test"]
            eps = [eps_all[i] for i in ids]
            for q in MO.QS:
                v = MO.window([S[f][i] for i in ids], MO.cut(eps, q)[0])
                vs = snap(v) if is_probe(row) else v
                Wv[(row, f, q)] = (dict(zip(ids, v)), dict(zip(ids, vs)))
            if prior:
                Sp = prior[(row, f)]
                Wp[(row, f)] = dict(zip(ids, MO.window([Sp[i] for i in ids], MO.cut(eps, 0.25)[0])))
    return Wv, Wp


def panel(rows_scores, folds, eps_all, locked, rp_ok, inE, lockfold_suffix=f"_{PR.LOCK_FOLD}", rep_rows=None,
          log=print):
    """rows_scores: {row: {fold: {uid: score}}}. Returns (panel, replicate)."""
    R = {}
    t0 = time.time()
    prior = {(row, f): with_prior(S[f], folds[f], eps_all) for row, S in rows_scores.items() for f in folds}
    Wv, Wp = window_tables(rows_scores, folds, eps_all, prior)
    log(f"  panel: windows and priors ({time.time() - t0:.0f} s)")
    for prot in ("seen", "unseen"):
        fl = [f for f in folds if f.startswith(prot)]
        for view in VIEWS:
            for s in SUITES + ["all40"]:
                units = []
                for f in fl:
                    ids = [i for i in view_ids(folds[f]["test"], view, locked, f, lockfold_suffix)
                           if s == "all40" or eps_all[i]["suite"] == s]
                    if ids:
                        units.append((f, ids))
                if not units:
                    continue
                scene_task = {eps_all[i]["scene"]: eps_all[i]["task"] for _, ids in units for i in ids}
                bt = MO.Boot(scene_task)
                for row, S in rows_scores.items():
                    cell = R.setdefault(row, {}).setdefault(prot, {}).setdefault(view, {})
                    c = dict(n_eps=sum(len(ids) for _, ids in units),
                             n_fail=int(sum(eps_all[i]["label"] for _, ids in units for i in ids)))
                    for q in MO.QS:
                        k = int(q * 100)
                        un = [(np.array([Wv[(row, f, q)][1][i] for i in ids]), [eps_all[i] for i in ids]) for f, ids in units]
                        st = MO.stat(same_task_blocks(un, q), "all", bt)
                        c[f"run{k}"], c[f"run{k}_pairs"] = st["value"], st["pairs"]
                        c[f"_bs{k}"], c[f"_bt{k}"] = st["boot_scene"], st["boot_task"]
                        if is_probe(row):
                            ue = [(np.array([Wv[(row, f, q)][0][i] for i in ids]), [eps_all[i] for i in ids]) for f, ids in units]
                            c[f"run{k}_exact"] = MO.stat(same_task_blocks(ue, q), "all")["value"]
                    bb = bt if s != "all40" else None
                    up = pooled_stat([(np.array([Wv[(row, f, 0.25)][0][i] for i in ids]), [eps_all[i] for i in ids])
                                      for f, ids in units], bb)
                    c["paper"], c["paper_pairs"] = up["value"], up["pairs"]
                    pp = pooled_stat([(np.array([Wp[(row, f)][i] for i in ids]), [eps_all[i] for i in ids])
                                      for f, ids in units], bb)
                    c["paper_prior"] = pp["value"]
                    if bb:
                        c["_bsP"], c["_btP"] = up["boot_scene"], up["boot_task"]
                        c["_bsPP"], c["_btPP"] = pp["boot_scene"], pp["boot_task"]
                    c["paper_official"] = official_pooled([([S[f][i] for i in ids], [eps_all[i] for i in ids])
                                                           for f, ids in units])
                    if s != "all40":
                        hp = []
                        for f, ids in units:
                            val = folds[f]["val"]
                            hp.append((([S[f][i] for i in val], [eps_all[i] for i in val]),
                                       ([S[f][i] for i in ids], [eps_all[i] for i in ids])))
                        c.update(MO.alarms(hp))
                    cell[s] = c
        log(f"  panel: {prot} done ({time.time() - t0:.0f} s)")
    # seed-mean rows of the baselines: mean of the statistic over the three seeds (per bootstrap draw)
    for b in BASE:
        seeds = [f"{b}_seed{s}" for s in SEEDS]
        if not all(x in R for x in seeds):
            continue
        sm = {}
        for prot in R[seeds[0]]:
            for view in R[seeds[0]][prot]:
                for s, c0 in R[seeds[0]][prot][view].items():
                    cs = [R[x][prot][view][s] for x in seeds]
                    c = {}
                    for k, v in c0.items():
                        if isinstance(v, np.ndarray):
                            c[k] = np.mean([cc[k] for cc in cs], 0)
                        elif k.endswith("_pairs") or k in ("n_eps", "n_fail", "n_tasks_far"):
                            c[k] = v
                        elif isinstance(v, (int, float)):
                            c[k] = float(np.mean([cc[k] for cc in cs]))
                    sm.setdefault(prot, {}).setdefault(view, {})[s] = c
        R[f"{b}_seedmean"] = sm
    # differences with intervals (per suite; 'mean4' = mean of the four suites, per bootstrap draw)
    for row in R:
        refs = [r for r in REFS if r in R and r != row] if "_seed" not in row or row.endswith("seedmean") else \
            [r for r in ("stac_single",) if r in R]
        for prot in R[row]:
            for view in R[row][prot]:
                cv = R[row][prot][view]
                m4 = {}
                for k in ("run25", "run50", "run25_exact", "run50_exact", "paper", "paper_prior", "paper_official",
                          "far_sd", "far_max", "fpr", "tpr"):
                    vals = [cv[s][k] for s in SUITES if s in cv and k in cv[s]]
                    if len(vals) == len(SUITES):
                        m4[k] = float(np.mean(vals))
                for k, (ks, kt) in METRIC_BOOT.items():
                    arr_s = [cv[s][ks] for s in SUITES if s in cv and ks in cv[s]]
                    if len(arr_s) == len(SUITES):
                        m4[k + "_scene_ci"] = MO.interval(np.mean(arr_s, 0))
                        m4[k + "_task_ci"] = MO.interval(np.mean([cv[s][kt] for s in SUITES], 0))
                for rn in refs:
                    rv = R[rn].get(prot, {}).get(view, {})
                    pairs = [(k, k) for k in METRIC_BOOT] + [("paper_prior", "paper")]
                    for k, kr in pairs:
                        name = f"d_{rn}_{k}" if k == kr else f"d_{rn}_{k}_vs_{kr}"
                        ks, kt = METRIC_BOOT[k]
                        krs, krt = METRIC_BOOT[kr]
                        acc_s, acc_t = [], []
                        for s, c in cv.items():
                            r = rv.get(s)
                            if r is None or k not in c or kr not in r:
                                continue
                            c[name] = c[k] - r[kr]
                            if ks in c and krs in r:
                                ds, dt = c[ks] - r[krs], c[kt] - r[krt]
                                c[name + "_scene_ci"], c[name + "_task_ci"] = MO.interval(ds), MO.interval(dt)
                                if s in SUITES:
                                    acc_s.append(ds)
                                    acc_t.append(dt)
                        if len(acc_s) == len(SUITES):
                            m4[name] = float(np.mean([cv[s][name] for s in SUITES]))
                            m4[name + "_scene_ci"] = MO.interval(np.mean(acc_s, 0))
                            m4[name + "_task_ci"] = MO.interval(np.mean(acc_t, 0))
                cv["mean4"] = m4
    for row in R:
        for prot in R[row]:
            for view in R[row][prot]:
                for s, c in R[row][prot][view].items():
                    for k in [k for k in c if k.startswith("_")]:
                        c[k[1:] + "_ci"] = MO.interval(c.pop(k))
    rep = replicate_panel(rows_scores, folds, eps_all, locked, rp_ok, inE, lockfold_suffix, rep_rows)
    log(f"  panel + replicate done ({time.time() - t0:.0f} s)")
    return R, rep


def replicate_panel(rows_scores, folds, eps_all, locked, rp_ok, inE, lockfold_suffix, rep_rows=None):
    """LIBERO-10 exact replicates (set E), seen folds. rep_rows: optional {row: {fold: {uid: score}}} for the baselines
    (default: results/rep_probes cache when rebuilt)."""
    fl = [f for f in folds if f.startswith("seen")]
    srcs = {}
    for row, S in rows_scores.items():
        if is_probe(row):
            continue
        srcs[row] = S
    for b in BASE:
        if rep_rows is not None:
            for k, v in rep_rows.items():
                if k == b or k.startswith(b + "_seed"):
                    srcs[k] = v
        elif rp_ok:
            srcs[b] = rep_probe_scores(b, folds, "ens")
            for s in SEEDS:
                srcs[f"{b}_seed{s}"] = rep_probe_scores(b, folds, f"s{s}")
    rep = {}
    if not rp_ok and rep_rows is None:
        for b in BASE:
            rep[b] = "not available (results/rep_probes not rebuilt from valid data)"
    ref_ids = None
    for row, S in srcs.items():
        n_unknown = sum(1 for f in S for i in S[f] if i not in eps_all)
        if n_unknown:
            rep.setdefault("_notes", []).append(f"{row}: {n_unknown} keys not in the store ignored")
    for view in VIEWS:
        boots = {}
        row_units = {}
        for row, S in srcs.items():
            units = []
            for f in fl:
                ids = [i for i in S.get(f, {}) if i in eps_all and eps_all[i]["suite"] == "libero_10" and inE.get(i) and
                       (i in folds[f]["test"] or eps_all[i]["campaign"] == 2)]
                ids = sorted(view_ids(ids, view, locked, f, lockfold_suffix))
                if ids:
                    units.append((f, ids))
            if units:
                row_units[row] = units
        if not row_units:
            continue
        scene_task = {eps_all[i]["scene"]: eps_all[i]["task"] for units in row_units.values() for _, ids in units for i in ids}
        bt = MO.Boot(scene_task)
        for row, units in row_units.items():
            S = srcs[row]
            idset = sorted((f, i) for f, ids in units for i in ids)
            if row == "stac_single":
                ref_ids = idset
            out = dict(n_eps=len(idset), n_scenes=len({eps_all[i]["scene"] for _, i in idset}),
                       same_ids_as_stac=(idset == ref_ids) if ref_ids is not None else None)
            for q in MO.QS:
                k = int(q * 100)
                un = []
                for f, ids in units:
                    eps = [eps_all[i] for i in ids]
                    v = MO.window([S[f][i] for i in ids], MO.cut(eps, q)[0])
                    un.append((snap(v) if is_probe(row) else v, eps))
                bl = same_task_blocks(un, q)
                for which in ("all", "within", "between"):
                    st = MO.stat(bl, which, bt)
                    out[f"{which}{k}"], out[f"{which}{k}_pairs"] = st["value"], st["pairs"]
                    boots[(row, which, k)] = (st["boot_scene"], st["boot_task"])
                out[f"w_minus_b{k}"] = out[f"within{k}"] - out[f"between{k}"]
                boots[(row, "w_minus_b", k)] = tuple(boots[(row, "within", k)][j] - boots[(row, "between", k)][j]
                                                     for j in (0, 1))
            rep.setdefault(row, {})[view] = out
        for b in BASE:
            seeds = [f"{b}_seed{s}" for s in SEEDS]
            if all(isinstance(rep.get(x), dict) and view in rep[x] for x in seeds):
                o0 = rep[seeds[0]][view]
                out = {k: (float(np.mean([rep[x][view][k] for x in seeds])) if isinstance(v, float) else v)
                       for k, v in o0.items()}
                rep.setdefault(f"{b}_seedmean", {})[view] = out
                for key in [kk for kk in boots if kk[0] == seeds[0]]:
                    boots[(f"{b}_seedmean",) + key[1:]] = tuple(np.mean([boots[(x,) + key[1:]][j] for x in seeds], 0)
                                                               for j in (0, 1))
        for (row, which, k), (bs, btk) in list(boots.items()):
            out = rep[row][view]
            out[f"{which}{k}_scene_ci"], out[f"{which}{k}_task_ci"] = MO.interval(bs), MO.interval(btk)
            for rn in ("stac_single", "actprobe"):
                if rn != row and (rn, which, k) in boots:
                    rs, rt = boots[(rn, which, k)]
                    out[f"d_{rn}_{which}{k}"] = out[f"{which}{k}"] - rep[rn][view][f"{which}{k}"]
                    out[f"d_{rn}_{which}{k}_scene_ci"], out[f"d_{rn}_{which}{k}_task_ci"] = MO.interval(bs - rs), MO.interval(btk - rt)
    return rep


# ------------------------------------------------------------------------------------------------ frontier
def candidates_cols(S, rule, units, colix, rec):
    """frontier.candidates with the held-out sums aggregated by column (fold, scene) instead of task; the candidate
    grid, keys and specs are identical (selection procedure unchanged)."""
    det, wg, wt, wd = DC.rule_spec(rule)
    n = max(max(v) for v in colix.values() if len(v)) + 1
    lab = {k: np.array([rec[i]["label"] for i in ids]) for k, ids in
           ((("%s|%s" % (u["name"], sp)), u[g]) for u in units for sp, g in (("val_loo", "val"), ("test", "test")))}
    Ls = {k: np.array([rec[i]["length"] for i in ids], float) for k, ids in
          ((("%s|%s" % (u["name"], sp)), u[g]) for u in units for sp, g in (("val_loo", "val"), ("test", "test")))}
    VS, VL, TS, TL, keys, specs = [], [], [], [], [], []
    for spec, fa in A2.grid(rule, det, "det", "global", S.cuts, wg, wt, wd):
        arr = {"val_loo": (np.zeros(n), np.zeros(n)), "test": (np.zeros(n), np.zeros(n))}
        for u in units:
            for split in ("val_loo", "test"):
                key = f"{u['name']}|{split}"
                cols = colix[key]
                if not len(cols):
                    continue
                a = S.aborts(spec, u["name"], split)
                y, L = lab[key], Ls[key]
                fail = y == 1
                s_arr, l_arr = arr[split]
                np.add.at(s_arr, cols[fail], (L - np.minimum(a, L))[fail])
                np.add.at(l_arr, cols[~fail], (a <= L)[~fail].astype(float))
        VS.append(arr["val_loo"][0])
        VL.append(arr["val_loo"][1])
        TS.append(arr["test"][0])
        TL.append(arr["test"][1])
        keys.append((fa if fa is not None else 0.0, spec["c"] if spec["c"] != INF else 9.0,
                     (spec["da"] is not None) + (spec["ta"] is not None), 0.0))
        specs.append((spec, None))
    return dict(VS=np.array(VS), VL=np.array(VL), TS=np.array(TS), TL=np.array(TL), keys=keys, specs=specs)


def totals_cols(units, colix, rec, n):
    VF, VN, TF, TN = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    for u in units:
        for sp, g, F_, N_ in (("val_loo", "val", VF, VN), ("test", "test", TF, TN)):
            cols = colix[f"{u['name']}|{sp}"]
            for i, c in zip(u[g], cols):
                if rec[i]["label"] == 1:
                    F_[c] += rec[i]["length"]
                else:
                    N_[c] += 1
    return dict(VF=VF, VN=VN, TF=TF, TN=TN)


def frontier_cell(prot, s, si, lockfold_suffix):
    """One (protocol, suite): curves of every row for every view and bootstrap type. Uses _G (rows, folds, eps_all,
    locked, rec)."""
    rows_scores, folds, eps_all, locked, rec = _G["fr_rows"], _G["folds"], _G["eps_all"], _G["locked"], _G["rec"]
    fl = [f for f in folds if f.startswith(prot)]
    units = [dict(name=f, **{p: [i for i in folds[f][p] if eps_all[i]["suite"] == s] for p in ("train", "val", "test")})
             for f in fl]
    cols, colix = {}, {}
    for u in units:
        for sp, g in (("val_loo", "val"), ("test", "test")):
            colix[f"{u['name']}|{sp}"] = np.array([cols.setdefault((u["name"], g, eps_all[i]["scene"]), len(cols))
                                                   for i in u[g]], dtype=int)
    n = len(cols)
    ckeys = sorted(cols, key=cols.get)
    scene_task = {g: task_of_scene(g) for (_, _, g) in ckeys}
    boot = MO.Boot(scene_task, seed=MO.BOOT_SEED + 7 + si + (0 if prot == "seen" else 50))
    six = np.array([boot.six[g] for (_, _, g) in ckeys])
    Wb = {"scene": np.vstack([np.ones((1, n)), boot.Wi[:, six]]), "task": np.vstack([np.ones((1, n)), boot.Wt[:, six]])}
    # view masks over columns (a column = one (fold, role, scene); locked status is scene-closed: asserted)
    lockstat = {}
    for u in units:
        for g in ("val", "test"):
            for i in u[g]:
                k = (u["name"], g, eps_all[i]["scene"])
                lockstat.setdefault(k, set()).add(i in locked)
    assert all(len(v) == 1 for v in lockstat.values()), "lock is not scene-closed"
    masks = {}
    for view in VIEWS:
        m = np.zeros(n)
        for k, j in cols.items():
            f, g, _ = k
            if view == "all":
                m[j] = 1
            elif view in ("locked", "other"):
                m[j] = 1 if g == "val" else float(next(iter(lockstat[k])) == (view == "locked"))
            elif view == "lockfold":
                m[j] = float(f.endswith(lockfold_suffix))
            else:
                m[j] = float(not f.endswith(lockfold_suffix))
        masks[view] = m
    # task draws per view: when some tasks of the columns carry no test column of the view (unseen protocol, fold
    # views: e.g. 2 test tasks of a suite in unseen_4 and 8 validation-only tasks), tasks are resampled WITHIN the
    # two groups (test-holding / validation-only), so every draw keeps the view's number of test tasks; otherwise
    # (all other views) the draws are boot.Wt unchanged
    is_test = np.array([k[1] == "test" for k in ckeys])
    col_task = [task_of_scene(g) for (_, _, g) in ckeys]
    Wtask = {}
    for vi, view in enumerate(VIEWS):
        tA = sorted({t for t, it, mm in zip(col_task, is_test, masks[view]) if it and mm > 0})
        tB = sorted({t for t, mm in zip(col_task, masks[view]) if mm > 0} - set(tA))
        if not tB:
            Wtask[view] = Wb["task"]
            continue
        rng = np.random.default_rng(MO.BOOT_SEED + 300 + 10 * si + vi + (0 if prot == "seen" else 1000))
        mt = {}
        for grp in (tA, tB):
            draw = rng.multinomial(len(grp), np.full(len(grp), 1 / len(grp)), size=MO.N_BOOT).astype(float)
            for j, t in enumerate(grp):
                mt[t] = draw[:, j]
        Wtask[view] = np.vstack([np.ones((1, n)), np.stack([mt.get(t, np.zeros(MO.N_BOOT)) for t in col_task], 1)])
    out = {}
    for row, S in list(rows_scores.items()) + [("gate_timer", None)]:
        dets = {} if S is None else {"X": {u["name"]: {"val": [S[u["name"]][i] for i in u["val"]],
                                                       "test": [S[u["name"]][i] for i in u["test"]]} for u in units}}
        St = DC._setting("e3eval", prot, units, rec, dets)
        tab = candidates_cols(St, "gate+X_global OR timer" if S is not None else "gate+timer", units, colix, rec)
        tot = totals_cols(units, colix, rec, n)
        for view in VIEWS:
            if not (masks[view] * (np.array([k[1] == "test" for k in ckeys]))).any():
                continue
            for bt in ("scene", "task"):
                W = Wb["scene"] if bt == "scene" else Wtask[view]
                C, cov, L0, S0 = FR.rule_curves([(tab, tot)], W * masks[view][None, :])
                out[(row, view, bt)] = (C, dict(loss=L0.tolist(), saved=S0.tolist(), coverage=float(cov[0])))
    return prot, s, out


def _fr_worker(args):
    return frontier_cell(*args)


def seedmean_curves(curves):
    for b in BASE:
        for key in [k for k in curves if k[0] == f"{b}_seed0"]:
            ks = [(f"{b}_seed{s}",) + key[1:] for s in SEEDS]
            if all(k in curves for k in ks):
                curves[(f"{b}_seedmean",) + key[1:]] = (np.mean([curves[k][0] for k in ks], 0), None)


def frontier(rows_scores, folds, eps_all, locked, lockfold_suffix=f"_{PR.LOCK_FOLD}", nproc=N_PROC, log=print):
    """Per-suite DR-M5 frontiers + four-suite mean per draw, all views, scene / task draws."""
    _G.update(fr_rows=rows_scores, locked=locked,
              rec={i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"])) for i, e in eps_all.items()
                   if e["campaign"] == 1})
    jobs = [(prot, s, si, lockfold_suffix) for prot in ("seen", "unseen") for si, s in enumerate(SUITES)]
    res = {}
    acc = {}
    t0 = time.time()

    def consume(prot, s, curves):
        seedmean_curves(curves)
        rows = sorted({k[0] for k in curves})
        for (row, view, bt), (C, pts) in curves.items():
            d = res.setdefault(prot, {}).setdefault(view, {}).setdefault(row, {}).setdefault(s, {})
            # draws without any test success / failure of the view give an all-NaN curve and are left out of the
            # intervals (FR.summary); their number is recorded
            d[f"finite_draws_{bt}"] = int(np.isfinite(C[1:]).all(1).sum())
            if bt == "task":
                d["level"] = float(C[0].mean())
                if pts:
                    d["points"] = pts
            for rn in FR_REFS + [r for r in rows if r.endswith("_seedmean")]:
                if rn != row and (rn, view, bt) in curves:
                    sm = FR.summary(C, curves[(rn, view, bt)][0])
                    dd = d.setdefault(f"vs_{rn}", {})
                    for k in ("primary", "at5", "at10"):
                        dd[k] = sm[k]
                        dd[f"{k}_{bt}_ci"] = sm[f"{k}_ci"]
            a = acc.setdefault((prot, view, row, bt), [0, None])
            a[0] += 1
            a[1] = C.copy() if a[1] is None else a[1] + C

    if nproc > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(nproc) as pool:
            for prot, s, curves in pool.imap_unordered(_fr_worker, jobs):
                consume(prot, s, curves)
                log(f"  frontier {prot} {s} done ({time.time() - t0:.0f} s)")
    else:
        for j in jobs:
            prot, s, curves = frontier_cell(*j)
            consume(prot, s, curves)
            log(f"  frontier {prot} {s} done ({time.time() - t0:.0f} s)")
    # four-suite mean per draw
    for prot in res:
        for view in res[prot]:
            means = {(row, bt): a[1] / a[0] for (p, v, row, bt), a in acc.items()
                     if p == prot and v == view and a[0] == len(SUITES)}
            rows = sorted({r for r, _ in means})
            for row in rows:
                d = res[prot][view][row].setdefault("mean4", {})
                d["level"] = float(means[(row, "task")][0].mean())
                for bt in ("scene", "task"):
                    d[f"finite_draws_{bt}"] = int(np.isfinite(means[(row, bt)][1:]).all(1).sum())
                for rn in FR_REFS + [r for r in rows if r.endswith("_seedmean")]:
                    if rn == row:
                        continue
                    dd = d.setdefault(f"vs_{rn}", {})
                    for bt in ("scene", "task"):
                        if (rn, bt) in means:
                            sm = FR.summary(means[(row, bt)], means[(rn, bt)])
                            for k in ("primary", "at5", "at10"):
                                dd[k] = sm[k]
                                dd[f"{k}_{bt}_ci"] = sm[f"{k}_ci"]
    return res


def frontier_pooled(rows_scores, folds, eps_all, refs):
    """The original script's frontier: per protocol all four suites pooled in one setting (40 tasks), task draws."""
    res = {}
    rec = {i: dict(task_id=e["task"], label=int(e["label"]), length=int(e["n_calls"])) for i, e in eps_all.items()
           if e["campaign"] == 1}
    for prot in ("seen", "unseen"):
        fl = [f for f in folds if f.startswith(prot)]
        tasks = sorted({rec[i]["task_id"] for f in fl for i in folds[f]["test"]})
        W = FR.draws_matrix(len(tasks), MO.BOOT_SEED + 900 + (prot == "unseen"))
        curves = {}
        for row, S in list(rows_scores.items()) + [("gate_timer", None)]:
            units = [dict(name=f, train=folds[f]["train"], val=folds[f]["val"], test=folds[f]["test"]) for f in fl]
            dets = {} if S is None else {"X": {f: {"val": [S[f][i] for i in folds[f]["val"]],
                                                   "test": [S[f][i] for i in folds[f]["test"]]} for f in fl}}
            St = FR.DC._setting("e3eval", prot, units, rec, dets)
            tab = FR.candidates(St, "gate+X_global OR timer" if S is not None else "gate+timer", units, tasks, rec, None)
            C, cov, L0, S0 = FR.rule_curves([(tab, FR.totals(units, tasks, rec))], W)
            curves[row] = (C, dict(loss=L0.tolist(), saved=S0.tolist(), coverage=float(cov[0])))
        res[prot] = {}
        for row, (C, pts) in curves.items():
            d = dict(level=float(C[0].mean()), points=pts)
            for rn in refs + ["gate_timer"]:
                if rn in curves and rn != row:
                    d[f"vs_{rn}"] = FR.summary(C, curves[rn][0])
            res[prot][row] = d
    return res


# ------------------------------------------------------------------------------------------------ main
def log_to(path):
    def log(msg):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        if path:
            with open(path, "a") as fh:
                fh.write(line + "\n")
    return log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=None)
    ap.add_argument("--dry-run-guard", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    if a.selftest:
        return selftest()
    if not a.dry_run_guard:
        assert a.token, "THE run needs --token <HEAD short hash>"
        assert not (OUT / "RESULT.json").exists(), "results/method_own/eval/RESULT.json exists: the evaluation runs once"
        st = OUT / "RUN_STARTED.json"
        if st.exists():
            prev = json.loads(st.read_text())
            assert prev["token"] == a.token, f"a run with token {prev['token']} was started; resume only with that token"
    resuming = (not a.dry_run_guard) and (OUT / "RUN_STARTED.json").exists()
    lock, devd, msgs, j7, rp_ok = guards(a.token, need_j7=not a.dry_run_guard, resuming=resuming)
    folds = build_folds()
    msgs.append("folds rebuilt = results/own/audit/folds/all40 (10 folds)")
    locked = set(lock["locked_uids"])
    n_test = {f: len(fx["test"]) for f, fx in folds.items()}
    msgs.append(f"test episodes per fold: {n_test}; locked among them: "
                f"{ {f: len(set(fx['test']) & locked) for f, fx in folds.items()} }")
    if j7:
        for det in BASE.values():
            for f in folds:
                for s in SEEDS:
                    p = RUNS / "all40" / f / det / f"seed{s}"
                    assert (p / "scores.npz").exists() and (p / "val_scores.npz").exists(), p
        msgs.append("baseline score files present for 3 detectors x 10 folds x 3 seeds")
    if a.dry_run_guard:
        print("DRY-RUN-GUARD (nothing fitted or scored; no feature or score file of an episode opened; the fold construction reads the campaign-1 outcome table, as e3_protocol.py does):")
        print("\n".join("  " + m for m in msgs))
        return
    # ---------------- THE run: no lock (test folds include the locked episodes)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scores").mkdir(exist_ok=True)
    st = OUT / "RUN_STARTED.json"
    resumed = st.exists()
    if not resumed:
        st.write_text(json.dumps(dict(token=a.token, started=time.strftime("%Y-%m-%d %H:%M:%S"), guards=msgs), indent=1))
    log = log_to(OUT / "run.log")
    log(f"THE run, token {a.token}{' (RESUMED: saved row scores are loaded, not refitted)' if resumed else ''}")
    ST.set_lock([], name="none (test evaluation)")
    idx, _ = ST.index()
    eps_all = {r["uid"]: ST.episode(r["uid"]) for r in idx}
    assert all(e["gpu"] == "1" for e in eps_all.values())
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    log(f"store: {len(eps_all)} episodes (all gpu 1)")
    rows, cpu = {}, {}
    todo = []
    for name in OURS:
        p = OUT / "scores" / f"{name}.npz"
        if p.exists():
            rows[name] = load_scores(p)
            cpu[name] = "loaded (resume)"
            log(f"row {name}: loaded saved scores (resume)")
        else:
            todo.append(name)
    _G.update(folds=folds, eps_all=eps_all)
    if todo:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(min(N_PROC, len(todo))) as pool:
            for name, S, c in pool.imap_unordered(_our_worker, sorted(todo, key=lambda n: n not in ("all_stack", "all_gbt"))):
                save_scores(OUT / "scores" / f"{name}.npz", S)
                rows[name], cpu[name] = S, c
                log(f"row {name}: fitted and scored on 10 folds ({c:.0f} CPU-s), saved")
    rows = {n: rows[n] for n in OURS}
    for nm, det in BASE.items():
        bs = base_scores(det, folds)
        rows[nm] = pick(bs, "ens")
        for s in SEEDS:
            rows[f"{nm}_seed{s}"] = pick(bs, f"s{s}")
        save_scores(OUT / "scores" / f"{nm}_ens.npz", rows[nm])
    if rp_ok:
        for nm in BASE:
            save_scores(OUT / "scores" / f"{nm}_ens_replicates.npz", rep_probe_scores(nm, folds, "ens"))
    log("baselines loaded (seed ensemble + seeds)")
    R, rep = panel(rows, folds, eps_all, locked, rp_ok, inE, log=log)
    log("panel done")
    fr = frontier(rows, folds, eps_all, locked, log=log)
    log("frontier (per suite, views) done")
    frp = frontier_pooled({k: v for k, v in rows.items() if "_seed" not in k}, folds, eps_all,
                          ["actprobe", "safe_lstm", "safe_mlp", "stac_single"])
    log("frontier (pooled, original definition) done")
    res = dict(meta=dict(token=a.token, date=time.strftime("%Y-%m-%d %H:%M"), guards=msgs, cpu=cpu, resumed=resumed,
                         rep_probes_rebuilt=rp_ok, seconds=round(time.time() - t0, 1)),
               panel=R, replicate=rep, frontier=fr, frontier_pooled=frp)
    write_md(res, OUT / "eval.md")
    (OUT / "RESULT.json").write_text(json.dumps(res, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    log(f"written {OUT / 'RESULT.json'} ({time.time() - t0:.0f} s)")


def _f(x, s=False):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else (f"{x:+.1f}" if s else f"{x:.1f}")


def _ci(c):
    return "" if not c or not all(isinstance(v, float) and math.isfinite(v) for v in c) else f" [{c[0]:+.1f}, {c[1]:+.1f}]"


def write_md(res, path):
    L = ["# Test-fold evaluation of the promoted variants (DR-E1 (6), DR-E2; scripts/e3_eval.py)", "",
         f"Token {res['meta']['token']}, {res['meta']['date']}. Guards: " + "; ".join(res["meta"]["guards"]), ""]
    for prot in ("seen", "unseen"):
        for view in VIEWS:
            L += [f"## {prot} folds, view: {view} (mean of the four suites)", "",
                  "| row | paper | paper + prior | run25 | d STAC [scene] [task] | d ActProbe [scene] [task] | d SAFE-LSTM [scene] [task] | run50 | far sd |",
                  "|---|---|---|---|---|---|---|---|---|"]
            for row, d in res["panel"].items():
                m = d.get(prot, {}).get(view, {}).get("mean4", {})
                if not m:
                    continue
                dd = lambda rn: f"{_f(m.get(f'd_{rn}_run25'), True)}{_ci(m.get(f'd_{rn}_run25_scene_ci'))}{_ci(m.get(f'd_{rn}_run25_task_ci'))}"  # noqa: E731
                L.append(f"| {row} | {_f(m.get('paper'))} | {_f(m.get('paper_prior'))} | {_f(m.get('run25'))} | "
                         f"{dd('stac_single')} | {dd('actprobe')} | {dd('safe_lstm')} | {_f(m.get('run50'))} | {_f(m.get('far_sd'))} |")
            L.append("")
    L += ["## Matched pairs / within-scene split (LIBERO-10 exact replicates, seen folds, q .25, view all)", "",
          "| row | matched pairs [scene] | d STAC [scene] [task] | all pairs | between | within - between | pairs |",
          "|---|---|---|---|---|---|---|"]
    for row, x in res["replicate"].items():
        if not isinstance(x, dict):
            L.append(f"| {row} | {x} | | | | | |")
            continue
        x = x.get("all", {})
        if not x:
            continue
        L.append(f"| {row} | {_f(x['within25'])}{_ci(x.get('within25_scene_ci'))} | "
                 f"{_f(x.get('d_stac_single_within25'), True)}{_ci(x.get('d_stac_single_within25_scene_ci'))}{_ci(x.get('d_stac_single_within25_task_ci'))} | "
                 f"{_f(x['all25'])} | {_f(x['between25'])} | {_f(x['w_minus_b25'], True)}{_ci(x.get('w_minus_b25_scene_ci'))} | {x['within25_pairs']} |")
    L += ["", "## Decision value, DR-M5 frontier, mean of the four suites (per suite: parameters on val, evaluated on test), "
          "mean difference over realised loss 3-12 % [scene] [task]", ""]
    for prot, dv in res["frontier"].items():
        for view, d in dv.items():
            L += [f"### {prot}, view {view}", "",
                  "| row | level | vs +ActProbe | vs +SAFE-LSTM | vs +STAC-Single | vs gate+timer | at 5 % vs ActProbe | at 10 % vs ActProbe |",
                  "|---|---|---|---|---|---|---|---|"]
            for row, x in d.items():
                m = x.get("mean4")
                if not m:
                    continue
                g = lambda rn, k="primary": (f"{_f(m.get(f'vs_{rn}', {}).get(k), True)}{_ci(m.get(f'vs_{rn}', {}).get(f'{k}_scene_ci'))}"  # noqa: E731
                                             f"{_ci(m.get(f'vs_{rn}', {}).get(f'{k}_task_ci'))}")
                L.append(f"| {row} | {_f(m['level'])} | {g('actprobe')} | {g('safe_lstm')} | {g('stac_single')} | {g('gate_timer')} | "
                         f"{g('actprobe', 'at5')} | {g('actprobe', 'at10')} |")
            L.append("")
    path.write_text("\n".join(L) + "\n")


def selftest():
    """Code path on DEVELOPMENT data only: pseudo-folds = the two seen / unseen parts of the dev protocol (test =
    part j; train = other part, half 0; val = other part, half 1); lock guard ON; PSEUDO baselines (STAC-Single
    scores + noise, three 'seeds', float32-rounded) and a PSEUDO replicate cache in scratch exercise the baseline,
    seed-mean, tie-snap and replicate paths; 'lockfold' = pseudo-fold 1; scratch output."""
    lock, devd = PR.load(RUN / "cache/e3/protocol")
    ST.set_lock(lock["locked_uids"], name="selftest")
    rows_ = {r["uid"]: r for r in devd["dev"]}
    eps_all = {u: ST.episode(u) for u in rows_}
    folds = {}
    for prot in ("seen", "unseen"):
        for j in (0, 1):
            c1 = [u for u, r in rows_.items() if r["campaign"] == 1]
            folds[f"{prot}_{j}"] = dict(test=sorted(u for u in c1 if rows_[u][f"part_{prot}"] == j),
                                        train=sorted(u for u in c1 if rows_[u][f"part_{prot}"] != j and rows_[u][f"half_{prot}"] == 0),
                                        val=sorted(u for u in c1 if rows_[u][f"part_{prot}"] != j and rows_[u][f"half_{prot}"] == 1))
    inE, _ = RS.in_E([e for e in eps_all.values() if e["suite"] == "libero_10"])
    t0 = time.time()
    _G.update(folds=folds, eps_all=eps_all)
    import multiprocessing as mp
    with mp.get_context("fork").Pool(3) as pool:
        rows = {n: S for n, S, _ in pool.imap_unordered(_our_worker, ["all_gbt", "stac_single", "lookup"])}
    rows = {n: rows[n] for n in ("stac_single", "lookup", "all_gbt")}
    print(f"selftest: rows fitted ({time.time() - t0:.0f} s)", flush=True)
    rng = np.random.default_rng(0)
    for b in BASE:
        for s in SEEDS:
            rows[f"{b}_seed{s}"] = {f: {i: np.float32(1 / (1 + np.exp(-(v + rng.normal(0, 0.3, len(v)))))).astype(float)
                                        for i, v in d.items()} for f, d in rows["stac_single"].items()}
        rows[b] = {f: {i: np.mean([rows[f"{b}_seed{s}"][f][i] for s in SEEDS], 0) for i in d}
                   for f, d in rows["stac_single"].items()}
    rep_rows = {}
    for b in BASE:
        for k in ["ens"] + [f"s{s}" for s in SEEDS]:
            src = rows[b] if k == "ens" else rows[f"{b}_seed{k[1:]}"]
            rep_rows[b if k == "ens" else f"{b}_seed{k[1:]}"] = {f: {i: v for i, v in d.items()
                                                                    if eps_all[i]["suite"] == "libero_10"}
                                                                for f, d in src.items() if f.startswith("seen")}
    pseudo_locked = {u for u in eps_all if hash(eps_all[u]["scene"]) % 3 == 0}      # scene-closed, exercises the views
    R, rep = panel(rows, folds, eps_all, pseudo_locked, True, inE, lockfold_suffix="_1", rep_rows=rep_rows)
    print(f"selftest: panel done ({time.time() - t0:.0f} s)", flush=True)
    t1 = time.time()
    fr = frontier(rows, folds, eps_all, pseudo_locked, lockfold_suffix="_1")
    print(f"selftest: frontier done ({time.time() - t1:.0f} s)", flush=True)
    t1 = time.time()
    frp = frontier_pooled({k: v for k, v in rows.items() if "_seed" not in k}, folds, eps_all, ["stac_single", "actprobe"])
    print(f"selftest: pooled frontier done ({time.time() - t1:.0f} s)", flush=True)
    assert ST.denied_count() == 0
    for prot in ("seen", "unseen"):
        for s in SUITES:
            c = R["lookup"][prot]["all"][s]
            assert abs(c["run25"] - 50) < 1e-9, (prot, s, c["run25"])
            # pooled metric of this script = metrics.pair_sums' pooled value
            fl = [f for f in folds if f.startswith(prot)]
            un = [([rows["stac_single"][f][i] for i in folds[f]["test"] if eps_all[i]["suite"] == s],
                   [eps_all[i] for i in folds[f]["test"] if eps_all[i]["suite"] == s]) for f in fl]
            _, (up, pp) = MO.pair_sums(un, 0.25)
            assert abs(100 * up / pp - R["stac_single"][prot]["all"][s]["paper"]) < 1e-9
            bl, _ = MO.pair_sums(un, 0.25)
            assert abs(MO.stat(bl, "all")["value"] - R["stac_single"][prot]["all"][s]["run25"]) < 1e-9
    # the 'all' view of the frontier with draws = task weights equals the frontier's own point (draw 0) both ways
    for prot in fr:
        for row, d in fr[prot]["all"].items():
            for s in SUITES:
                x = d[s].get("vs_stac_single")
                if x:
                    assert x["primary_scene_ci"] and x["primary_task_ci"]
    res = dict(meta=dict(token="selftest", date=time.strftime("%Y-%m-%d %H:%M"), guards=["SELFTEST on development data, PSEUDO baselines"]),
               panel=R, replicate=rep, frontier=fr, frontier_pooled=frp)
    (RUN / "scratch/e3c").mkdir(parents=True, exist_ok=True)
    write_md(res, RUN / "scratch/e3c/eval_selftest.md")
    out = RUN / "scratch/e3c/eval_selftest.json"
    out.write_text(json.dumps(res, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    print(f"SELFTEST ok ({time.time() - t0:.0f} s): lookup = 50.0 everywhere, 0 locked reads; output {out} (development data, not a result)")


if __name__ == "__main__":
    main()
