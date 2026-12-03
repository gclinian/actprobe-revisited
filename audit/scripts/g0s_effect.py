"""[exp-G0S] Effect of re-running the GPU-0 SmolVLA episodes on GPU 1 (re-runnable on partial data; CPU only).

Usage: python scripts/g0s_effect.py <campaign>      (campaign1 | campaign2 | campaign4)
Reads results/gpu0_rerun/smolvla_<campaign>/compare.csv (refreshed first by scripts/g0s_scene_check.py) and writes
  results/gpu0_rerun/smolvla_<campaign>_effect.md   and   smolvla_<campaign>_effect.csv (one row per statistic)
For the GPU-0 keys re-run so far (original on GPU 0 vs re-run on GPU 1):
  2x2 outcome table; share of differing outcomes (Wilson 95 % interval); failure rate before / after per task and
  overall with the paired difference (after - before) and a bootstrap interval over scenes within task (cluster =
  (task, init): replicate seeds / displacement levels of one initial state are resampled together; 2000 draws, seed 0);
  episode-length differences; first-chunk difference distribution; first differing call; scenes not identical.
Yardstick (GPU 1 -> GPU 1 plain re-runs, same statistics):
  (a) campaign 4 delta-0 level vs campaign 1 seed 0, keys where BOTH ran on GPU 1 (counted; may be 0);
  (b) this agent's repeat test: data/smolvla_nominal/_rr_validate/{c1_rep,c2_rep} vs {c1,c2};
  (c) earlier GPU-1 validation re-runs of GPU-1 campaign keys through the unchanged / bit-neutral paths:
      _validate_perturb_rep/reg0 (campaign 4, 3 mm), _validate_sensor/{a_sd0,c_sd0} (noise sd 0),
      _validate_replan_r10 (re-planning 10 = campaign setting) -- only pairs with both records on GPU 1.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import math
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

RUN = Path(_AUDIT_ROOT)
N = RUN / "data/smolvla_nominal"
sys.path.insert(0, str(RUN / "scripts"))
import g0s_scene_check as SC  # noqa: E402


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def tobool(x):
    return {"True": True, "False": False, True: True, False: False}.get(x, None)


def last_records(d):
    out = {}
    for r in SC.read_jsonl(Path(d) / "episodes.jsonl"):
        out[r["key"]] = r
    return out


def scene_of(key):
    parts = key.split("|")
    task = parts[0]
    init = int([p for p in parts if p.startswith("init")][0][4:])
    return task, init


def paired_stats(rows, nboot=2000, seed=0):
    """rows: dicts with task, scene, fo (orig failure 0/1), fr (rerun failure 0/1). Returns per-task and overall."""
    by_task = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_task[r["task"]][r["scene"]].append((r["fo"], r["fr"]))
    rng = np.random.default_rng(seed)
    res = {}
    tasks = sorted(by_task)
    for t in tasks:
        sc = list(by_task[t].values())
        arr = [np.array(v, float) for v in sc]
        allv = np.concatenate(arr)
        fo, fr = allv[:, 0].mean(), allv[:, 1].mean()
        bs = np.zeros(nboot)
        for b in range(nboot):
            idx = rng.integers(0, len(arr), len(arr))
            s = np.concatenate([arr[i] for i in idx])
            bs[b] = s[:, 1].mean() - s[:, 0].mean()
        res[t] = dict(n=len(allv), n_scenes=len(arr), fail_before=fo, fail_after=fr, diff=fr - fo,
                      lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))
    allv = np.array([(r["fo"], r["fr"]) for r in rows], float)
    if len(allv):
        # overall: stratified bootstrap (scenes resampled within task, task sizes fixed by scenes drawn)
        rng = np.random.default_rng(seed + 1)
        draws = np.zeros(nboot)
        task_arrs = [[np.array(v, float) for v in by_task[t].values()] for t in tasks]
        for b in range(nboot):
            s = np.concatenate([np.concatenate([a[i] for i in rng.integers(0, len(a), len(a))]) for a in task_arrs])
            draws[b] = s[:, 1].mean() - s[:, 0].mean()
        res["ALL"] = dict(n=len(allv), n_scenes=sum(len(a) for a in task_arrs), fail_before=allv[:, 0].mean(),
                          fail_after=allv[:, 1].mean(), diff=allv[:, 1].mean() - allv[:, 0].mean(),
                          lo=float(np.percentile(draws, 2.5)), hi=float(np.percentile(draws, 97.5)))
    return res


def describe(rows, label):
    """rows: dicts with success_orig, success_rerun, T_orig, T_rerun, first_chunk_exec_maxdiff, first_diff_call,
    all_chunks_identical, identical."""
    out = dict(label=label, n=len(rows))
    if not rows:
        return out
    so = [tobool(r["success_orig"]) for r in rows]; sr = [tobool(r["success_rerun"]) for r in rows]
    out["ss"] = sum(1 for a, b in zip(so, sr) if a and b)
    out["sf"] = sum(1 for a, b in zip(so, sr) if a and not b)
    out["fs"] = sum(1 for a, b in zip(so, sr) if not a and b)
    out["ff"] = sum(1 for a, b in zip(so, sr) if not a and not b)
    k = out["sf"] + out["fs"]
    out["differ"], out["differ_lo"], out["differ_hi"] = wilson(k, len(rows))
    out["k_differ"] = k
    dT = np.array([int(r["T_rerun"]) - int(r["T_orig"]) for r in rows])
    out["T_identical"] = int((dT == 0).sum())
    out["dT_mean"] = float(dT.mean()); out["dT_median"] = float(np.median(dT))
    out["absdT_mean"] = float(np.abs(dT).mean())
    out["absdT_q"] = [float(np.percentile(np.abs(dT), q)) for q in (50, 75, 90, 100)]
    both_s = [abs(int(r["T_rerun"]) - int(r["T_orig"])) for r, a, b in zip(rows, so, sr) if a and b]
    out["absdT_both_success_mean"] = float(np.mean(both_s)) if both_s else float("nan")
    fc = np.array([float(r["first_chunk_exec_maxdiff"]) for r in rows])
    out["fc_zero"] = int((fc == 0).sum())
    out["fc_q"] = [float(np.percentile(fc, q)) for q in (50, 75, 90, 99, 100)]
    fca = np.array([float(r.get("first_chunk_allrows_maxdiff", "nan")) for r in rows])
    out["fc_allrows_zero"] = int((fca == 0).sum())
    fd = np.array([int(r["first_diff_call"]) for r in rows])
    out["all_chunks_identical"] = int(sum(1 for r in rows if tobool(r["all_chunks_identical"])))
    div = fd[fd >= 0]
    out["first_diff_call_q"] = [float(np.percentile(div, q)) for q in (0, 25, 50, 75, 100)] if len(div) else []
    out["scene_not_identical"] = int(sum(1 for r in rows if r.get("identical") not in ("yes", None)))
    return out


def fmt_desc(d):
    if d["n"] == 0:
        return [f"- {d['label']}: no pairs."]
    L = [f"- **{d['label']}** (n = {d['n']}): outcome orig S/re-run S {d['ss']}, S/F {d['sf']}, F/S {d['fs']}, "
         f"F/F {d['ff']}; differing outcomes {d['k_differ']} = {100*d['differ']:.1f} % "
         f"[{100*d['differ_lo']:.1f}, {100*d['differ_hi']:.1f}] (Wilson 95 %)",
         f"  - length: identical {d['T_identical']} of {d['n']}; mean (re-run - orig) {d['dT_mean']:+.1f}, median "
         f"{d['dT_median']:+.0f}; |diff| median / 75 % / 90 % / max {d['absdT_q'][0]:.0f} / {d['absdT_q'][1]:.0f} / "
         f"{d['absdT_q'][2]:.0f} / {d['absdT_q'][3]:.0f}; mean |diff| when both succeed "
         f"{d['absdT_both_success_mean']:.1f}",
         f"  - first chunk (executed row, env space, fp16): zero in {d['fc_zero']} of {d['n']} (all six rows zero in "
         f"{d['fc_allrows_zero']}); max-abs-diff quantiles 50/75/90/99/100 %: "
         + " / ".join(f"{x:.3g}" for x in d["fc_q"]),
         f"  - all chunks of the episode identical: {d['all_chunks_identical']} of {d['n']}; first differing call "
         f"(where they differ) min/25/50/75/max: " + (" / ".join(f"{x:.0f}" for x in d["first_diff_call_q"]) or "-"),
         f"  - scenes not identical: {d['scene_not_identical']}"]
    return L


def yardstick_pairs():
    """GPU1 -> GPU1 pairs: list of (label, orig_dir, orig_rec, rerun_dir, rerun_rec)."""
    out = defaultdict(list)
    c1, c4 = last_records(N / "campaign1"), last_records(N / "campaign4")
    # (a) campaign 4 delta 0 vs campaign 1 seed 0, both GPU 1
    for k, r in c4.items():
        if r.get("perturb_um") == 0 and not r.get("error"):
            k1 = k.rsplit("|pert", 1)[0]
            r1 = c1.get(k1)
            if r1 and str(r1.get("gpu")) == "1" and str(r.get("gpu")) == "1":
                out["(a) campaign 4 delta 0 vs campaign 1 seed 0, both GPU 1"].append((N / "campaign1", r1, N / "campaign4", r))
    # (b) own repeat test
    for a, b in [("c1", "c1_rep"), ("c2", "c2_rep")]:
        da, db = N / "_rr_validate" / a, N / "_rr_validate" / b
        ra, rb = last_records(da), last_records(db)
        for k, r in rb.items():
            if k in ra and str(ra[k].get("gpu")) == "1" and str(r.get("gpu")) == "1" and not r.get("error") \
                    and not ra[k].get("error"):
                out["(b) this agent's repeat test (_rr_validate, GPU 1 re-run vs GPU 1 re-run)"].append((da, ra[k], db, r))
    # (c) earlier validation re-runs of GPU-1 campaign keys
    srcs = {"campaign1": c1, "campaign2": last_records(N / "campaign2"), "campaign4": c4}
    for vd in ["_validate_perturb_rep/reg0", "_validate_sensor/a_sd0", "_validate_sensor/c_sd0", "_validate_replan_r10"]:
        for k, r in last_records(N / vd).items():
            if r.get("error") or str(r.get("gpu")) != "1":
                continue
            for sn, sd in srcs.items():
                if k in sd and str(sd[k].get("gpu")) == "1" and not sd[k].get("error"):
                    out["(c) earlier GPU-1 validation re-runs of GPU-1 campaign keys"].append((N / sn, sd[k], N / vd, r))
    return out


def pair_row(od, orr, rd, rr):
    row = SC.compare(od / orr["file"], rd / rr["file"])
    row.update(key=rr["key"], success_orig=orr.get("success"), success_rerun=rr.get("success"), T_orig=orr.get("T"),
               T_rerun=rr.get("T"))
    return row


def main():
    camp = sys.argv[1]
    assert camp in ("campaign1", "campaign2", "campaign4"), camp
    rr_dir = N / f"{camp}_gpu1"
    subprocess.run([sys.executable, str(RUN / "scripts/g0s_scene_check.py"), str(rr_dir), "--quiet"], check=False)
    cdir = RUN / "results/gpu0_rerun" / f"smolvla_{camp}"
    rows = list(csv.DictReader(open(cdir / "compare.csv")))
    planned = sum(1 for _ in open(rr_dir / "plan.jsonl"))
    rows_ok = [r for r in rows if r["identical"] == "yes"]
    main_d = describe(rows, f"{camp}: GPU-0 original vs GPU-1 re-run (all checked pairs)")
    pr = []
    for r in rows_ok:
        task, init = scene_of(r["key"])
        pr.append(dict(task=task, scene=(task, init), fo=0 if tobool(r["success_orig"]) else 1,
                       fr=0 if tobool(r["success_rerun"]) else 1))
    ps = paired_stats(pr) if pr else {}
    # yardstick
    yd = []
    ycount = {}
    for lab, pairs in yardstick_pairs().items():
        yrows = [pair_row(*p) for p in pairs]
        ycount[lab] = len(yrows)
        yd.append(describe(yrows, lab))
    if not any(l.startswith("(a)") for l in ycount):
        ycount["(a) campaign 4 delta 0 vs campaign 1 seed 0, both GPU 1"] = 0
    # ---- write md
    L = [f"# Effect of the GPU-1 re-run: SmolVLA {camp}", "",
         f"Written by scripts/g0s_effect.py ([exp-G0S]) at {__import__('time').strftime('%Y-%m-%d %H:%M')}. "
         f"**Partial data**: {len(rows)} of {planned} GPU-0 keys re-run and checked so far." if len(rows) < planned else
         f"Written by scripts/g0s_effect.py ([exp-G0S]) at {__import__('time').strftime('%Y-%m-%d %H:%M')}. "
         f"All {planned} GPU-0 keys re-run and checked.", "",
         f"Scenes not identical (initial simulator state / fixture / body poses differ from the original): "
         f"**{main_d.get('scene_not_identical', 0)}** of {len(rows)}; they are excluded from the per-task table below.",
         "", "## Original (GPU 0) against re-run (GPU 1)", ""] + fmt_desc(main_d) + [""]
    if ps:
        L += ["## Failure rate before / after, per task (scene-identical pairs; paired difference after - before, "
              "bootstrap 95 % over scenes = (task, init) within task)", "",
              "| task | n | scenes | failure before | failure after | difference | 95 % interval |", "|---|---|---|---|---|---|---|"]
        for t, v in ps.items():
            if t == "ALL":
                continue
            L.append(f"| {t.split('/')[-1][:70]} | {v['n']} | {v['n_scenes']} | {100*v['fail_before']:.1f} % | "
                     f"{100*v['fail_after']:.1f} % | {100*v['diff']:+.1f} | [{100*v['lo']:+.1f}, {100*v['hi']:+.1f}] |")
        v = ps["ALL"]
        L.append(f"| **all** | {v['n']} | {v['n_scenes']} | {100*v['fail_before']:.1f} % | {100*v['fail_after']:.1f} % | "
                 f"{100*v['diff']:+.1f} | [{100*v['lo']:+.1f}, {100*v['hi']:+.1f}] (stratified by task) |")
        L.append("")
    L += ["## Yardstick: GPU 1 -> GPU 1 plain re-runs (same statistics)", ""]
    for lab, n in ycount.items():
        L.append(f"- {lab}: {n} pairs")
    L.append("")
    for d in yd:
        L += fmt_desc(d)
    L += ["", "Notes: chunks are stored as float16, so first-chunk differences below float16 resolution are invisible. "
          "'Differing outcome' compares the success flag (requested goal reached). The Wilson interval treats episodes "
          "as independent; outcomes from one scene are correlated, so it is somewhat too narrow."]
    (RUN / "results/gpu0_rerun" / f"smolvla_{camp}_effect.md").write_text("\n".join(L) + "\n")
    # ---- csv
    with open(RUN / "results/gpu0_rerun" / f"smolvla_{camp}_effect.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "label", "statistic", "value", "lo", "hi", "n"])
        for d in [main_d] + yd:
            sec = "main" if d is main_d else "yardstick"
            if d["n"] == 0:
                w.writerow([sec, d["label"], "n", 0, "", "", 0]); continue
            for s in ["ss", "sf", "fs", "ff", "k_differ", "T_identical", "dT_mean", "dT_median", "absdT_mean",
                      "absdT_both_success_mean", "fc_zero", "fc_allrows_zero", "all_chunks_identical",
                      "scene_not_identical"]:
                w.writerow([sec, d["label"], s, d[s], "", "", d["n"]])
            w.writerow([sec, d["label"], "share_outcome_differs", d["differ"], d["differ_lo"], d["differ_hi"], d["n"]])
            for q, x in zip((50, 75, 90, 99, 100), d["fc_q"]):
                w.writerow([sec, d["label"], f"first_chunk_exec_maxdiff_q{q}", x, "", "", d["n"]])
        for t, v in ps.items():
            w.writerow(["per_task", t, "fail_before", v["fail_before"], "", "", v["n"]])
            w.writerow(["per_task", t, "fail_after", v["fail_after"], "", "", v["n"]])
            w.writerow(["per_task", t, "diff_after_minus_before", v["diff"], v["lo"], v["hi"], v["n"]])
    print("\n".join(L[:12]))


if __name__ == "__main__":
    main()
