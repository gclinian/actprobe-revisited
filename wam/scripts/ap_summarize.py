"""Summarise the official ActProbe Table-1 launcher outputs and the released LIBERO data (read-only).

Usage (from the worktree root, with env_ap python):
  python scripts/ap_summarize.py --evaluate results/ap_table1/evaluate \
      --train results/ap_table1/train_libero --out results/ap_table1

Writes <out>/summary.csv (long format) and <out>/summary.md.
Nothing in the official repo is modified; the official loader and subsampler are imported read-only so that the
"cohort" statistics are exactly the episodes the launcher evaluates.
"""
import argparse
import csv
import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BENCHES = ["pi0_libero", "openvla_libero"]
FEATS = ["chunk_mse", "action_norm"]


def load_raw(bench):
    """All episodes exactly as stored in the jsonl files (no filtering)."""
    out = {}
    for p in sorted((ROOT/"benchmarks"/bench/"data/metrics_logs").glob("task_*.jsonl"),
                    key=lambda q: int(q.stem.split("_")[1])):
        eps = []
        for line in p.open():
            e = json.loads(line)
            steps = e["steps"]
            eps.append(dict(task=p.stem, episode_id=e["episode_id"], success=bool(e["success"]),
                            length=len(steps), length_field=e["length"],
                            feats={k: np.array([float(s.get(k, 0.0) or 0.0) for s in steps]) for k in FEATS}))
        out[p.stem] = eps
    return out


def cohort_keys(bench):
    """(task, episode_id) of the episodes the official launcher uses (T>=5 filter, openvla 50/task subsample)."""
    sys.path.insert(0, str(ROOT/"benchmarks"/bench/"code"))
    for m in [m for m in sys.modules if m == "lib" or m.startswith("lib.")]:
        del sys.modules[m]
    data = importlib.import_module("lib.data")
    eps = data.load_metrics_logs()
    if bench == "openvla_libero":
        eps = data.subsample_50eps(eps, seed=42)
    sys.path.pop(0)
    return {(t, e["episode_id"]) for t, items in eps.items() for e in items}


def group_stats(eps, cap):
    n = len(eps)
    fails = sum(not e["success"] for e in eps)
    lens = np.array([e["length"] for e in eps])
    r = dict(episodes=n, failures=fails, successes=n-fails, success_rate=100*(n-fails)/n if n else float("nan"),
             len_min=int(lens.min()), len_median=float(np.median(lens)), len_max=int(lens.max()),
             fail_at_cap=sum((not e["success"]) and e["length"] == cap for e in eps),
             succ_at_cap=sum(e["success"] and e["length"] == cap for e in eps), length_cap=cap)
    for lab, sub in [("succ", [e for e in eps if e["success"]]), ("fail", [e for e in eps if not e["success"]])]:
        r[f"len_median_{lab}"] = float(np.median([e["length"] for e in sub])) if sub else float("nan")
        for k in FEATS:
            if sub:
                # episode-weighted: mean over episodes of the per-episode mean over all rows (incl. t=0)
                r[f"{k}_{lab}_epmean"] = float(np.mean([e["feats"][k].mean() for e in sub]))
                # step-weighted: mean over all rows pooled
                r[f"{k}_{lab}_stepmean"] = float(np.concatenate([e["feats"][k] for e in sub]).mean())
            else:
                r[f"{k}_{lab}_epmean"] = r[f"{k}_{lab}_stepmean"] = float("nan")
    return r


def launcher_rows(path):
    rows = {}
    if path is None:
        return rows
    for b in BENCHES:
        f = path/b/"results.json"
        if f.is_file():
            for r in json.loads(f.read_text())["rows"]:
                rows[(b, r["split"], r["run"])] = r
    return rows


def history(path, b, split, run):
    f = path/b/f"{split}_{run}"/"history.json" if path else None
    return json.loads(f.read_text()) if f and f.is_file() else None


def fmt(x, d=2):
    return "nan" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evaluate", type=Path)
    ap.add_argument("--train", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--commands", type=Path, help="text file with the exact commands run (pasted into summary.md)")
    ap.add_argument("--notes", type=Path, help="markdown file appended as a Notes section")
    a = ap.parse_args()
    cfg = json.loads((ROOT/"configs/table1.json").read_text())
    ev, tr = launcher_rows(a.evaluate), launcher_rows(a.train)
    csv_rows, md = [], []

    def add(section, bench, split="", run="", cohort="", task="", metric="", value=""):
        csv_rows.append(dict(section=section, benchmark=bench, split=split, run=run, cohort=cohort,
                             task=task, metric=metric, value=value))

    md.append("# ActProbe official Table-1 code on released LIBERO data (CPU, server-B)\n")
    md.append("AUROC = failure-positive ROC-AUC of the max probe score within the first 25 % of the per-task max "
              "episode length (config metric: taskmax, q=0.25), x100. Mean ± population std (ddof=0) over the 3 "
              "fixed partitions shipped with the repo.\n")
    md.append("## AUROC: bundled checkpoints vs retrained vs paper\n")
    md.append("| benchmark | split | run | reference_auc (config) | bundled ckpt (evaluate) | |eval-ref| | retrained | "
              "retrain selected epoch / epochs run | paper target |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for b in BENCHES:
        for split in ["allseen", "unseen"]:
            runs = [r for r in cfg["benchmarks"][b]["runs"] if r["split"] == split]
            evs, trs = [], []
            for r in runs:
                e, t = ev.get((b, split, r["id"])), tr.get((b, split, r["id"]))
                h = history(a.train, b, split, r["id"])
                ep = f"{h.get('selected_epoch')} / {h.get('epochs_run')}" if h else ""
                if e: evs.append(e["auc"])
                if t: trs.append(t["auc"])
                md.append(f"| {b} | {split} | {r['id']} | {fmt(r['reference_auc'])} | {fmt(e['auc']) if e else 'n/a'} | "
                          f"{fmt(abs(e['auc']-r['reference_auc']), 6) if e else ''} | {fmt(t['auc']) if t else 'n/a'} | {ep} | |")
                add("auroc", b, split, r["id"], metric="reference_auc", value=r["reference_auc"])
                if e: add("auroc", b, split, r["id"], metric="bundled_ckpt_auc", value=e["auc"])
                if t: add("auroc", b, split, r["id"], metric="retrained_auc", value=t["auc"])
                if h:
                    add("auroc", b, split, r["id"], metric="retrain_selected_epoch", value=h.get("selected_epoch"))
                    add("auroc", b, split, r["id"], metric="retrain_epochs_run", value=h.get("epochs_run"))
                    add("auroc", b, split, r["id"], metric="retrain_elapsed_s", value=h.get("elapsed_seconds"))
            tgt = cfg["benchmarks"][b]["paper_targets"][split]
            ref = [r["reference_auc"] for r in runs]
            ms = lambda v: f"**{np.mean(v):.2f} ± {np.std(v):.2f}**" if len(v) == 3 else "n/a"
            md.append(f"| {b} | {split} | mean ± std | {ms(ref)} | {ms(evs)} | | {ms(trs)} | | **{tgt}** |")
            for name, v in [("reference_auc", ref), ("bundled_ckpt_auc", evs), ("retrained_auc", trs)]:
                if len(v) == 3:
                    add("auroc", b, split, "mean", metric=name, value=float(np.mean(v)))
                    add("auroc", b, split, "std_pop", metric=name, value=float(np.std(v)))
            add("auroc", b, split, "", metric="paper_target", value=tgt)

    md.append("\n## Released data (from `benchmarks/<b>/data/metrics_logs/task_*.jsonl`)\n")
    md.append("Rows = policy calls (one row per action chunk). `raw` = every episode in the files; `cohort` = the "
              "episodes the official launcher actually uses (loader drops T<5; openvla_libero is subsampled to 50/task "
              "with the official stratified `subsample_50eps(seed=42)`). Feature means: `ep` = mean over episodes of "
              "the per-episode mean over all rows (row t=0 has chunk_mse = 0 by construction); `step` = mean over all "
              "rows pooled. S = success, F = failure. `at cap` = episodes whose length equals the "
              "benchmark's maximum length (the step limit: pi0_libero 104 rows, openvla_libero 520 rows), i.e. timeouts.\n")
    for b in BENCHES:
        raw = load_raw(b)
        cap = max(e["length"] for v in raw.values() for e in v)  # = step limit in rows (all tasks share it)
        keys = cohort_keys(b)
        cohorts = [("raw", raw), ("cohort", {t: [e for e in v if (t, e["episode_id"]) in keys] for t, v in raw.items()})]
        nk = sum(len(v) for v in cohorts[1][1].values())
        if nk != len(keys):
            raise SystemExit(f"cohort key mismatch for {b}: {nk} vs {len(keys)}")
        for cname, data in cohorts:
            if b == "pi0_libero" and cname == "cohort" and nk == sum(map(len, raw.values())):
                md.append(f"### {b} (raw = cohort: all {nk} episodes used)\n")
                continue
            md.append(f"### {b} — {cname} ({sum(map(len, data.values()))} episodes)\n")
            md.append("| task | eps | fails | success % | fails / succ at cap | len min/med/max | med len S / F | chunk_mse S / F (ep) | "
                      "chunk_mse S / F (step) | action_norm S / F (ep) | action_norm S / F (step) |")
            md.append("|---|---|---|---|---|---|---|---|---|---|---|")
            for task in list(data) + ["ALL"]:
                eps = sum(data.values(), []) if task == "ALL" else data[task]
                s = group_stats(eps, cap)
                for k, v in s.items():
                    add("data", b, cohort=cname, task=task, metric=k, value=v)
                tl = f"**{task}**" if task == "ALL" else task
                md.append(f"| {tl} | {s['episodes']} | {s['failures']} | {fmt(s['success_rate'],1)} | {s['fail_at_cap']} / {s['succ_at_cap']} | "
                          f"{s['len_min']}/{fmt(s['len_median'],1)}/{s['len_max']} | "
                          f"{fmt(s['len_median_succ'],1)} / {fmt(s['len_median_fail'],1)} | "
                          f"{fmt(s['chunk_mse_succ_epmean'],5)} / {fmt(s['chunk_mse_fail_epmean'],5)} | "
                          f"{fmt(s['chunk_mse_succ_stepmean'],5)} / {fmt(s['chunk_mse_fail_stepmean'],5)} | "
                          f"{fmt(s['action_norm_succ_epmean'],4)} / {fmt(s['action_norm_fail_epmean'],4)} | "
                          f"{fmt(s['action_norm_succ_stepmean'],4)} / {fmt(s['action_norm_fail_stepmean'],4)} |")
            md.append("")
    if a.notes and a.notes.is_file():
        md.append("## Notes\n\n" + a.notes.read_text().rstrip() + "\n")
    if a.commands and a.commands.is_file():
        md.append("## Commands\n\n```bash\n" + a.commands.read_text().rstrip() + "\n```\n")
    a.out.mkdir(parents=True, exist_ok=True)
    with (a.out/"summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0]))
        w.writeheader()
        w.writerows(csv_rows)
    (a.out/"summary.md").write_text("\n".join(md) + "\n")
    print(f"wrote {a.out/'summary.csv'} ({len(csv_rows)} rows) and {a.out/'summary.md'}")


if __name__ == "__main__":
    main()
