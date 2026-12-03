"""Sanity gate: compare audit `full` variant with every available official retrain of the same cell
(other experimenter's outputs, read-only). Reports AUC diff and max per-step score diff.
Writes results/audit_P/sanity_gate.csv and prints a table."""
import csv
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "results/audit_P"
SOURCES = {  # label -> glob root (layout <root>/<b>_<split>/<b>/<split>_<run>/result.json or per-run variants)
    "official_cpu": RUN / "results/table1_train_official",
    "official_cpu_aborted20way_finished": RUN / "results/aborted_cpu_20way/table1_train_official",
    "cpuseed0": RUN / "results/table1_train_cpuseed0",
    "gpu_seed0": RUN / "results/table1_train_gpu_seed0",
}
rows = []
for label, root in SOURCES.items():
    if not root.exists():
        continue
    for res in root.rglob("result.json"):
        d = res.parent
        cell = d.name
        b = d.parent.name
        mine = OUT / b / cell / "full"
        if not (mine / "result.json").exists() or not (d / "predictions.npz").exists():
            continue
        r = json.loads(res.read_text())
        m = json.loads((mine / "result.json").read_text())
        po = np.load(d / "predictions.npz"); pm = np.load(mine / "scores.npz")
        eo = json.loads((d / "episodes.json").read_text()); em = json.loads((mine / "episodes.json").read_text())
        same_order = [e["audit_id"] for e in eo] == [e["audit_id"] for e in em]
        step = max(float(np.abs(po[f"episode_{j}"] - pm[f"episode_{j}"]).max()) for j in range(len(eo))) if same_order else float("nan")
        try:
            ho = json.loads((d / "history.json").read_text()).get("selected_epoch")
        except FileNotFoundError:
            ho = None
        rows.append(dict(source=label, benchmark=b, cell=cell, their_auc=r["auc"], audit_auc=m["auc_taskmax_q25"],
                         abs_diff=abs(r["auc"] - m["auc_taskmax_q25"]), max_step_diff=step,
                         their_epoch=ho, audit_epoch=m["selected_epoch"], audit_device=m["device"],
                         path=str(d.relative_to(RUN))))
rows.sort(key=lambda x: (x["benchmark"], x["cell"], x["source"]))
if rows:
    with (OUT / "sanity_gate.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['source']:<36} {r['benchmark']:<26} {r['cell']:<14} theirs={r['their_auc']:.4f} audit={r['audit_auc']:.4f} "
          f"|d|={r['abs_diff']:.2e} step={r['max_step_diff']:.2e} ep {r['their_epoch']}/{r['audit_epoch']} [{r['audit_device']}]")
