"""[exp-M0] Screening runner: fit a variant on "fit", score "dev", compute the §4b panel per setting and protocol
(and means), enforce the budget, append one row to results/method/screen.tsv, write per-variant details and
regenerate the leaderboard results/method/screen.md.

  python -B scripts/m_screen.py --variant NAME --commit HASH [--settings ...] [--protocols seen unseen]
  python -B scripts/m_screen.py --leaderboard-only

NAME: a registry variant (src/method/variants/__init__.py), a harness reference (ref_*), `gate_timer` (decision
reference without detector) or a saved-score reference (actprobe, action_only, instr_only, r3_ev_bal10,
r3_comp_res10: ActProbe-family / round-3 runs' saved VALIDATION scores = dev of the seen protocol, read through
data.load_saved with GPU-0 provenance; seed mean of per-seed panels; no score on the task-disjoint unseen dev).

Budget: CPU seconds of fit + score (time.process_time of every worker process, one thread each), summed over all
settings, protocols and folds, at most --budget-s (1200 = 20 CPU-minutes). Workers check the shared total after
every fold and stop when it is exceeded (row status `over_budget`, no panel); RLIMIT_CPU is a hard backstop.
Panel computation (metrics) is harness overhead and not counted. Dev labels are removed from every record before
score() is called. Test folds are never read.
"""
import argparse
import csv
import datetime as dt
import fcntl
import json
import math
import os
import resource
import sys
import time
import traceback
from multiprocessing import Pool, Value
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
for v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[v] = "1"
RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
import numpy as np  # noqa: E402

from method import data as D  # noqa: E402
from method import panel as P  # noqa: E402
from method import variants as VR  # noqa: E402
from method.variants.base import Ctx  # noqa: E402

OUT = RUN / "results/method"
TSV = OUT / "screen.tsv"
METRICS = ["run25", "run50", "paper", "dec10", "lost10", "dec5", "lost5", "far_sd", "far_max"]
SAVED = {"actprobe": ("full", "full", "ActProbe as published (full: features + time + instruction), saved val scores"),
         "action_only": ("feat_only", "feat_only", "ActProbe action-only (feat_only), saved val scores"),
         "instr_only": ("lang_only", "lang_only", "ActProbe instruction-only (lang_only), saved val scores"),
         "r3_ev_bal10": ("ev_bal10", "ev_bal10", "round 3 best evidence model (10 features, task-balanced; no prior), saved val scores"),
         "r3_comp_res10": ("comp_ev_res10", "ev_res10", "round 3 composed detector (prior + 10-feature residual evidence), saved val scores")}
CNT = None
STOP = None


class OverBudget(Exception):
    pass


def init(cnt, stop, budget):
    global CNT, STOP
    CNT, STOP = cnt, stop
    lim = int(budget) + 120
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (lim, lim + 60))
    except (ValueError, OSError):
        pass
    try:
        import torch
        torch.set_num_threads(1)
    except Exception:
        pass


def strip(e):
    return {k: v for k, v in e.items() if k != "label"}


# ------------------------------------------------------------------------------------------- worker
def run_setting(args):
    name, b, protocols, budget = args
    res = dict(setting=b, cells={}, cpu=0.0, wall=0.0, folds={}, status="ok", error=None, info={})
    try:
        if name in SAVED:
            return saved_ref(name, b, protocols, res)
        for prot in protocols:
            per_fold = {}
            for f in D.folds(b, prot):
                if STOP.value:
                    raise OverBudget()
                sp = D.screening_split(b, f)
                ctx = Ctx(b, f, sp, D)
                fit_eps = D.episodes(b, sp["fit"])
                dev_eps = [strip(e) for e in D.episodes(b, sp["dev"])]
                t0, w0 = time.process_time(), time.time()
                if name == "gate_timer":
                    out = [(np.zeros(e["length"]), np.zeros(e["length"])) for e in dev_eps]
                else:
                    v = VR.make(name)
                    v.fit(ctx, fit_eps)
                    out = v.score(ctx, dev_eps)
                    if hasattr(v, "best_epoch"):
                        res["info"][f] = dict(best_epoch=v.best_epoch, inner_val=v.inner_val)
                    if hasattr(v, "w") and name.startswith("d13"):
                        res["info"][f] = dict(weights=[float(x) for x in v.w])
                dcpu, dwall = time.process_time() - t0, time.time() - w0
                assert len(out) == len(dev_eps)
                for e, (s, ev) in zip(dev_eps, out):
                    assert len(s) == e["length"] and len(ev) == e["length"], (name, f)
                    assert np.isfinite(s).all() and np.isfinite(ev).all(), (name, f, e["audit_id"])
                per_fold[f] = {e["audit_id"]: (np.asarray(s, float), np.asarray(ev, float)) for e, (s, ev) in zip(dev_eps, out)}
                res["cpu"] += dcpu
                res["wall"] += dwall
                res["folds"][f] = dcpu
                with CNT.get_lock():
                    CNT.value += dcpu
                    if CNT.value > budget:
                        STOP.value = 1
                if STOP.value:
                    raise OverBudget()
            if name == "gate_timer":
                c = P.decision_value(b, prot, per_fold, extra_rules=("gate+timer",), with_det=False)
                res["cells"][prot] = {"dec10": c["gt10"], "lost10": c["gtlost10"], "dec5": c["gt5"], "lost5": c["gtlost5"],
                                      "params10": c["gt10_params"]}
            else:
                c = P.panel(b, prot, per_fold)
                c["params10"] = c.pop("dec10_params")
                c.pop("dec5_params", None)
                res["cells"][prot] = c
    except OverBudget:
        res["status"] = "over_budget"
    except Exception as ex:  # noqa: BLE001
        res["status"] = "error"
        res["error"] = "".join(traceback.format_exception(type(ex), ex, ex.__traceback__))[-3000:]
    return res


def saved_ref(name, b, protocols, res):
    det_s, det_e, _ = SAVED[name]
    for prot in protocols:
        if prot == "unseen":
            res["cells"][prot] = dict(missing="no score on the task-disjoint unseen dev split without retraining")
            continue
        per_seed, provs = [], []
        for seed in D.SEEDS:
            per_fold = {}
            for f in D.folds(b, prot):
                ss, eps, p1 = D.load_saved(b, f, det_s, seed, "val")
                se, eps2, p2 = (ss, eps, []) if det_e == det_s else D.load_saved(b, f, det_e, seed, "val")
                assert [e["audit_id"] for e in eps] == [e["audit_id"] for e in eps2]
                sp = D.screening_split(b, f)
                assert sorted(e["audit_id"] for e in eps) == sp["dev"]
                per_fold[f] = {e["audit_id"]: (s1, s2) for e, s1, s2 in zip(eps, ss, se)}
                provs += p1 + p2
            c = P.panel(b, prot, per_fold, snap=True)
            per_seed.append(c)
        cell = {}
        for k in per_seed[0]:
            vals = [c[k] for c in per_seed]
            if all(isinstance(v, (int, float)) for v in vals):
                cell[k] = float(np.mean(vals))
                if k in METRICS:
                    cell[k + "_seeds"] = [float(v) for v in vals]
            else:
                cell[k] = vals
        cell["params10"] = cell.pop("dec10_params", None)
        cell.pop("dec5_params", None)
        cell["provenance"] = D.cell_flag(provs, b)
        res["cells"][prot] = cell
    return res


# --------------------------------------------------------------------------------------------- tsv / md
def columns():
    cols = ["variant", "direction", "kind", "commit", "date", "status", "coverage", "cpu_seconds", "wall_seconds",
            "provisional", "n_valid_seen_cells"]
    for grp in ["seen", "unseen", "all"]:
        cols += [f"mean_{grp}_{m}" for m in METRICS]
    cols += [f"mean_seen_validonly_{m}" for m in METRICS]
    for b in D.SETTINGS:
        for prot in D.PROTOCOLS:
            cols += [f"{D.SHORT[b]}_{prot}_flag"] + [f"{D.SHORT[b]}_{prot}_{m}" for m in METRICS]
    return cols + ["notes", "description"]


def fmt(v):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return ""
    return f"{v:.3f}" if isinstance(v, float) else str(v)


def append_row(row):
    OUT.mkdir(parents=True, exist_ok=True)
    cols = columns()
    with open(OUT / ".screen.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        new = not TSV.exists()
        with TSV.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow({k: fmt(row.get(k)) for k in cols})


def read_rows():
    if not TSV.exists():
        return [], 0
    with TSV.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    latest = {}
    for r in rows:
        latest[r["variant"]] = r
    return list(latest.values()), len(rows)


def num(r, k):
    try:
        return float(r.get(k, ""))
    except ValueError:
        return float("nan")


def leaderboard(out_path=None, title=None):
    rows, n_all = read_rows()
    if not rows:
        return
    ref = {r["variant"]: r for r in rows}
    ap, st = ref.get("actprobe"), ref.get("ref_stac")
    ap25 = num(ap, "mean_seen_run25") if ap else float("nan")
    st25 = num(st, "mean_seen_run25") if st else float("nan")
    stu = num(st, "mean_unseen_run25") if st else float("nan")
    apdec = num(ap, "mean_seen_dec10") if ap else float("nan")
    ap_prov = bool(ap) and ap.get("provisional", "") != "valid"
    dag = "†" if ap_prov else ""
    ap_valid_n = int(num(ap, "n_valid_seen_cells")) if ap and math.isfinite(num(ap, "n_valid_seen_cells")) else 0
    for r in rows:
        a = num(r, "mean_seen_run25")
        d = num(r, "mean_seen_dec10")
        r["_A"] = a > ap25 and a > st25
        r["_B"] = d > apdec
    variants = [r for r in rows if r["kind"] == "variant"]
    refs = [r for r in rows if r["kind"] != "variant"]
    key = lambda r: -num(r, "mean_seen_run25") if math.isfinite(num(r, "mean_seen_run25")) else 1e9  # noqa: E731
    f1 = lambda x: "" if not math.isfinite(x) else f"{x:.1f}"  # noqa: E731
    fd = lambda x: "" if not math.isfinite(x) else f"{x:+.1f}"  # noqa: E731
    L = [f"# {title or 'Screening leaderboard'} (dev data; generated by scripts/m_screen.py from screen.tsv)", "",
         f"{len(variants)} variants screened ({n_all} rows in screen.tsv; the latest row per name is shown). Dev = "
         "validation part of each seen training fold / task-disjoint held-out training group of each unseen fold "
         "(src/method/data.py). All values x100 / %. Sorted by the mean dev same-task AUROC (RUN, q = 0.25) over the "
         "five SEEN settings (the only cells with an ActProbe reference).", "",
         "**† = PROVISIONAL**: a reference cell computed (partly) from GPU-0 original runs, or of a benchmark whose "
         "re-run is not complete (results/gpu0_rerun/valid/<group>/STATUS.json). Every Δ / promotion against a † "
         "reference is provisional too. Means over settings are given over all settings (with †) and over the "
         f"settings whose reference is valid (ActProbe: {ap_valid_n} of 5 seen settings valid"
         + (": that mean is not available yet" if ap_valid_n == 0 else "") + ").", "",
         f"**Promotion rule (§4b)**: (A) seen-mean RUN q.25 above ActProbe ({ap25:.1f}{dag}) AND above STAC-Single "
         f"({st25:.1f}); or (B) seen-mean decision value (gate + timer + alarm, 10 % budget) above gate + timer + "
         f"ActProbe ({apdec:.1f}{dag}). Unseen mean RUN q.25 of STAC-Single: {stu:.1f} (ActProbe has no score on the "
         "task-disjoint unseen dev).", "",
         f"| # | variant | D | seen RUN.25 | Δ ActProbe{dag} | Δ STAC | seen RUN.50 | seen paper | seen dec10 (lost) | Δ dec10 vs gate+timer+ActProbe{dag} | seen FA sd / worst | unseen RUN.25 | Δ STAC (unseen) | unseen paper | A | B | CPU s | status / coverage | commit |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def line(i, r, is_ref=False):
        g = lambda k: num(r, k)  # noqa: E731
        prov = "†" if (is_ref and r.get("provisional", "") not in ("", "valid") and not r.get("provisional", "").startswith("n/a")) else ""
        cov = r.get("coverage", "")
        st_ = r["status"] if r["status"] == "ok" else f"**{r['status']}**"
        return (f"| {i} | {r['variant']}{prov} | {r['kind'] if is_ref else r['direction']} | {f1(g('mean_seen_run25'))}{prov} | "
                f"{'' if is_ref else fd(g('mean_seen_run25') - ap25)} | {'' if is_ref else fd(g('mean_seen_run25') - st25)} | "
                f"{f1(g('mean_seen_run50'))}{prov} | {f1(g('mean_seen_paper'))}{prov} | {f1(g('mean_seen_dec10'))}{prov} ({f1(g('mean_seen_lost10'))}) | "
                f"{'' if is_ref else fd(g('mean_seen_dec10') - apdec)} | {f1(g('mean_seen_far_sd'))} / {f1(g('mean_seen_far_max'))} | "
                f"{f1(g('mean_unseen_run25'))} | {'' if is_ref else fd(g('mean_unseen_run25') - stu)} | {f1(g('mean_unseen_paper'))} | "
                f"{'' if is_ref else ('yes' + dag if r['_A'] else '–')} | {'' if is_ref else ('yes' + dag if r['_B'] else '–')} | "
                f"{f1(g('cpu_seconds'))} | {st_} / {cov} | {r['commit']} |")
    for i, r in enumerate(sorted(variants, key=key), 1):
        L.append(line(i, r))
    L += ["", "## Reference rows (same dev data)", "",
          "Saved-score references: seed mean of the per-seed panels of the three training seeds. Means over valid "
          "settings only:", ""]
    for r in sorted(refs, key=key):
        if r["kind"] == "saved_ref":
            L.append(f"- {r['variant']}: {r.get('provisional', '')}; valid seen cells {r.get('n_valid_seen_cells', '')}; "
                     f"seen mean over valid cells: RUN.25 {f1(num(r, 'mean_seen_validonly_run25')) or 'n/a'}, "
                     f"paper {f1(num(r, 'mean_seen_validonly_paper')) or 'n/a'}, dec10 {f1(num(r, 'mean_seen_validonly_dec10')) or 'n/a'}")
    L += ["", "| | variant | kind | seen RUN.25 | | | seen RUN.50 | seen paper | seen dec10 (lost) | | seen FA sd / worst | unseen RUN.25 | | unseen paper | | | CPU s | status / coverage | commit |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(refs, key=key):
        L.append(line("ref", r, is_ref=True))
    for grp, gtitle in [("seen", "Seen protocol"), ("unseen", "Unseen protocol (task-disjoint dev)")]:
        for m, mt in [("run25", "same-task RUN q.25"), ("run50", "same-task RUN q.50"), ("paper", "paper metric"),
                      ("dec10", "decision value at 10 % (failing time saved %)"), ("far_sd", "per-task false-alarm sd at alpha 0.15")]:
            L += ["", f"## {gtitle}: {mt} per setting (cell † = provisional reference)", "",
                  "| variant | " + " | ".join(D.SHORT[b] for b in D.SETTINGS) + " | mean (all) | mean (valid cells) |",
                  "|---|" + "---|" * (len(D.SETTINGS) + 2)]
            for r in sorted(refs, key=key) + sorted(variants, key=key):
                vals = [num(r, f"{D.SHORT[b]}_{grp}_{m}") for b in D.SETTINGS]
                if not any(math.isfinite(v) for v in vals):
                    continue
                flags = [r.get(f"{D.SHORT[b]}_{grp}_flag", "") for b in D.SETTINGS]
                cells = ["" if not math.isfinite(v) else f"{v:.1f}" + ("†" if fl == "PROVISIONAL" else "")
                         for v, fl in zip(vals, flags)]
                okv = [v for v, fl in zip(vals, flags) if fl == "valid" and math.isfinite(v)]
                anyp = any(fl == "PROVISIONAL" for fl in flags)
                mv = f1(num(r, f"mean_{grp}_{m}")) + ("†" if anyp else "")
                L.append(f"| {r['variant']}{' (ref)' if r['kind'] != 'variant' else ''} | " + " | ".join(cells)
                         + f" | {mv} | {f1(float(np.mean(okv))) if len(okv) else 'n/a'} |")
    (out_path or (OUT / "screen.md")).write_text("\n".join(L) + "\n")


# --------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant")
    ap.add_argument("--settings", nargs="+", default=D.SETTINGS)
    ap.add_argument("--protocols", nargs="+", default=D.PROTOCOLS)
    ap.add_argument("--procs", type=int, default=5)
    ap.add_argument("--budget-s", type=float, default=1200.0)
    ap.add_argument("--commit", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--no-record", action="store_true", help="debug: do not append to screen.tsv")
    ap.add_argument("--leaderboard-only", action="store_true")
    a = ap.parse_args()
    if a.leaderboard_only:
        leaderboard()
        return
    name = a.variant
    if name in SAVED:
        kind, direction, desc = "saved_ref", "ref", SAVED[name][2]
    elif name == "gate_timer":
        kind, direction, desc = "harness_ref", "ref", "gate + per-task timer, no detector (decision reference)"
    else:
        e = VR.R[name]
        kind = "harness_ref" if e["direction"] == "ref" else "variant"
        direction, desc = e["direction"], e["description"]
    if not a.no_record and not a.commit:
        sys.exit("--commit HASH required (run scripts/git_checkpoint.sh first)")
    cnt, stop = Value("d", 0.0), Value("i", 0)
    t0 = time.time()
    with Pool(min(a.procs, 6, len(a.settings)), initializer=init, initargs=(cnt, stop, a.budget_s)) as pool:
        res = pool.map(run_setting, [(name, b, a.protocols, a.budget_s) for b in a.settings])
    wall = time.time() - t0
    cpu = sum(r["cpu"] for r in res)
    status = "ok"
    if any(r["status"] == "error" for r in res):
        status = "error"
    elif any(r["status"] == "over_budget" for r in res) or cpu > a.budget_s:
        status = "over_budget"
    row = dict(variant=name, direction=direction, kind=kind, commit=a.commit,
               date=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), status=status, cpu_seconds=cpu, wall_seconds=wall,
               notes=a.notes, description=desc)
    provs = []
    if status == "ok":
        for grp, prots in [("seen", ["seen"]), ("unseen", ["unseen"]), ("all", ["seen", "unseen"])]:
            for m in METRICS:
                vals = [r["cells"][p].get(m) for r in res for p in prots if p in r["cells"]]
                vals = [v for v in vals if isinstance(v, (int, float)) and math.isfinite(v)]
                n_need = len(res) * len(prots)
                row[f"mean_{grp}_{m}"] = float(np.mean(vals)) if len(vals) == n_need else float("nan")
        valid_seen = {m: [] for m in METRICS}
        for r in res:
            for p, c in r["cells"].items():
                for m in METRICS:
                    row[f"{D.SHORT[r['setting']]}_{p}_{m}"] = c.get(m)
                if "provenance" in c:
                    provs.append(c["provenance"])
                    flag = "PROVISIONAL" if c["provenance"]["provisional"] else "valid"
                elif "missing" in c:
                    flag = "missing"
                else:
                    flag = "valid" if kind != "saved_ref" else "?"
                row[f"{D.SHORT[r['setting']]}_{p}_flag"] = flag
                if p == "seen" and flag == "valid":
                    for m in METRICS:
                        if isinstance(c.get(m), (int, float)):
                            valid_seen[m].append(c[m])
        n_valid = sum(1 for r in res if row.get(f"{D.SHORT[r['setting']]}_seen_flag") == "valid")
        row["n_valid_seen_cells"] = n_valid
        for m in METRICS:
            row[f"mean_seen_validonly_{m}"] = float(np.mean(valid_seen[m])) if valid_seen[m] else float("nan")
        if kind == "saved_ref":
            n_prov = sum(1 for p in provs if p["provisional"])
            row["provisional"] = (f"PROVISIONAL in {n_prov} of {len(provs)} seen cells" if n_prov else "valid")
        else:
            row["provisional"] = "n/a (computed on CPU from the released data)"
    row["coverage"] = f"{len(a.settings)}/5 settings; protocols {'+'.join(a.protocols)}"
    if len(a.settings) < len(D.SETTINGS) or a.protocols != D.PROTOCOLS:
        row["notes"] = (row["notes"] + f" [PARTIAL: settings={a.settings} protocols={a.protocols}]").strip()
    if status == "over_budget":
        row["notes"] = (row["notes"] + f" [OVER BUDGET: {cpu:.0f} CPU-s > {a.budget_s:.0f}; stopped, no panel]").strip()
    d = OUT / "screen" / name
    d.mkdir(parents=True, exist_ok=True)
    cfg = VR.describe(name) if name in VR.R else dict(name=name, kind=kind, description=desc,
                                                       saved=SAVED.get(name))
    (d / "config.json").write_text(json.dumps(cfg, indent=1, default=str) + "\n")
    (OUT / "configs").mkdir(exist_ok=True)
    (OUT / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1, default=str) + "\n")
    (d / "metrics.json").write_text(json.dumps(dict(row=row, settings=res, budget_s=a.budget_s), indent=1,
                                               default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)) + "\n")
    if not a.no_record:
        append_row(row)
        leaderboard()
    print(f"{name}: status={status} cpu={cpu:.0f}s wall={wall:.0f}s seen RUN25={row.get('mean_seen_run25', float('nan')):.2f} "
          f"unseen RUN25={row.get('mean_unseen_run25', float('nan')):.2f} seen dec10={row.get('mean_seen_dec10', float('nan')):.2f}"
          + "".join(f"\n  ERROR {r['setting']}: {r['error']}" for r in res if r["error"]), flush=True)


if __name__ == "__main__":
    main()
