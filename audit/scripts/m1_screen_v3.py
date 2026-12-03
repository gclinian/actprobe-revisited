"""[exp-M1] Screening runner for Q44 (levels_v2): a copy of scripts/m_screen_v3.py (development protocol v3, DR-M4) with
its own outputs (results/method/m1_screen_v3.tsv / .md, results/method/m1_screen_v3/<variant>/, scratch/m1/v3_scores)
and the m1 variants (src/method/variants/m1_levels.py) and the unlocked hidden-state cache (scratch/m1/hs_cache_v3)
loaded. Nothing else differs from m_screen_v3.py; the text below is that script's.

[m_screen_v3.py:] Screening runner, development protocol v3 (copy of m_screen_v2.py with the v3 data adapter) (DR-M4, predictions.tsv commit 351bbeb).

  python -B scripts/m_screen_v3.py --variant NAME --commit HASH [--store-scores]
  python -B scripts/m_screen_v3.py --variant tt:BASE --commit HASH      (time term on BASE's stored OOF scores)
  python -B scripts/m_screen_v3.py --leaderboard-only
  python -B scripts/m_screen_v3.py --guard-demo                         (shows the lock guard firing)

Every process enters screening mode (src/method/data_v3.enter_screening_mode): only the unlocked cache is loaded,
the full cache / saved-score readers of data.py raise, and a request for a locked episode raises
LockedEpisodeError. Development scores: inner 2-fold cross-fitting inside the unlocked training part of outer folds
0-2 (seen: stratified; unseen: task-disjoint); every development episode scored out of fold. Panel:
src/method/panel_v2.py. Budget: 60 CPU-minutes (fit + score, all settings, both protocols). Paired task-level
bootstrap (2,000 draws, common draws per setting) of the difference to STAC-Single (row `ref_stac`, which must be
screened first): seen mean, unseen mean and per setting, for RUN q .25 and decision value at 10 %.
Out: results/method/screen_v3.tsv (+ screen_v3.md), results/method/screen_v3/<variant>/{config,metrics,taskstats}.json
"""
import argparse
import csv
import datetime as dt
import fcntl
import json
import math
import os
import pickle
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

from method import data_v3 as DV  # noqa: E402

DV.enter_screening_mode()
from method import panel_v2 as P  # noqa: E402

P.D = DV          # the v2 panel code, fed with the v3 data adapter (outer folds 0-3, inner 2-fold, v3 lock)
from method import variants as VR  # noqa: E402
from method.variants import m1_levels as ML  # noqa: E402  [exp-M1]

ML.set_hs_source(RUN / "scratch/m1/hs_cache_v3")   # unlocked episodes only (scripts/m1_build_hs_cache.py)
from method.variants.base import Ctx  # noqa: E402

OUT = RUN / "results/method"
TSV = OUT / "m1_screen_v3.tsv"
DIR = OUT / "m1_screen_v3"
SCORES = RUN / "scratch/m1/v3_scores"
METRICS = ["run25", "run50", "paper", "dec10", "lost10", "dec5", "lost5", "far_sd", "far_max"]
CNT = STOP = None


class OverBudget(Exception):
    pass


def init(cnt, stop, budget):
    global CNT, STOP
    CNT, STOP = cnt, stop
    lim = int(budget) + 300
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


def run_setting(args):
    name, b, protocols, budget, store = args
    res = dict(setting=b, cells={}, cpu=0.0, wall=0.0, units={}, status="ok", error=None, info={})
    try:
        if name.startswith("tt:"):
            base = name[3:]
            with open(SCORES / base / f"{b}.pkl", "rb") as f:
                stored = pickle.load(f)
            for prot in protocols:
                per_outer = {k: {i: (np.asarray(s, float), np.asarray(e, float)) for i, (s, e) in d.items()}
                             for k, d in stored[prot].items()}
                c = P.panel(b, prot, per_outer, time_term=True)
                res["cells"][prot] = c
            return res
        allsc = {}
        for prot in protocols:
            per_outer = {k: {} for k in DV.OUTER}
            for u in DV.folds(b, prot):
                if STOP.value:
                    raise OverBudget()
                sp = DV.screening_split(b, u)
                ctx = Ctx(b, u, sp, DV)
                fit_eps = DV.episodes(b, sp["fit"])
                dev_eps = [strip(e) for e in DV.episodes(b, sp["dev"])]
                t0, w0 = time.process_time(), time.time()
                if name == "gate_timer":
                    out = [(np.zeros(e["length"]), np.zeros(e["length"])) for e in dev_eps]
                else:
                    v = VR.make(name)
                    v.fit(ctx, fit_eps)
                    out = v.score(ctx, dev_eps)
                    info = {}
                    for attr in ("chosen", "n_trees", "lam", "best_epoch", "a", "g", "c0", "member_names"):
                        if hasattr(v, attr):
                            info[attr] = getattr(v, attr)
                    if hasattr(v, "w") and isinstance(getattr(v, "w"), np.ndarray):
                        info["weights"] = [float(x) for x in v.w]
                    if hasattr(v, "shrink"):
                        info["shrink"] = [round(x, 3) for x in v.shrink]
                    if info:
                        res["info"][u] = info
                dcpu, dwall = time.process_time() - t0, time.time() - w0
                for e, (s, ev) in zip(dev_eps, out):
                    assert len(s) == e["length"] and len(ev) == e["length"], (name, u)
                    assert np.isfinite(s).all() and np.isfinite(ev).all(), (name, u, e["audit_id"])
                k = sp["outer"]
                for e, (s, ev) in zip(dev_eps, out):
                    assert e["audit_id"] not in per_outer[k]
                    per_outer[k][e["audit_id"]] = (np.asarray(s, float), np.asarray(ev, float))
                res["cpu"] += dcpu
                res["wall"] += dwall
                res["units"][u] = dcpu
                with CNT.get_lock():
                    CNT.value += dcpu
                    if CNT.value > budget:
                        STOP.value = 1
                if STOP.value:
                    raise OverBudget()
            for k in DV.OUTER:
                assert sorted(per_outer[k]) == DV.outer_dev(b, prot, k), (name, b, prot, k, "not every episode scored once")
            if name == "gate_timer":
                c = P.decision(b, prot, per_outer, with_det=False)
                res["cells"][prot] = {kk: v for kk, v in c.items()}
            else:
                res["cells"][prot] = P.panel(b, prot, per_outer)
            if store:
                allsc[prot] = {k: {i: (s.astype(np.float32), e.astype(np.float32)) for i, (s, e) in d.items()}
                               for k, d in per_outer.items()}
        if store:
            (SCORES / name).mkdir(parents=True, exist_ok=True)
            with open(SCORES / name / f"{b}.pkl", "wb") as f:
                pickle.dump(allsc, f, protocol=4)
    except OverBudget:
        res["status"] = "over_budget"
    except Exception as ex:  # noqa: BLE001
        res["status"] = "error"
        res["error"] = "".join(traceback.format_exception(type(ex), ex, ex.__traceback__))[-3000:]
    return res


# ------------------------------------------------------------------------------------------- bootstrap
def bootstrap_vs_stac(taskstats, prefix=""):
    """Differences to ref_stac: per setting and the seen / unseen means, RUN q .25 and dec10; prefix 'tt_' compares
    the time-term decision value with STAC's decision value."""
    p = DIR / "ref_stac" / "taskstats.json"
    if not p.exists():
        return {}
    ref = json.loads(p.read_text())
    out = {}
    for metric, key in [("run25", "task_run25"), ("dec10", f"{prefix}task_dec10")]:
        for prot in DV.PROTOCOLS:
            diffs = []
            for b in DV.SETTINGS:
                tv = taskstats.get(b, {}).get(prot, {}).get(key)
                tr = ref.get(b, {}).get(prot, {}).get("task_run25" if metric == "run25" else "task_dec10")
                if tv is None or tr is None:
                    diffs = None
                    break
                v, r = P.boot_setting(b, tv, tr, metric)
                d = v - r
                lo, hi = P.interval(d)
                out[f"{prefix}dstac_{DV.SHORT[b]}_{prot}_{metric}_lo"] = lo
                out[f"{prefix}dstac_{DV.SHORT[b]}_{prot}_{metric}_hi"] = hi
                diffs.append(d)
            if diffs:
                m = np.mean(np.stack(diffs), 0)
                lo, hi = P.interval(m)
                out[f"{prefix}dstac_{prot}_{metric}_lo"] = lo
                out[f"{prefix}dstac_{prot}_{metric}_hi"] = hi
    return out


# --------------------------------------------------------------------------------------------- tsv / md
def columns():
    cols = ["variant", "direction", "kind", "commit", "date", "status", "coverage", "cpu_seconds", "wall_seconds"]
    for grp in ["seen", "unseen"]:
        cols += [f"mean_{grp}_{m}" for m in METRICS] + [f"mean_{grp}_tt_dec10", f"mean_{grp}_tt_lost10"]
        cols += [f"dstac_{grp}_run25", f"dstac_{grp}_run25_lo", f"dstac_{grp}_run25_hi",
                 f"dstac_{grp}_dec10", f"dstac_{grp}_dec10_lo", f"dstac_{grp}_dec10_hi",
                 f"tt_dstac_{grp}_dec10_lo", f"tt_dstac_{grp}_dec10_hi"]
    for b in DV.SETTINGS:
        for prot in DV.PROTOCOLS:
            s = f"{DV.SHORT[b]}_{prot}"
            cols += [f"{s}_{m}" for m in METRICS] + [f"{s}_tt_dec10", f"{s}_tt_lost10", f"{s}_n_pairs_run25"]
            cols += [f"dstac_{s}_run25_lo", f"dstac_{s}_run25_hi", f"dstac_{s}_dec10_lo", f"dstac_{s}_dec10_hi"]
    return cols + ["notes", "description"]


def fmt(v):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return ""
    return f"{v:.3f}" if isinstance(v, float) else str(v)


def append_row(row):
    cols = columns()
    with open(OUT / ".m1_screen_v3.lock", "w") as lk:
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
    except (ValueError, AttributeError):
        return float("nan")


def dr_m3(rows):
    """DR-M4 (4): lower bound of the task-level interval of the difference to STAC-Single > 0 on the seen (or
    unseen) mean of RUN q .25 AND within 0.5 of the best variant so far on that mean; at most one promotion per
    mean (the best qualifying)."""
    vs = [r for r in rows if r["kind"] == "variant" and r["status"] == "ok"]
    res = {r["variant"]: dict(seen=False, unseen=False, promoted=None) for r in vs}
    for grp in ["seen", "unseen"]:
        best = max([num(r, f"mean_{grp}_run25") for r in vs if math.isfinite(num(r, f"mean_{grp}_run25"))] or [float("nan")])
        q = [r for r in vs if num(r, f"dstac_{grp}_run25_lo") > 0 and num(r, f"mean_{grp}_run25") >= best - 0.5]
        for r in q:
            res[r["variant"]][grp] = True
        if q:
            top = max(q, key=lambda r: num(r, f"mean_{grp}_run25"))
            res[top["variant"]]["promoted"] = (res[top["variant"]]["promoted"] or "") + f"{grp} "
    return res


def leaderboard():
    rows, n_all = read_rows()
    if not rows:
        return
    ref = {r["variant"]: r for r in rows}
    st = ref.get("ref_stac", {})
    f1 = lambda x: "" if not math.isfinite(x) else f"{x:.1f}"  # noqa: E731
    fd = lambda x: "" if not math.isfinite(x) else f"{x:+.1f}"  # noqa: E731
    iv = lambda r, k: "" if not math.isfinite(num(r, k + "_lo")) else f"[{num(r, k + '_lo'):+.1f}, {num(r, k + '_hi'):+.1f}]"  # noqa: E731
    dm = dr_m3(rows)
    variants = [r for r in rows if r["kind"] == "variant"]
    refs = [r for r in rows if r["kind"] != "variant"]
    key = lambda r: -num(r, "mean_seen_run25") if math.isfinite(num(r, "mean_seen_run25")) else 1e9  # noqa: E731
    L = ["# DEVELOPMENT DATA (protocol v3) — screening leaderboard of exp-M1 / Q44 (generated by scripts/m1_screen_v3.py)", "",
         f"{len(variants)} variants ({n_all} rows in m1_screen_v3.tsv, latest per name). Development data: out-of-fold "
         "scores of inner 2-fold cross-fitting over the UNLOCKED training episodes of outer folds 0-3 (test episodes of "
         "seen / unseen fold 4 locked). Values x100 / %. Δ STAC = variant − STAC-Single with the paired "
         "task-level bootstrap interval (2,000 draws, tasks resampled within setting, same draws for all variants). "
         "No ActProbe row on development data (DR-M4 (5)).", "",
         f"STAC-Single: seen mean RUN.25 {f1(num(st, 'mean_seen_run25'))}, unseen {f1(num(st, 'mean_unseen_run25'))}; "
         f"decision value (gate + timer + STAC alarm) seen {f1(num(st, 'mean_seen_dec10'))}, unseen {f1(num(st, 'mean_unseen_dec10'))}; "
         f"gate + timer seen {f1(num(ref.get('gate_timer', {}), 'mean_seen_dec10'))}, unseen {f1(num(ref.get('gate_timer', {}), 'mean_unseen_dec10'))}.", "",
         "**DR-M4 promotion**: lower bound of the interval of Δ STAC on the seen (or unseen) mean RUN.25 above 0 AND within "
         "0.5 of the best variant on that mean; at most one per mean.", "",
         "| # | variant | D | seen RUN.25 | Δ STAC [task 95 %] | unseen RUN.25 | Δ STAC [task 95 %] | seen dec10 (lost) | Δ STAC dec10 | unseen dec10 (lost) | Δ STAC dec10 | seen RUN.50 | seen paper | seen FA sd | DR-M4 seen / unseen | promoted | CPU s | status |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(sorted(variants, key=key), 1):
        d = dm.get(r["variant"], {})
        L.append(f"| {i} | {r['variant']} | {r['direction']} | {f1(num(r, 'mean_seen_run25'))} | "
                 f"{fd(num(r, 'dstac_seen_run25'))} {iv(r, 'dstac_seen_run25')} | {f1(num(r, 'mean_unseen_run25'))} | "
                 f"{fd(num(r, 'dstac_unseen_run25'))} {iv(r, 'dstac_unseen_run25')} | {f1(num(r, 'mean_seen_dec10'))} ({f1(num(r, 'mean_seen_lost10'))}) | "
                 f"{fd(num(r, 'dstac_seen_dec10'))} {iv(r, 'dstac_seen_dec10')} | {f1(num(r, 'mean_unseen_dec10'))} ({f1(num(r, 'mean_unseen_lost10'))}) | "
                 f"{fd(num(r, 'dstac_unseen_dec10'))} {iv(r, 'dstac_unseen_dec10')} | {f1(num(r, 'mean_seen_run50'))} | "
                 f"{f1(num(r, 'mean_seen_paper'))} | {f1(num(r, 'mean_seen_far_sd'))} | "
                 f"{'yes' if d.get('seen') else '–'} / {'yes' if d.get('unseen') else '–'} | {(d.get('promoted') or '').strip() or '–'} | "
                 f"{f1(num(r, 'cpu_seconds'))} | {r['status']} |")
    L += ["", "## Reference rows (select nothing)", "",
          "| variant | seen RUN.25 | unseen RUN.25 | seen dec10 (lost) | unseen dec10 (lost) | seen dec5 (lost) | seen paper | seen FA sd |",
          "|---|---|---|---|---|---|---|---|"]
    for r in refs:
        L.append(f"| {r['variant']} | {f1(num(r, 'mean_seen_run25'))} | {f1(num(r, 'mean_unseen_run25'))} | "
                 f"{f1(num(r, 'mean_seen_dec10'))} ({f1(num(r, 'mean_seen_lost10'))}) | {f1(num(r, 'mean_unseen_dec10'))} ({f1(num(r, 'mean_unseen_lost10'))}) | "
                 f"{f1(num(r, 'mean_seen_dec5'))} ({f1(num(r, 'mean_seen_lost5'))}) | {f1(num(r, 'mean_seen_paper'))} | {f1(num(r, 'mean_seen_far_sd'))} |")
    tts = [r for r in rows if r["variant"].startswith("tt:")]
    if tts:
        L += ["", "## Time term in the score (D4-lite): decision value at 10 % with vs without the term (same OOF scores)", "",
              "| row | seen without | seen with (lost) | Δ seen | unseen without | unseen with (lost) | Δ unseen | Δ STAC (with term) seen [task 95 %] |",
              "|---|---|---|---|---|---|---|---|"]
        for r in tts:
            L.append(f"| {r['variant']} | {f1(num(r, 'mean_seen_dec10'))} | {f1(num(r, 'mean_seen_tt_dec10'))} ({f1(num(r, 'mean_seen_tt_lost10'))}) | "
                     f"{fd(num(r, 'mean_seen_tt_dec10') - num(r, 'mean_seen_dec10'))} | {f1(num(r, 'mean_unseen_dec10'))} | "
                     f"{f1(num(r, 'mean_unseen_tt_dec10'))} ({f1(num(r, 'mean_unseen_tt_lost10'))}) | "
                     f"{fd(num(r, 'mean_unseen_tt_dec10') - num(r, 'mean_unseen_dec10'))} | {iv(r, 'tt_dstac_seen_dec10')} |")
    for grp in ["seen", "unseen"]:
        for m, mt in [("run25", "same-task RUN q .25"), ("dec10", "decision value at 10 %"), ("paper", "paper metric")]:
            L += ["", f"## {grp}: {mt} per setting (Δ STAC interval in brackets for RUN.25 / dec10)", "",
                  "| variant | " + " | ".join(DV.SHORT[b] for b in DV.SETTINGS) + " | mean |", "|---|" + "---|" * (len(DV.SETTINGS) + 1)]
            for r in refs + sorted(variants, key=key):
                cells = []
                for b in DV.SETTINGS:
                    s = f"{DV.SHORT[b]}_{grp}"
                    v = num(r, f"{s}_{m}")
                    c = f1(v)
                    if m in ("run25", "dec10") and r["variant"] != "ref_stac" and math.isfinite(num(r, f"dstac_{s}_{m}_lo")):
                        c += f" [{num(r, f'dstac_{s}_{m}_lo'):+.1f}, {num(r, f'dstac_{s}_{m}_hi'):+.1f}]"
                    cells.append(c)
                if not any(cells):
                    continue
                L.append(f"| {r['variant']} | " + " | ".join(cells) + f" | {f1(num(r, f'mean_{grp}_{m}'))} |")
    L += ["", "Pairs per setting (RUN.25, development): see the `<setting>_<protocol>_n_pairs_run25` columns and "
          "results/method/m_batch2.md."]
    (OUT / "m1_screen_v3.md").write_text("\n".join(L) + "\n")


def guard_demo():
    b = "pi0_libero"
    lk = sorted(DV.locked(b))[:2]
    lines = [f"guard demo ({dt.datetime.now():%F %T}): requesting locked ids {lk} of {b}"]
    try:
        DV.episodes(b, lk)
        lines.append("NOT RAISED (bug)")
    except DV.LockedEpisodeError as ex:
        lines.append(f"raised LockedEpisodeError: {ex}")
    try:
        from method import data as D1
        D1.cache(b)
        lines.append("full cache readable (bug)")
    except RuntimeError as ex:
        lines.append(f"full-cache access raised RuntimeError: {ex}")
    lines.append(f"locked ids in the loaded v3 cache: {sum(1 for i in DV.cache(b)['episodes'] if i in DV.locked(b))}")
    print("\n".join(lines))
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant")
    ap.add_argument("--settings", nargs="+", default=DV.SETTINGS)
    ap.add_argument("--protocols", nargs="+", default=DV.PROTOCOLS)
    ap.add_argument("--procs", type=int, default=5)
    ap.add_argument("--budget-s", type=float, default=3600.0)
    ap.add_argument("--commit", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--store-scores", action="store_true")
    ap.add_argument("--no-record", action="store_true")
    ap.add_argument("--leaderboard-only", action="store_true")
    ap.add_argument("--guard-demo", action="store_true")
    a = ap.parse_args()
    if a.guard_demo:
        guard_demo()
        return
    if a.leaderboard_only:
        leaderboard()
        return
    name = a.variant
    if name.startswith("tt:"):
        kind, direction, desc = "time_term", "D4", f"time term beta * t / median task success length added to {name[3:]}'s evidence (beta with the rule parameters on one half)"
    elif name == "gate_timer":
        kind, direction, desc = "harness_ref", "ref", "gate + per-task timer, no detector"
    else:
        e = VR.R[name]
        kind = "harness_ref" if e["direction"] == "ref" else "variant"
        direction, desc = e["direction"], e["description"]
    if not a.no_record and not a.commit:
        sys.exit("--commit HASH required")
    cnt, stop = Value("d", 0.0), Value("i", 0)
    t0 = time.time()
    with Pool(min(a.procs, 6, len(a.settings)), initializer=init, initargs=(cnt, stop, a.budget_s)) as pool:
        res = pool.map(run_setting, [(name, b, a.protocols, a.budget_s, a.store_scores) for b in a.settings])
    wall = time.time() - t0
    cpu = sum(r["cpu"] for r in res)
    status = "error" if any(r["status"] == "error" for r in res) else (
        "over_budget" if any(r["status"] == "over_budget" for r in res) or cpu > a.budget_s else "ok")
    row = dict(variant=name, direction=direction, kind=kind, commit=a.commit, date=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
               status=status, cpu_seconds=cpu, wall_seconds=wall, notes=a.notes, description=desc,
               coverage=f"{len(a.settings)}/5 settings; protocols {'+'.join(a.protocols)}")
    taskstats = {}
    if status == "ok":
        for r in res:
            taskstats[r["setting"]] = {}
            for p, c in r["cells"].items():
                s = f"{DV.SHORT[r['setting']]}_{p}"
                for m in METRICS + ["n_pairs_run25"]:
                    row[f"{s}_{m}"] = c.get(m)
                row[f"{s}_tt_dec10"], row[f"{s}_tt_lost10"] = c.get("tt_dec10"), c.get("tt_lost10")
                taskstats[r["setting"]][p] = {k: c[k] for k in ("task_run25", "task_dec10", "task_dec5", "tt_task_dec10")
                                              if k in c}
        for grp in DV.PROTOCOLS:
            for m in METRICS + ["tt_dec10", "tt_lost10"]:
                vals = [row.get(f"{DV.SHORT[b]}_{grp}_{m}") for b in DV.SETTINGS]
                vals = [v for v in vals if isinstance(v, (int, float)) and math.isfinite(v)]
                row[f"mean_{grp}_{m}"] = float(np.mean(vals)) if len(vals) == len(DV.SETTINGS) else float("nan")
        if name != "ref_stac":
            row.update(bootstrap_vs_stac(taskstats))
            if name.startswith("tt:"):
                row.update(bootstrap_vs_stac(taskstats, prefix="tt_"))
            stp = DIR / "ref_stac" / "metrics.json"
            if stp.exists():
                srow = json.loads(stp.read_text())["row"]
                for grp in DV.PROTOCOLS:
                    for m in ("run25", "dec10"):
                        row[f"dstac_{grp}_{m}"] = num(row, f"mean_{grp}_{m}") - num(srow, f"mean_{grp}_{m}")
    if len(a.settings) < 5 or a.protocols != DV.PROTOCOLS:
        row["notes"] = (row["notes"] + f" [PARTIAL: {a.settings} {a.protocols}]").strip()
    if status == "over_budget":
        row["notes"] = (row["notes"] + f" [OVER BUDGET: {cpu:.0f} CPU-s > {a.budget_s:.0f}; stopped, no panel]").strip()
    d = DIR / name.replace(":", "_")
    d.mkdir(parents=True, exist_ok=True)
    if name in VR.R:
        cfg = VR.describe(name)
        (OUT / "configs").mkdir(exist_ok=True)
        (OUT / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1, default=str) + "\n")
    else:
        cfg = dict(name=name, kind=kind, description=desc)
    (d / "config.json").write_text(json.dumps(cfg, indent=1, default=str) + "\n")
    slim = [{k: v for k, v in r.items() if k != "cells"} | {"cells": {p: {kk: vv for kk, vv in c.items() if not kk.startswith(("task_", "tt_task_"))}
                                                                      for p, c in r["cells"].items()}} for r in res]
    (d / "metrics.json").write_text(json.dumps(dict(row=row, settings=slim, budget_s=a.budget_s), indent=1,
                                               default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)) + "\n")
    (d / "taskstats.json").write_text(json.dumps(taskstats, default=float) + "\n")
    if not a.no_record:
        append_row(row)
        leaderboard()
    print(f"{name}: status={status} cpu={cpu:.0f}s wall={wall:.0f}s seen RUN25={row.get('mean_seen_run25', float('nan')):.2f} "
          f"unseen RUN25={row.get('mean_unseen_run25', float('nan')):.2f} seen dec10={row.get('mean_seen_dec10', float('nan')):.2f}"
          + "".join(f"\n  ERROR {r['setting']}: {r['error']}" for r in res if r["error"]), flush=True)


if __name__ == "__main__":
    main()
