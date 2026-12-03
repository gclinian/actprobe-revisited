"""Experiment H3 follow-up: which failures does each level catch? Failure-type and twin-pattern breakdown of the
val-selected operating points of scripts/opv_own.py (results/opvalue_own/selected.csv), test folds pooled.

Operating points are NOT re-selected: the parameters of selected.csv (val_loo) are turned back into v2 specs, the
episode abort times are recomputed with opv_own.OwnSetting (imported), and the recomputed test successes lost /
failure time saved are asserted to equal selected.csv.
Per (setting, budget, rule, failure type):
  n                    test failures of the type (over the 5 seen folds every episode is a test episode once)
  stopped_or_refused   share with a < L (refused: a = 0, never started; stopped: aborted while running)
  time_saved           share of the type's failing time saved: sum (L - min(a, L)) / sum L
  timing (failures stopped or refused that have a t_event): refused = before the event (never started); running
                       stops by d = (a - 1) - c_e, with c_e = floor(t_event / 10) the event call (0-based) and a - 1
                       the 0-based call after which the episode was aborted (the alarm call; owntypes_analysis.py
                       convention): before d < 0, within 5 d in 0..5, later d > 5; median d over running stops.
  composition          the type's share of the rule's total saved failing time (sums to 100 % over types).
Failure types: results/own/labels_v3.jsonl `type`, raw types with < 15 failures over ALL suites merged into `other`
(as results/own/failure_types.md). Twin pattern: systematic = the twin (same initial state, other noise seed) also
failed; chance = the twin succeeded (results/own/twin_pairs.csv).
Bootstrap: 2,000 resamples of twin groups (initial states) within outcome pattern SS / FS / FF (as opv_own.py), for
the per-type and per-pattern saved shares of rules (3), (5), (6), (R0).
Probes: included only if results/own/audit/MILESTONE_final exists (then the probe families of selected.csv).

Usage: source env.sh; OMP_NUM_THREADS=1 python -B scripts/opv_own_types.py
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opv_own as OW  # noqa: E402
from opv_analysis import INF, counts, ratios  # noqa: E402

RUN = OW.RUN
MIN_TYPE = 15
REPLAN = 10
N_BOOT = 2000
BOOT_SEED = 20261118
RULES = [("(1) task gate", "task_gate"), ("(2) timer", "timer"), ("(3) gate + timer", "gate+timer"),
         ("(5) STAC-Single alone", "stac_cumsum_global"), ("(6) gate + STAC-Single OR timer", "gate+stac_cumsum_global OR timer"),
         ("(R0) replicate gate", "rep_gate"), ("(R6) replicate gate, then (6)", "rep+gate+stac_cumsum_global OR timer")]
BOOT_RULES = ["gate+timer", "stac_cumsum_global", "gate+stac_cumsum_global OR timer", "rep_gate"]


def load_types(path):
    L = [json.loads(l) for l in open(path)]
    raw = Counter(e["type"] for e in L if not e["success"])
    keep = {t for t, n in raw.items() if n >= MIN_TYPE and t != "other"}
    types = sorted(keep, key=lambda t: (-raw[t], t)) + ["other"]
    lab = {}
    for e in L:
        mt = "success" if e["success"] else (e["type"] if e["type"] in keep else "other")
        lab[e["key"]] = dict(mtype=mt, c_event=None if e.get("t_event") is None else int(e["t_event"]) // REPLAN,
                             success=bool(e["success"]))
    merged = {t: n for t, n in raw.items() if t not in keep}
    return lab, types, merged


def spec_from(row, S):
    rule = row["rule"]
    rep = rule.startswith("rep")
    c = INF
    if row["c"] not in ("", "off"):
        cands = [x for x in S.cuts if x != INF and abs(x - float(row["c"])) < 1e-5]
        assert len(cands) == 1, (rule, row["c"])
        c = cands[0]
    det = None
    if row["det_alpha"] != "":
        det = rule.replace("rep+", "").replace("gate+", "").replace(" OR timer", "").replace("_global", "")
    return dict(rule=rule, c=c, det=det, seed=row["seed"] if det else "det", mode="global",
                da=float(row["det_alpha"]) if row["det_alpha"] != "" else None,
                ta=float(row["timer_alpha"]) if row["timer_alpha"] != "" else None, rep=rep)


def pct(x):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results/own/audit")
    ap.add_argument("--out", default="results/opvalue_own")
    ap.add_argument("--settings", nargs="+", default=["all40", "libero_10"])
    ap.add_argument("--labels", default="results/own/labels_v3.jsonl")
    ap.add_argument("--twins", default="results/own/twin_pairs.csv")
    a = ap.parse_args()
    rp = lambda p: Path(p) if Path(p).is_absolute() else RUN / p  # noqa: E731
    root, out = rp(a.root), rp(a.out)
    lab, types, merged = load_types(rp(a.labels))
    sj = json.loads((out / "sanity.json").read_text())
    best = {k: v[0] for k, v in sj.get("best_probe", {}).items()}
    sel = [r for r in csv.DictReader((out / "selected.csv").open()) if r["val_split"] == "val_loo"]
    rows_t, rows_c, rows_p, rows_b, checks = [], [], [], [], []
    rules_by = {}
    for s in a.settings:
        folds = [f"seen_{k}" for k in range(5)]
        bp = best.get(s)
        rules = list(RULES)
        dets = [("stac_cumsum", "stac_single")]
        if bp:
            rules += [(f"(P) {bp} alone", f"{bp}_global"), (f"(P6) gate + {bp} OR timer", f"gate+{bp}_global OR timer")]
            dets.append((bp, bp) if OW.probe_complete(root, s, folds, bp) else (bp, f"@all40:{bp}"))
        rules_by[s] = rules
        S = OW.OwnSetting(root, s, folds, dets, [], "off", rp(a.twins), "started", ())
        ids = [i for f in folds for i in S.F[f]["split"]["test"]["ids"]]
        y, L, grp = S.test_cat("y"), S.test_cat("L"), S.test_cat("group")
        twf = S.test_cat("twin_fail")
        assert len(set(ids)) == len(ids) == len(S.meta)
        for i, yy in zip(ids, y):
            assert lab[i]["success"] == (yy == 0), i
        mt = np.array([lab[i]["mtype"] for i in ids])
        ce = np.array([np.nan if lab[i]["c_event"] is None else lab[i]["c_event"] for i in ids], float)
        fl = y == 1
        # bootstrap weights: twin groups within outcome pattern
        gu, gid = np.unique(grp, return_inverse=True)
        gpat = np.bincount(gid, weights=y, minlength=len(gu)).astype(int)
        rng = np.random.default_rng(BOOT_SEED)
        gw = np.zeros((N_BOOT, len(gu)), np.float32)
        for p in (0, 1, 2):
            idx = np.nonzero(gpat == p)[0]
            dr = rng.integers(0, len(idx), (N_BOOT, len(idx)))
            for b in range(N_BOOT):
                gw[b] += np.bincount(idx[dr[b]], minlength=len(gu))
        W = gw[:, gid]

        def seed_stats(a_):
            saved = np.where(fl, L - np.minimum(a_, L), 0.0)
            stopped = fl & (a_ < L)
            refused = fl & (a_ == 0)
            d = (a_ - 1) - ce
            tot_saved = saved.sum()
            T, C, P, Bv = [], [], [], {}
            for t in types + ["ALL"]:
                m = fl & ((mt == t) if t != "ALL" else True)
                ev = (stopped & m) & ~np.isnan(ce)
                dd = d[ev & ~refused]
                ne = int(ev.sum())
                T.append(dict(type=t, feasible=True, n=int(m.sum()), n_with_event=int((m & ~np.isnan(ce)).sum()),
                              stopped_or_refused=stopped[m].mean() if m.any() else float("nan"),
                              refused=refused[m].mean() if m.any() else float("nan"),
                              time_saved=saved[m].sum() / L[m].sum() if m.any() else float("nan"),
                              n_stop_event=ne,
                              ev_refused=(refused & ev).sum() / ne if ne else float("nan"),
                              ev_before=(dd < 0).sum() / ne if ne else float("nan"),
                              ev_0_5=((dd >= 0) & (dd <= 5)).sum() / ne if ne else float("nan"),
                              ev_later=(dd > 5).sum() / ne if ne else float("nan"),
                              median_d=float(np.median(dd)) if len(dd) else float("nan"),
                              n_running_stop_event=int(len(dd))))
                if t != "ALL":
                    C.append(dict(type=t, saved_calls=float(saved[m].sum()),
                                  share_of_saved=saved[m].sum() / tot_saved if tot_saved else float("nan")))
            for pname, m in [("systematic (twin failed)", fl & twf), ("chance (twin succeeded)", fl & ~twf)]:
                P.append(dict(pattern=pname, n=int(m.sum()), stopped_or_refused=stopped[m].mean(), refused=refused[m].mean(),
                              time_saved=saved[m].sum() / L[m].sum(),
                              share_of_saved=saved[m].sum() / tot_saved if tot_saved else float("nan")))
            groups = [(t, fl & (mt == t)) for t in types] + [("systematic", fl & twf), ("chance", fl & ~twf)]
            with np.errstate(invalid="ignore", divide="ignore"):
                for t, m in groups:
                    Bv[t] = (int(m.sum()), saved[m].sum() / L[m].sum(), (W[:, m] @ saved[m]) / (W[:, m] @ L[m]))
                ms, mc = fl & twf, fl & ~twf
                Bv["systematic - chance"] = (int(fl.sum()), saved[ms].sum() / L[ms].sum() - saved[mc].sum() / L[mc].sum(),
                                             (W[:, ms] @ saved[ms]) / (W[:, ms] @ L[ms]) - (W[:, mc] @ saved[mc]) / (W[:, mc] @ L[mc]))
            return T, C, P, Bv

        def agg(dicts):
            """Mean over seeds of per-seed values (identical fields kept); + sd of time_saved / share_of_saved."""
            out_ = {}
            for k in dicts[0]:
                vs = [x[k] for x in dicts]
                if all(v == vs[0] for v in vs) or isinstance(vs[0], str):
                    out_[k] = vs[0]
                else:
                    out_[k] = float(np.nanmean(np.array(vs, float))) if not all(np.isnan(np.array(vs, float))) else float("nan")
            for k in ("time_saved", "share_of_saved"):
                if k in dicts[0]:
                    out_[k + "_sd"] = float(np.std([x[k] for x in dicts], ddof=1)) if len(dicts) > 1 else 0.0
            out_["n_seeds"] = len(dicts)
            return out_

        for B in ["0.1", "0.05"]:
            for lab_r, rule in rules:
                cand = sorted([r for r in sel if r["setting"] == s and r["rule"] == rule and r["budget"] == B], key=lambda r: r["seed"])
                if not cand:
                    continue
                base = dict(setting=s, budget=float(B), row=lab_r, rule=rule, seed="mean" if len(cand) > 1 else cand[0]["seed"])
                if all(r["feasible"] != "True" for r in cand):
                    rows_t.append(dict(base, type="ALL", n=int(fl.sum()), feasible=False))
                    continue
                per = []
                for row in cand:
                    if row["feasible"] != "True":       # infeasible seed counts as never stop (0 / 0), as in opv_own.py
                        per.append(seed_stats(np.full(len(y), INF)))
                        continue
                    a_ = S.test_episode_arrays(spec_from(row, S))
                    rr = ratios(counts(a_, y, L))
                    ok = abs(rr["fail_saved"] - float(row["test_fail_saved"])) < 1e-9 and abs(rr["succ_lost"] - float(row["test_succ_lost"])) < 1e-9
                    checks.append(dict(setting=s, budget=B, rule=rule, seed=row["seed"], ok=ok))
                    assert ok, (s, B, rule, row["seed"], rr, row["test_fail_saved"], row["test_succ_lost"])
                    per.append(seed_stats(a_))
                base["n_infeasible_seeds"] = sum(r["feasible"] != "True" for r in cand)
                for j in range(len(per[0][0])):
                    rows_t.append(dict(base, **agg([x[0][j] for x in per])))
                for j in range(len(per[0][1])):
                    rows_c.append(dict(base, **agg([x[1][j] for x in per])))
                for j in range(len(per[0][2])):
                    rows_p.append(dict(base, **agg([x[2][j] for x in per])))
                if rule in BOOT_RULES or (bp and rule in (f"{bp}_global", f"gate+{bp}_global OR timer")):
                    for g in per[0][3]:
                        n = per[0][3][g][0]
                        pt = float(np.mean([x[3][g][1] for x in per]))
                        v = np.mean([x[3][g][2] for x in per], axis=0)
                        v = v[np.isfinite(v)]
                        rows_b.append(dict(base, group=g, n=n, point=pt, lo=float(np.percentile(v, 2.5)),
                                           hi=float(np.percentile(v, 97.5)), nvalid=len(v)))
        print(f"[{s}] done", flush=True)
    for name, R in [("types_breakdown", rows_t), ("types_composition", rows_c), ("types_twin_pattern", rows_p), ("types_bootstrap", rows_b)]:
        with (out / f"{name}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in R for k in r)))
            w.writeheader()
            w.writerows(R)
    write_md(out, a, types, merged, best, rules_by, rows_t, rows_c, rows_p, rows_b, checks)
    print(f"checks {sum(c['ok'] for c in checks)}/{len(checks)} recomputed points match selected.csv; wrote {out}/summary_types.md")


def write_md(out, a, types, merged, best, rules_by, rows_t, rows_c, rows_p, rows_b, checks):
    L = ["# Experiment H3 follow-up: which failures does each level catch? (own SmolVLA + LIBERO, seen protocol)", "",
         "Script `scripts/opv_own_types.py`. Operating points = the val-selected points of `selected.csv` "
         "(`scripts/opv_own.py`, val_loo), not re-selected; abort times recomputed and checked against selected.csv "
         f"({sum(c['ok'] for c in checks)}/{len(checks)} points match exactly). Test folds pooled (every episode once). "
         "Failure types: `results/own/labels_v3.jsonl`, raw types with < 15 failures over all suites merged into "
         f"`other` ({', '.join(f'{k} {v}' for k, v in sorted(merged.items()))}). Probes: the best probe by validation "
         "(`sanity.json` best_probe: highest seed-mean val failure time saved of the probe alone at 10 %): "
         + "; ".join(f"{k}: {v}" for k, v in best.items() if k in a.settings) + ". Probe rows (`(P)`, `(P6)`) = mean over "
         "the 3 training seeds of the per-seed values (each seed at its own val-selected point; medians: mean of the "
         "per-seed medians; bootstrap: mean over seeds of per-seed statistics on common resamples). libero_10 uses the "
         "all40-trained probe restricted to its episodes (thresholds calibrated on libero_10 val successes, see "
         "summary.md).", "",
         "Columns: n = test failures of the type; stop % = stopped while running or refused (a < L); refused % = never "
         "started (task gate / replicate gate); saved % = share of the type's failing time saved. Timing over the "
         "stopped-or-refused failures WITH a t_event (n ev): `never started` (refused, counted as before the event), "
         "`before` = running stop at a call before the event call (d < 0), `0-5` = event call or 1-5 calls after, "
         "`later` = > 5 calls after; d = abort call (0-based) - event call (floor(t_event / 10), owntypes_analysis.py "
         "convention); median d over running stops only. 1 call = 0.5 s. A failure never stopped is not in the timing "
         "columns.", ""]
    T = defaultdict(list)
    for r in rows_t:
        T[(r["setting"], r["budget"])].append(r)
    for (s, B), rs in T.items():
        L += [f"## {s}, budget {B:.0%}", ""]
        rules = rules_by[s]
        for lab_r, rule in rules:
            rr = [r for r in rs if r["rule"] == rule]
            if not rr:
                continue
            if not rr[0]["feasible"]:
                L += [f"### {lab_r} `{rule}`: never* (no point meets the budget on val)", ""]
                continue
            L += [f"### {lab_r} `{rule}`", "", "| type | n | stop % | refused % | saved % | n ev | never started % | before % | 0-5 % | later % | median d | share of rule's saved time % |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
            comp = {r["type"]: r["share_of_saved"] for r in rows_c if r["setting"] == s and r["budget"] == B and r["rule"] == rule}
            for r in rr:
                md = "–" if math.isnan(r["median_d"]) else f"{r['median_d']:+.0f}"
                L.append(f"| {r['type']} | {r['n']} | {pct(r['stopped_or_refused'])} | {pct(r['refused'])} | {pct(r['time_saved'])} | "
                         f"{r['n_stop_event']:.{0 if float(r['n_stop_event']).is_integer() else 1}f} | {pct(r['ev_refused'])} | {pct(r['ev_before'])} | {pct(r['ev_0_5'])} | "
                         f"{pct(r['ev_later'])} | {md} | {pct(comp.get(r['type'], 1.0 if r['type'] == 'ALL' else float('nan')))} |")
            L.append("")
        # compact cross-rule tables
        feas = [(lab_r, rule) for lab_r, rule in rules if any(r["rule"] == rule and r["feasible"] for r in rs)]
        L += [f"### {s}, {B:.0%}: share of each type's failing time saved % (all rules)", "",
              "| type | n | " + " | ".join(l.split(" ")[0] for l, _ in feas) + " |", "|---|---|" + "---|" * len(feas)]
        for t in types + ["ALL"]:
            cells = []
            for _, rule in feas:
                r = [x for x in rs if x["rule"] == rule and x["type"] == t][0]
                cells.append(pct(r["time_saved"]) + (f" ± {100*r['time_saved_sd']:.1f}" if r.get("n_seeds", 1) > 1 else ""))
            n = [x for x in rs if x["type"] == t and x.get("feasible")][0]["n"]
            L.append(f"| {t} | {n} | " + " | ".join(cells) + " |")
        L += ["", f"### {s}, {B:.0%}: composition of each rule's saved failing time by type % (columns sum to 100)", "",
              "| type | " + " | ".join(l.split(" ")[0] for l, _ in feas) + " |", "|---|" + "---|" * len(feas)]
        for t in types:
            cells = [pct([x for x in rows_c if x["setting"] == s and x["budget"] == B and x["rule"] == rule and x["type"] == t][0]["share_of_saved"])
                     for _, rule in feas]
            L.append(f"| {t} | " + " | ".join(cells) + " |")
        L += ["", f"### {s}, {B:.0%}: by twin pattern (share of failing time saved %; stop %; share of the rule's saved time %)", "",
              "| rule | systematic n | saved % | stop % | share of saved % | chance n | saved % | stop % | share of saved % |",
              "|---|---|---|---|---|---|---|---|---|"]
        for lab_r, rule in feas:
            ps = [x for x in rows_p if x["setting"] == s and x["budget"] == B and x["rule"] == rule]
            sy, ch = ps[0], ps[1]
            L.append(f"| {lab_r} | {sy['n']} | {pct(sy['time_saved'])} | {pct(sy['stopped_or_refused'])} | {pct(sy['share_of_saved'])} | "
                     f"{ch['n']} | {pct(ch['time_saved'])} | {pct(ch['stopped_or_refused'])} | {pct(ch['share_of_saved'])} |")
        L.append("")
        bb = [x for x in rows_b if x["setting"] == s and x["budget"] == B]
        if bb:
            br = list(dict.fromkeys(x["rule"] for x in bb))
            L += [f"### {s}, {B:.0%}: bootstrap (2,000 resamples of twin groups within SS / FS / FF) of the share of failing time saved %", "",
                  "| group | n | " + " | ".join(f"`{r}`" for r in br) + " |", "|---|---|" + "---|" * len(br)]
            for g in types + ["systematic", "chance", "systematic - chance"]:
                cells, n = [], ""
                for r in br:
                    x = [z for z in bb if z["rule"] == r and z["group"] == g]
                    if not x:
                        cells.append("–")
                        continue
                    x = x[0]
                    n = x["n"]
                    sg = "+" if g == "systematic - chance" else ""
                    cells.append(f"{100*x['point']:{sg}.1f} [{100*x['lo']:{sg}.1f}, {100*x['hi']:{sg}.1f}]")
                L.append(f"| {g} | {n} | " + " | ".join(cells) + " |")
            L.append("")
    L += ["## Files", "", "`results/opvalue_own/`: `types_breakdown.csv` (one row per setting x budget x rule x type, incl. "
          "ALL), `types_composition.csv`, `types_twin_pattern.csv`, `types_bootstrap.csv`.", ""]
    (out / "summary_types.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
