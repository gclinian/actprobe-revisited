"""Experiment H, second follow-up: (U) unseen-task protocol and (S) hidden-state probes. Reuses the v2 machinery of
scripts/opv_analysis2.py (abort times, leave-one-out val selection, paired bootstrap); v2 outputs are not touched.

U  `--part unseen`: folds unseen_* of results/audit_CV (test tasks never in train/val). No task history -> no gate,
   no per-task timer. Rules: <det>_global (tau = fcp_tau of the whole-episode max of the fold's VAL successes, which
   come from other tasks), `timer_pooled` (one length threshold for all tasks: (1-alpha) quantile, numpy 'higher',
   of the train+val success lengths of the other tasks; abort at call Q+1 if L > Q), `never`. Val-selected points at
   B = 5 / 10 % (leave-one-out for calibration successes), nominal-alpha table, paired bootstrap.
S  `--part hs`: seen folds of pi05_robocasa(_multistage); hidden-state detectors from results/audit_HS/runs/<B>/<fold>/
   <det>/seed<S>/{test,val}.{npz,json} (key e<j> = the repo's per-call score; hs0_logreg = P(failure) from the first
   policy call's hidden state, constant over the episode). ActProbe rows (full, feat_only) from results/audit_CV.
   New component `start_gate`: abort at call 0 (attempt not started) when the first-call score >= tau, tau =
   fcp_tau of the first-call scores of the val successes (of the non-gated tasks when combined with a gate).
   Grids as v2: every component can be off, alpha split evenly between active alarms.
Usage: OMP_NUM_THREADS=1 python -B scripts/opv_extra.py --part unseen ; ... --part hs
Out:   results/opvalue/summary_unseen.md + unseen_*.csv ; results/opvalue/summary_hs.md + hs_*.csv
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_analysis as V1  # noqa: E402
import opv_analysis2 as A2  # noqa: E402
from opv_analysis2 import INF, ALPHAS, BUDGETS, SPLITS, counts, add, ratios, fcp_tau, loo_fcp, pad, first_cross  # noqa: E402

RUN = V1.RUN
CV = RUN / "results/audit_CV"
HS = RUN / "results/audit_HS"
OUT = RUN / "results/opvalue"
PAIRS_U = [("feat_only_global", "full_global"), ("feat_only_global", "stac_cumsum_global")]
S_NEW = ["gate+safe_mlp_global OR timer", "gate+safe_lstm_global OR timer", "safe_mlp_global", "safe_lstm_global",
         "gate+start_gate OR timer"]
PAIRS_S = [(x, "gate+timer") for x in S_NEW] + [(x, "gate+feat_only_global OR timer") for x in S_NEW]
NOMINAL = [0.05, 0.10, 0.15, 0.20]


def _load_hs(d, split):
    eps = json.loads((d / f"{split}.json").read_text())
    z = np.load(d / f"{split}.npz")
    sc = {}
    for j, e in enumerate(eps):
        s = np.asarray(z[f"e{j}"], dtype=np.float64)
        assert len(s) == e["length"], (d, j)
        sc[e["audit_id"]] = np.maximum.accumulate(s)
    return sc, eps


def load(setting, folds, dets):
    """dets: list of (name, source, dirname), source in {cv, hs}."""
    meta = json.loads((CV / "folds" / setting / "folds_meta.json").read_text())["episodes"]
    tasks = sorted({m["task"] for m in meta.values()})
    tix = {t: i for i, t in enumerate(tasks)}
    F = {}
    for f in folds:
        fx = json.loads((CV / "folds" / setting / f"{f}.json").read_text())
        sp = {}
        for g in ["train", "val", "test"]:
            ids = list(fx[g])
            sp[g] = dict(ids=ids, task=np.array([meta[i]["task"] for i in ids]),
                         ti=np.array([tix[meta[i]["task"]] for i in ids]),
                         y=np.array([int(meta[i]["label"]) for i in ids]),
                         L=np.array([int(meta[i]["length"]) for i in ids], dtype=float))
        rates = np.full(len(tasks), -1.0)
        for t in np.unique(sp["train"]["ti"]):
            rates[t] = sp["train"]["y"][sp["train"]["ti"] == t].mean()
        F[f] = dict(split=sp, rates=rates, scores={})
    kinds = {}
    for name, src, dname in dets:
        if src == "cv":
            if (CV / "runs" / setting / folds[0] / dname).is_dir():
                seeds = sorted({p.name for p in (CV / "runs" / setting / folds[0] / dname).glob("seed*")},
                               key=lambda x: int(x[4:]))
                dirs = {(f, sd): CV / "runs" / setting / f / dname / sd for f in folds for sd in seeds}
                kinds[name] = ("probe", seeds)
            else:
                dirs = {(f, "det"): CV / "baselines" / setting / f / dname for f in folds}
                kinds[name] = ("det", ["det"])
            loader = lambda d, g: V1._load(d, "" if g == "test" else "val_")  # noqa: E731
        else:
            seeds = sorted({p.name for p in (HS / "runs" / setting / folds[0] / dname).glob("seed*")},
                           key=lambda x: int(x[4:]))
            if seeds == ["seed0"] and not (HS / "runs" / setting / folds[0] / dname / "seed0" / "model.pt").exists():
                dirs = {(f, "det"): HS / "runs" / setting / f / dname / "seed0" for f in folds}
                kinds[name] = ("det", ["det"])
            else:
                dirs = {(f, sd): HS / "runs" / setting / f / dname / sd for f in folds for sd in seeds}
                kinds[name] = ("probe", seeds)
            loader = _load_hs
        for (f, sd), d in dirs.items():
            for g in ["test", "val"]:
                sc, eps = loader(d, g)
                ids = F[f]["split"][g]["ids"]
                assert set(sc) == set(ids) and len(sc) == len(ids), (d, g, "ids differ from the fold definition")
                for e in eps:
                    m = meta[e["audit_id"]]
                    assert int(e["label"]) == int(m["label"]) and int(e["length"]) == int(m["length"]), (d, e)
                F[f]["scores"].setdefault((name, sd), {})[g] = pad([sc[i] for i in ids])
    return F, kinds, tasks


class SettingX(A2.Setting):
    def __init__(self, setting, folds, dets):
        self.setting, self.folds = setting, folds
        self.F, self.kinds, self.tasks = load(setting, folds, dets)
        self.sanity = {}
        self.timer_fallback = "off"
        self.cache_t, self.cache_g, self.cache_p, self.cache_s, self.cache_tp = {}, {}, {}, {}, {}
        self.cuts = [INF] + sorted({float(v) for f in folds for v in self.F[f]["rates"] if v >= 0}, reverse=True)

    def timer_pooled(self, alpha, f, split):
        key = (alpha, f, split)
        if key not in self.cache_tp:
            sp = self.F[f]["split"]
            y = np.concatenate([sp["train"]["y"], sp["val"]["y"]])
            ids = [i for i, yy in zip(sp["train"]["ids"] + sp["val"]["ids"], y) if yy == 0]
            Ls = np.concatenate([sp["train"]["L"], sp["val"]["L"]])[y == 0]
            tg = self.tg(f, split)
            Q = np.full(len(tg["ids"]), V1.q_higher(Ls, alpha))
            if split == "val_loo":
                pos = {i: k for k, i in enumerate(ids)}
                cache = {}
                for j, i in enumerate(tg["ids"]):
                    if i in pos:
                        v = Ls[pos[i]]
                        if v not in cache:
                            cache[v] = V1.q_higher(np.delete(Ls, pos[i]), alpha)
                        Q[j] = cache[v]
            self.cache_tp[key] = V1.timer_abort(tg["L"], Q)
        return self.cache_tp[key]

    def det_start(self, det, seed, alpha, f, split, gmask):
        key = (det, seed, alpha, f, split, gmask.tobytes())
        if key not in self.cache_s:
            sp = self.F[f]["split"]
            S = self.F[f]["scores"][(det, seed)]
            v0 = S["val"][:, 0]
            cal = (sp["val"]["y"] == 0) & ~gmask[sp["val"]["ti"]]
            vals = v0[cal]
            tau = fcp_tau(vals, alpha)
            if split == "test":
                s0, taus = S["test"][:, 0], tau
            elif split == "val_in":
                s0, taus = v0, tau
            else:
                s0 = v0
                taus = np.full(len(v0), tau)
                taus[cal] = loo_fcp(vals, alpha)
            self.cache_s[key] = np.where(s0 >= taus, 0.0, INF)
        return self.cache_s[key]

    def aborts(self, spec, f, split):
        tg = self.tg(f, split)
        a = np.full(len(tg["ids"]), INF)
        gm = self.gated(f, spec["c"])
        if spec["det"] is not None:
            if spec["mode"] == "global":
                a = np.minimum(a, self.det_global(spec["det"], spec["seed"], spec["da"], f, split, gm))
            elif spec["mode"] == "start":
                a = np.minimum(a, self.det_start(spec["det"], spec["seed"], spec["da"], f, split, gm))
            else:
                a = np.minimum(a, self.det_pertask(spec["det"], spec["seed"], spec["da"], f, split))
        if spec["ta"] is not None:
            t = self.timer_pooled(spec["ta"], f, split) if spec.get("tmode") == "pooled" else self.timer(spec["ta"], f, split)
            a = np.minimum(a, t)
        if spec["c"] != INF:
            a = a.copy()
            a[gm[tg["ti"]]] = 0
        return a


def make_row(S, rule, seed, fa, spec, wg):
    tot, k = S.evaluate(spec)
    r = dict(setting=S.setting, rule=rule, seed=seed, alpha="" if fa is None else fa,
             c="" if not wg else ("off" if spec["c"] == INF else round(spec["c"], 6)), k_mean=k,
             det_alpha="" if spec["da"] is None else spec["da"], timer_alpha="" if spec["ta"] is None else spec["ta"])
    for split in SPLITS:
        for kk, v in ratios(tot[split]).items():
            r[f"{split}_{kk}"] = v
        for kk, v in tot[split].items():
            r[f"{split}_{kk}"] = v
    return r


def run(args):
    part, setting, folds, dets = args
    S = SettingX(setting, folds, dets)
    rows, specs = [], {}

    def add_row(rule, seed, fa, spec, wg):
        r = make_row(S, rule, seed, fa, spec, wg)
        specs[len(rows)] = spec
        r["_i"] = len(rows)
        rows.append(r)

    fams = []
    if part == "unseen":
        add_row("never", "det", None, dict(c=INF, det=None, seed="det", mode="global", da=None, ta=None), False)
        for a in ALPHAS:
            add_row("timer_pooled", "det", a, dict(c=INF, det=None, seed="det", mode="global", da=None, ta=a,
                                                   tmode="pooled"), False)
        for d, _, _ in dets:
            for sd in S.kinds[d][1]:
                fams.append((f"{d}_global", d, sd, "global", False, False, True))
    else:
        fams += [("timer", None, "det", None, False, True, False), ("task_gate", None, "det", None, True, False, False),
                 ("gate+timer", None, "det", None, True, True, False)]
        for d in ["full", "feat_only", "safe_mlp", "safe_lstm"]:
            for sd in S.kinds[d][1]:
                fams += [(f"{d}_global", d, sd, "global", False, False, True),
                         (f"gate+{d}_global OR timer", d, sd, "global", True, True, True)]
        fams += [("start_gate", "hs0_logreg", "det", "start", False, False, True),
                 ("gate+start_gate OR timer", "hs0_logreg", "det", "start", True, True, True)]
    for rule, det, seed, mode, wg, wt, wd in fams:
        for spec, fa in A2.grid(rule, det, seed, mode, S.cuts, wg, wt, wd):
            add_row(rule, seed, fa, spec, wg)
    sel = {}
    for B in BUDGETS:
        for vs in ["val_loo", "val_in"]:
            for key, r in A2.select2(rows, B, vs).items():
                sel[(B, vs) + key] = r
    A2.PAIRS = PAIRS_U if part == "unseen" else PAIRS_S
    boot = A2.bootstrap(S, rows, specs, sel)
    # descriptive stats
    info = dict(folds=folds, n_test_total=int(sum(len(S.F[f]["split"]["test"]["ids"]) for f in folds)),
                n_test_unique=len({i for f in folds for i in S.F[f]["split"]["test"]["ids"]}))
    sp0 = S.F[folds[0]]["split"]
    yall = np.concatenate([sp0[g]["y"] for g in ["train", "val", "test"]])
    Lall = np.concatenate([sp0[g]["L"] for g in ["train", "val", "test"]])
    tall = np.concatenate([sp0[g]["task"] for g in ["train", "val", "test"]])
    meds = {t: float(np.median(Lall[(tall == t) & (yall == 0)])) for t in np.unique(tall) if ((tall == t) & (yall == 0)).any()}
    info.update(n_episodes=int(len(yall)), n_fail=int(yall.sum()), n_tasks=len(S.tasks),
                succ_len_median_per_task=dict(min=min(meds.values()), median=float(np.median(list(meds.values()))),
                                              max=max(meds.values())),
                succ_len_pooled_q90=float(np.quantile(Lall[yall == 0], 0.9, method="higher")),
                fail_len_median=float(np.median(Lall[yall == 1])), n_tasks_without_success=len(S.tasks) - len(meds),
                n_val_succ_per_fold=[int((S.F[f]["split"]["val"]["y"] == 0).sum()) for f in folds],
                n_test_tasks_per_fold=[int(len(np.unique(S.F[f]["split"]["test"]["ti"]))) for f in folds])
    for r in rows:
        r.pop("_i", None)
    sel_out = {k: ({kk: v for kk, v in r.items() if kk != "_i"} if r else None) for k, r in sel.items()}
    return dict(setting=setting, rows=rows, sel=sel_out, boot=boot, info=info, kinds={k: v for k, v in S.kinds.items()})


def write_csvs(prefix, res):
    rows = [r for x in res for r in x["rows"]]
    with (OUT / f"{prefix}_frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sr = []
    for x in res:
        for (B, vs, s_, rule, seed), r in x["sel"].items():
            row = dict(setting=s_, rule=rule, seed=seed, budget=B, val_split=vs, feasible=r is not None,
                       params=A2.pstr(r))
            for k in ["succ_lost", "fail_saved", "fail_caught", "total_saved"]:
                row[f"val_{k}"] = r[f"{vs}_{k}"] if r else 0.0
                row[f"test_{k}"] = r[f"test_{k}"] if r else 0.0
            sr.append(row)
    with (OUT / f"{prefix}_selected.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sr[0]))
        w.writeheader()
        w.writerows(sr)
    boot = [b for x in res for b in x["boot"]]
    with (OUT / f"{prefix}_bootstrap.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(boot[0]))
        w.writeheader()
        w.writerows(boot)


class Tab:
    def __init__(self, R):
        self.R = R

    def sel(self, s, rule, B, vs="val_loo"):
        return [r for (BB, v, ss, rr, sd), r in sorted(self.R[s]["sel"].items(), key=lambda kv: str(kv[0][4]))
                if BB == B and v == vs and rr == rule]

    def vals(self, s, rule, B, key, vs="val_loo"):
        return [(r[f"test_{key}"] if r else 0.0) for r in self.sel(s, rule, B, vs)]

    def cell(self, s, rule, B, vs="val_loo"):
        rs = self.sel(s, rule, B, vs)
        if not rs:
            return "n/a"
        if all(r is None for r in rs):
            return "never*"
        if all(r is not None and A2.pstr(r) == "nothing (never)" for r in rs):
            return "off° (0 / 0)"
        n = sum(r is None for r in rs)
        return (f"{V1.fmt(self.vals(s, rule, B, 'fail_saved', vs))} ({V1.fmt(self.vals(s, rule, B, 'succ_lost', vs))})"
                + (f" †{n}" if n else ""))

    def env(self, s, rule):
        pts = defaultdict(list)
        for r in self.R[s]["rows"]:
            if r["rule"] == rule:
                pts[(r["alpha"], r["c"], r["det_alpha"], r["timer_alpha"])].append((r["test_succ_lost"], r["test_fail_saved"]))
        P = [(np.mean([p[0] for p in v]), np.mean([p[1] for p in v])) for v in pts.values()]
        return V1.envelope_area(P) if P else float("nan")

    def at_alpha(self, s, rule, al, key, split="test"):
        return [r[f"{split}_{key}"] for r in self.R[s]["rows"] if r["rule"] == rule and r["alpha"] == al]


def boot_table(R, settings, B):
    L = ["| setting | pair | Δ saved | strat (mean) | task (mean) | strat (s0) | task (s0) | Δ lost | strat (mean) | task (mean) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for s in settings:
        for b in R[s]["boot"]:
            if b["budget"] != B:
                continue
            iv = lambda k: f"[{100*b[k+'_lo']:+.1f}, {100*b[k+'_hi']:+.1f}]"  # noqa: E731
            L.append(f"| {s} | {b['pair']} | {100*b['d_saved']:+.1f} | {iv('strat_saved_mean')} | {iv('task_saved_mean')} | "
                     f"{iv('strat_saved_seed0')} | {iv('task_saved_seed0')} | {100*b['d_lost']:+.1f} | "
                     f"{iv('strat_lost_mean')} | {iv('task_lost_mean')} |")
    return L


BOOT_NOTE = ("Δ = rule 1 minus rule 2 in percentage points; selected parameters held fixed; 2,000 paired resamples "
             "of the pooled test episodes; `strat` = resampled within outcome, `task` = task-cluster; `mean` = mean over "
             "seeds of per-seed statistics on common resamples, `s0` = seed 0. The two rules are NOT at the same "
             "realised loss: read Δ saved together with Δ lost.")


def summary_unseen(R, settings):
    T = Tab(R)
    rules = ["full_global", "feat_only_global", "stac_cumsum_global", "timer_pooled"]
    L = ["# Experiment H, unseen-task protocol (U)", "",
         "Script `scripts/opv_extra.py --part unseen`. Folds `unseen_*` of results/audit_CV: every task is a test task "
         "exactly once and never appears in that fold's train or val split. No task history -> no gate, no per-task "
         "timer. `<det>_global`: tau = fcp_tau(whole-episode max of the fold's VAL successes, from OTHER tasks, alpha); "
         "`timer_pooled`: one threshold for all tasks = (1-alpha) quantile ('higher') of the train+val success lengths "
         "of the other tasks, abort at call Q+1. Test numbers in %, summed over the folds; probes mean ± sd over 3 seeds. "
         "Val-selected points: leave-one-out for calibration successes, as v2. `never` = 0 / 0.", ""]
    L += ["## Counts and task lengths", "", "| setting | folds | test episodes (unique) | failures | tasks | val successes per fold | "
          "median success length per task (min / median / max) | pooled 90 % success length | median failure length |",
          "|---|---|---|---|---|---|---|---|---|"]
    for s in settings:
        i = R[s]["info"]
        m = i["succ_len_median_per_task"]
        L.append(f"| {s} | {len(i['folds'])} | {i['n_test_total']} ({i['n_test_unique']}) | {i['n_fail']} | {i['n_tasks']}"
                 f"{' (' + str(i['n_tasks_without_success']) + ' without success)' if i['n_tasks_without_success'] else ''} | "
                 f"{', '.join(map(str, i['n_val_succ_per_fold']))} | {m['min']:.0f} / {m['median']:.0f} / {m['max']:.0f} | "
                 f"{i['succ_len_pooled_q90']:.0f} | {i['fail_len_median']:.0f} |")
    L.append("")
    L += ["## Calibration transfer: nominal alpha vs realised TEST successes lost (%) (val LOO loss in parentheses)", "",
          "| setting | rule | " + " | ".join(f"a={a:g}" for a in NOMINAL) + " |", "|---|---|" + "---|" * len(NOMINAL)]
    for s in settings:
        for rule in rules:
            cells = []
            for al in NOMINAL:
                t = T.at_alpha(s, rule, al, "succ_lost")
                v = T.at_alpha(s, rule, al, "succ_lost", "val_loo")
                cells.append(f"{V1.fmt(t)} ({100*np.mean(v):.1f})" if t else "n/a")
            L.append(f"| {s} | {rule} | " + " | ".join(cells) + " |")
    L.append("")
    for key, title in [("fail_saved", "failure time saved"), ("fail_caught", "failures caught")]:
        L += [f"## Test {title} (%) at nominal alpha", "", "| setting | rule | " + " | ".join(f"a={a:g}" for a in NOMINAL) + " |",
              "|---|---|" + "---|" * len(NOMINAL)]
        for s in settings:
            for rule in rules:
                L.append(f"| {s} | {rule} | " + " | ".join(V1.fmt(T.at_alpha(s, rule, al, key)) for al in NOMINAL) + " |")
        L.append("")
    L += ["## Val-selected operating points: test failure time saved % (realised test successes lost %)", ""]
    for B in BUDGETS:
        L += [f"### Budget {B:.0%}", "", "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
        for rule in rules:
            L.append(f"| {rule} | " + " | ".join(T.cell(s, rule, B) for s in settings) + " |")
        L += ["", "Realised test loss minus budget (percentage points; mean over seeds):", "",
              "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
        for rule in rules:
            cells = []
            for s in settings:
                rs = T.sel(s, rule, B)
                v = [100 * (r["test_succ_lost"] - B) for r in rs if r]
                cells.append((f"{np.mean(v):+.1f}" + (f" (seeds {', '.join(f'{x:+.1f}' for x in v)})" if len(v) > 1 else ""))
                             if v else "infeasible")
            L.append(f"| {rule} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Paired bootstrap", "", BOOT_NOTE, ""]
    for B in BUDGETS:
        L += [f"### Budget {B:.0%}", ""] + boot_table(R, settings, B) + [""]
    L += ["## AUC20 of the test frontier (optimistic)", "", "| rule | " + " | ".join(settings) + " |", "|---|" + "---|" * len(settings)]
    for rule in rules:
        L.append(f"| {rule} | " + " | ".join(f"{100*T.env(s, rule):.1f}" for s in settings) + " |")
    L += ["", "Files: `unseen_frontier.csv`, `unseen_selected.csv`, `unseen_bootstrap.csv`.", ""]
    (OUT / "summary_unseen.md").write_text("\n".join(L) + "\n")


def summary_hs(R, settings):
    T = Tab(R)
    v2 = defaultdict(list)
    for r in csv.DictReader((OUT / "selected.csv").open()):
        if r["val_split"] == "val_loo":
            v2[(r["setting"], r["rule"], float(r["budget"]))].append((float(r["test_fail_saved"]), float(r["test_succ_lost"])))
    rows = [("(3) gate + timer", "gate+timer"), ("(5) gate + ActProbe action-only OR timer", "gate+feat_only_global OR timer"),
            ("(6) ActProbe as published", "full_global"), ("(7) gate + ActProbe OR timer", "gate+full_global OR timer"),
            ("SAFE-MLP, global tau", "safe_mlp_global"), ("SAFE-LSTM, global tau", "safe_lstm_global"),
            ("gate + SAFE-MLP OR timer", "gate+safe_mlp_global OR timer"),
            ("gate + SAFE-LSTM OR timer", "gate+safe_lstm_global OR timer"),
            ("start gate (first-call hidden state) alone", "start_gate"),
            ("gate + start gate OR timer (level 1)", "gate+start_gate OR timer")]
    L = ["# Experiment H, hidden-state probes (S), seen protocol", "",
         "Script `scripts/opv_extra.py --part hs`. Source: results/audit_HS/runs/<setting>/seen_<k>/<det>/seed<S>/"
         "{test,val}.{npz,json} (written by scripts/hs_train.py / hs_baselines.py; folds = experiment C's seen folds, "
         "ids asserted identical). Detectors found there: safe_mlp, safe_lstm, safe_mlp_tdqc, safe_lstm_tdqc (3 seeds, "
         "trained, VAL scores stored), hs0_logreg / hs0_3_logreg (logistic regression on the first-call / first-3-call "
         "hidden state, train split only, constant over the episode), cosine_knn, task_prior, stac_cumsum, step_index "
         "(deterministic, seed0). Validation scores exist for all of them, so every threshold is calibrated on val "
         "successes as in v2 (no recomputation needed). Note: SAFE (repo train_safe_*.py) and ActProbe "
         "(train_actprobe.py) both select their checkpoint by val AUC, so val is used for model selection and for "
         "calibration alike for all learned probes. `start_gate`: abort at call 0 (do not start) when the hs0_logreg "
         "score >= tau, tau = fcp_tau of the val successes' first-call scores (non-gated tasks only when combined with "
         "a gate). Timer: v2 (per task; off for tasks with < 5 train+val successes). Grids/selection/bootstrap as v2.", ""]
    for B in [0.10, 0.05]:
        L += [f"## Decomposition rows, budget {B:.0%}: test failure time saved % (realised test successes lost %)", "",
              "| row | rule | " + " | ".join(settings) + " | AUC20 (optimistic) " + " / ".join(settings) + " |",
              "|---|---|" + "---|" * len(settings) + "---|"]
        for lab, rule in rows:
            L.append(f"| {lab} | `{rule}` | " + " | ".join(T.cell(s, rule, B) for s in settings) + " | " +
                     " / ".join(f"{100*T.env(s, rule):.1f}" for s in settings) + " |")
        L.append("")
    # consistency with v2
    L += ["## Consistency with v2 (rows recomputed here vs results/opvalue/selected.csv)", ""]
    for s in settings:
        for _, rule in rows[:4]:
            for B in BUDGETS:
                mine = [(round(r["test_fail_saved"], 10), round(r["test_succ_lost"], 10)) if r else (0.0, 0.0)
                        for r in T.sel(s, rule, B)]
                old = [(round(a, 10), round(b, 10)) for a, b in v2.get((s, rule, B), [])]
                L.append(f"- {s} / {rule} / B={B:.0%}: {'identical' if sorted(mine) == sorted(old) else 'DIFFERENT ' + str(mine) + ' vs ' + str(old)}")
    L += ["", "## Paired bootstrap", "", BOOT_NOTE, ""]
    for B in BUDGETS:
        L += [f"### Budget {B:.0%}", ""] + boot_table(R, settings, B) + [""]
    L += ["## Chosen parameters (per seed)", ""]
    for s in settings:
        for _, rule in rows:
            L.append(f"- {s} / {rule}: 5 %: " + "; ".join(A2.pstr(r) for r in T.sel(s, rule, 0.05)) + " | 10 %: " +
                     "; ".join(A2.pstr(r) for r in T.sel(s, rule, 0.10)))
    L += ["", "Files: `hs_frontier.csv`, `hs_selected.csv`, `hs_bootstrap.csv`.", ""]
    (OUT / "summary_hs.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["unseen", "hs"], required=True)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    assert A2.selftest_loo()
    if a.part == "unseen":
        settings = V1.SETTINGS
        dets = [("full", "cv", "full"), ("feat_only", "cv", "feat_only"), ("stac_cumsum", "cv", "stac_cumsum")]
        prot = "unseen"
    else:
        settings = ["pi05_robocasa", "pi05_robocasa_multistage"]
        dets = [("full", "cv", "full"), ("feat_only", "cv", "feat_only"), ("safe_mlp", "hs", "safe_mlp"),
                ("safe_lstm", "hs", "safe_lstm"), ("hs0_logreg", "hs", "hs0_logreg")]
        prot = "seen"
    jobs = []
    for s in settings:
        folds = sorted((p.stem for p in (CV / "folds" / s).glob(f"{prot}_*.json")), key=lambda x: int(x.split("_")[-1]))
        jobs.append((a.part, s, folds, dets))
    with Pool(max(1, min(a.procs, 2))) as pool:
        res = pool.map(run, jobs)
    R = {x["setting"]: x for x in res}
    prefix = "unseen" if a.part == "unseen" else "hs"
    write_csvs(prefix, res)
    json.dump({s: dict(info=R[s]["info"], kinds=R[s]["kinds"]) for s in R}, (OUT / f"{prefix}_info.json").open("w"),
              indent=1, default=str)
    (summary_unseen if a.part == "unseen" else summary_hs)(R, settings)
    print(f"{a.part}: rows {sum(len(x['rows']) for x in res)}, bootstrap rows {sum(len(x['boot']) for x in res)}")


if __name__ == "__main__":
    main()
