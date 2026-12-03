"""[exp-D0] pi0 diagnosis: Part 3 table (our harness, one-factor variants vs campaign3b baseline) + Part 2 (official
LeRobot eval) summary. Reads only; writes results/pi0_diag/{part3_variants.csv, part3_per_task.csv, part2_official.csv,
part3_episodes.csv}. Usage: source env_rollout.sh && python -B scripts/pi0_diag_analyze.py
Intervals: Wilson 95 % for a rate; Newcombe hybrid score (method 10) 95 % for a difference of two independent rates.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import math
import os
from collections import defaultdict
from pathlib import Path

R = Path(os.environ.get("RUN_DIR", _AUDIT_ROOT))
OUT = R / "results/pi0_diag"
VARIANTS = ["replan50", "replan10", "fp32", "single", "steps520"]
Z = 1.959963984540054


def wilson(k, n):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    den = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return c - h, c + h


def newcombe(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def read_jsonl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def short(task):
    return task.split("/")[-1]


def load_baseline():
    rows = {}
    for c in ["campaign3b", "campaign3b_rerun_b1"]:  # the re-run replaces the crashed record of the same key
        if not (R / "data/pi0_nominal" / c / "episodes.jsonl").exists():   # [exp-G0F] E2a: hidden GPU-0 dir in the overlay
            continue
        for r in read_jsonl(R / "data/pi0_nominal" / c / "episodes.jsonl"):
            if r.get("success") is None:
                continue
            rows[r["key"]] = dict(r, source=c)
    cells = [r for r in rows.values() if r["init"] < 10]
    return cells


def load_variant(v):
    p = R / "data/pi0_nominal" / f"_diag_{v}" / "episodes.jsonl"
    if not p.exists():
        return None, None
    recs = read_jsonl(p)
    meta = json.load(open(p.parent / "meta.json"))
    return recs, meta


def summarize(name, recs, base300=None, base0=None, note=""):
    ok = [r for r in recs if r.get("success") is not None]
    n, k = len(ok), sum(bool(r["success"]) for r in ok)
    lo, hi = wilson(k, n)
    succT = [r["T"] for r in ok if r["success"]]
    fails = [r for r in ok if not r["success"]]
    at_lim = [r for r in fails if r.get("end_reason") == "max_steps"]
    row = dict(variant=name, episodes=n, crashed=len(recs) - n, successes=k, rate=k / n if n else float("nan"),
               wilson_lo=lo, wilson_hi=hi,
               mean_T_success=sum(succT) / len(succT) if succT else float("nan"),
               failures=len(fails), share_fail_at_step_limit=len(at_lim) / len(fails) if fails else float("nan"),
               peak_reserved_mib=max((r.get("cuda_max_reserved_mb") or 0) for r in ok) if ok else float("nan"),
               peak_alloc_mib=max((r.get("cuda_max_alloc_mb") or 0) for r in ok) if ok else float("nan"),
               median_infer_ms=(sorted(r["median_infer_ms"] for r in ok)[len(ok) // 2] if ok else float("nan")),
               note=note)
    for tag, b in (("300", base300), ("seed0", base0)):
        if b is None:
            row[f"diff_vs_base{tag}"] = row[f"diff_lo_{tag}"] = row[f"diff_hi_{tag}"] = ""
            continue
        bn, bk = b
        dlo, dhi = newcombe(k, n, bk, bn)
        row[f"diff_vs_base{tag}"] = k / n - bk / bn
        row[f"diff_lo_{tag}"], row[f"diff_hi_{tag}"] = dlo, dhi
    per_task = defaultdict(lambda: [0, 0])
    for r in ok:
        per_task[short(r["task"])][0] += bool(r["success"])
        per_task[short(r["task"])][1] += 1
    return row, per_task


def main():
    base = load_baseline()
    keys100 = sorted({r["key"].replace("|seed1|", "|seed0|").replace("|seed2|", "|seed0|") for r in base})
    assert len(keys100) == 100, len(keys100)
    b0 = [r for r in base if r["seed"] == 0]
    assert len(base) == 300 and len(b0) == 100, (len(base), len(b0))
    B300 = (len(base), sum(r["success"] for r in base))
    B0 = (len(b0), sum(r["success"] for r in b0))
    rows, tasks = [], {}
    r_, t_ = summarize("baseline (campaign3b, seeds 0-2)", base, note="replan 5, bf16, 2 rows, 500 steps")
    rows.append(r_); tasks[r_["variant"]] = t_
    r_, t_ = summarize("baseline seed 0 only", b0, base300=B300)
    rows.append(r_); tasks[r_["variant"]] = t_
    ep_rows = []
    for v in VARIANTS:
        recs, meta = load_variant(v)
        if recs is None:
            continue
        assert {r["key"] for r in recs} <= set(keys100), v
        # baseline restricted to the variant's own cells (identical to B300 / B0 when all 100 cells are done)
        cells = {(r["task"], r["init"]) for r in recs if r.get("success") is not None}
        bc = [r for r in base if (r["task"], r["init"]) in cells]
        bc0 = [r for r in bc if r["seed"] == 0]
        note = json.dumps(meta.get("diag")) + ("" if len(cells) == 100 else
                                                f"; PARTIAL: {len(cells)} cells, baseline restricted to them "
                                                f"({sum(r['success'] for r in bc)}/{len(bc)}, seed0 "
                                                f"{sum(r['success'] for r in bc0)}/{len(bc0)})")
        r_, t_ = summarize(v, recs, base300=(len(bc), sum(r["success"] for r in bc)),
                           base0=(len(bc0), sum(r["success"] for r in bc0)), note=note)
        r_["baseline_cells_300"] = f"{sum(r['success'] for r in bc)}/{len(bc)}"
        r_["baseline_cells_seed0"] = f"{sum(r['success'] for r in bc0)}/{len(bc0)}"
        rows.append(r_); tasks[v] = t_
        for r in recs:
            ep_rows.append(dict(variant=v, key=r["key"], task=short(r["task"]), init=r["init"], seed=r["seed"],
                                success=r.get("success"), T=r.get("T"), end_reason=r.get("end_reason"),
                                n_calls=r.get("n_calls"), median_infer_ms=r.get("median_infer_ms"),
                                cuda_max_reserved_mb=r.get("cuda_max_reserved_mb"), error=bool(r.get("error"))))
    for r in base:
        ep_rows.append(dict(variant="baseline", key=r["key"], task=short(r["task"]), init=r["init"], seed=r["seed"],
                            success=r["success"], T=r["T"], end_reason=r["end_reason"], n_calls=r["n_calls"],
                            median_infer_ms=r["median_infer_ms"], cuda_max_reserved_mb=r["cuda_max_reserved_mb"],
                            error=False))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "part3_variants.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})
    task_names = sorted({t for d in tasks.values() for t in d})
    with open(OUT / "part3_per_task.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["task"] + [f"{v} (succ/n)" for v in tasks])
        for t in task_names:
            w.writerow([t] + [f"{tasks[v][t][0]}/{tasks[v][t][1]}" if t in tasks[v] else "" for v in tasks])
    with open(OUT / "part3_episodes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ep_rows[0].keys()))
        w.writeheader(); w.writerows(ep_rows)
    # ---- Part 2
    off = []
    for d in sorted((OUT / "official").glob("l10_nas*")):
        p = d / "eval_info.json"
        if not p.exists():
            continue
        info = json.load(open(p))
        desc = json.load(open(d / "task_descriptions.json")) if (d / "task_descriptions.json").exists() else {}
        for t in info["per_task"]:
            m = t["metrics"]
            off.append(dict(run=d.name, task_id=t["task_id"], task=desc.get(f"libero_10_{t['task_id']}", ""),
                            n=len(m["successes"]), successes=sum(m["successes"])))
        o = info["overall"]
        off.append(dict(run=d.name, task_id="overall", task="", n=o["n_episodes"], successes=o["n_success"]))
    if off:
        with open(OUT / "part2_official.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["run", "task_id", "task", "n", "successes", "rate", "wilson_lo",
                                              "wilson_hi"])
            w.writeheader()
            for r in off:
                lo, hi = wilson(r["successes"], r["n"])
                w.writerow(dict(r, rate=r["successes"] / r["n"], wilson_lo=lo, wilson_hi=hi))
    # ---- print
    for r in rows:
        d = r.get("diff_vs_base300", "")
        ds = (f"  d300 {100 * d:+.1f} [{100 * r['diff_lo_300']:+.1f}, {100 * r['diff_hi_300']:+.1f}]"
              f"  d0 {100 * r['diff_vs_baseseed0']:+.1f} [{100 * r['diff_lo_seed0']:+.1f}, {100 * r['diff_hi_seed0']:+.1f}]"
              if d != "" and "diff_vs_baseseed0" in r and r["diff_vs_baseseed0"] != "" else
              (f"  d300 {100 * d:+.1f} [{100 * r['diff_lo_300']:+.1f}, {100 * r['diff_hi_300']:+.1f}]" if d != "" else ""))
        print(f"{r['variant']:34s} n={r['episodes']:3d} crashed={r['crashed']} k={r['successes']:3d} "
              f"{100 * r['rate']:5.1f} [{100 * r['wilson_lo']:.1f}, {100 * r['wilson_hi']:.1f}]{ds}  "
              f"T_succ {r['mean_T_success']:.0f}  fail@limit {r['share_fail_at_step_limit']:.2f}  "
              f"peak_res {r['peak_reserved_mib']:.0f} MiB  infer {r['median_infer_ms']:.0f} ms  {r['note']}")
    print()
    with open(OUT / "part3_per_task.csv") as f:
        for line in f:
            print(line.rstrip())
    print()
    for r in off:
        print(r)
    # ---- official vs harness (same 100 cells: tasks 0-9 x init states 0-9)
    harness = {r["variant"]: (r["episodes"], r["successes"]) for r in rows}
    offo = {r["run"]: (r["n"], r["successes"]) for r in off if r["task_id"] == "overall"}
    pairs = [("l10_nas50", "baseline (campaign3b, seeds 0-2)"), ("l10_nas50", "replan50"),
             ("l10_nas10", "baseline (campaign3b, seeds 0-2)"), ("l10_nas10", "replan10"),
             ("l10_nas5", "baseline (campaign3b, seeds 0-2)"), ("l10_nas5", "baseline seed 0 only")]
    cmp_rows = []
    for o, h in pairs:
        if o in offo and h in harness:
            (n1, k1), (n2, k2) = offo[o], harness[h]
            lo, hi = newcombe(k1, n1, k2, n2)
            cmp_rows.append(dict(official=o, harness=h, official_rate=k1 / n1, harness_rate=k2 / n2,
                                 diff=k1 / n1 - k2 / n2, diff_lo=lo, diff_hi=hi))
            print(f"official {o} {k1}/{n1} vs harness {h} {k2}/{n2}: {100 * (k1 / n1 - k2 / n2):+.1f} "
                  f"[{100 * lo:+.1f}, {100 * hi:+.1f}]")
    if cmp_rows:
        with open(OUT / "part2_vs_part3.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(cmp_rows[0].keys()))
            w.writeheader(); w.writerows(cmp_rows)


if __name__ == "__main__":
    main()
