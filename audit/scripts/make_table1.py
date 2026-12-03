"""Aggregate Table-1 reproduction results -> results/table1_repro.{md,json}. Std = population (ddof=0), as the repo."""
import json
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1] / "results"
BMS = ["pi0_libero", "openvla_libero", "groot_robocasa", "pi05_robocasa", "pi05_robocasa_multistage"]
NAME = {"pi0_libero": "pi0+LIBERO", "openvla_libero": "OpenVLA+LIBERO", "groot_robocasa": "GR00T+RoboCasa",
        "pi05_robocasa": "pi0.5+RoboCasaS", "pi05_robocasa_multistage": "pi0.5+RoboCasaL"}
PUB = {("pi0_libero", "allseen"): 80.1, ("pi0_libero", "unseen"): 71.4, ("openvla_libero", "allseen"): 76.3,
       ("openvla_libero", "unseen"): 73.8, ("groot_robocasa", "allseen"): 77.4, ("groot_robocasa", "unseen"): 76.3,
       ("pi05_robocasa", "allseen"): 70.0, ("pi05_robocasa", "unseen"): 73.8, ("pi05_robocasa_multistage", "allseen"): 82.7}
PUB_STAC = {("pi0_libero", "allseen"): 65.3, ("pi0_libero", "unseen"): 65.2, ("groot_robocasa", "allseen"): 73.6,
            ("groot_robocasa", "unseen"): 73.8, ("pi05_robocasa", "allseen"): 62.3, ("pi05_robocasa", "unseen"): 66.0,
            ("pi05_robocasa_multistage", "allseen"): 77.7}
PUB_KNN = {("pi0_libero", "allseen"): 68.9, ("pi0_libero", "unseen"): 57.2, ("openvla_libero", "allseen"): 72.1,
           ("openvla_libero", "unseen"): 42.0, ("groot_robocasa", "allseen"): 65.5, ("groot_robocasa", "unseen"): 70.3,
           ("pi05_robocasa", "allseen"): 56.3, ("pi05_robocasa", "unseen"): 44.4, ("pi05_robocasa_multistage", "allseen"): 71.1}
RUNS = ["run_1", "run_2", "run_3"]


def rows_from(path):
    out = {}
    for p in path:
        if p.is_file():
            for r in json.loads(p.read_text())["rows"]:
                out[(r["split"], r["run"])] = r["auc"]
    return out


def collect(tag, bm, split):
    """Per-run AUCs for a training tag (official / seedS / gpu_seedS / cpuseed0 per-run dirs)."""
    files = [R / f"table1_train_{tag}/{bm}_{split}/{bm}/results.json"]
    files += [R / f"table1_train_cpuseed0/{bm}_{split}_{r}/{bm}/results.json" for r in RUNS] if tag == "official" else []
    if tag == "seed0cpu":
        return collect("official", bm, split)
    got = rows_from(files)
    return [got.get((split, r)) for r in RUNS]


def fmt(vals):
    v = [x for x in vals if x is not None]
    if not v:
        return "not run", "—"
    m, s = float(np.mean(v)), float(np.std(v))
    per = "/".join("%.1f" % x if x is not None else "?" for x in vals)
    return ("%.2f ± %.2f" % (m, s)) + ("" if len(v) == len(vals) else f" (n={len(v)})"), per


inv = {b: json.loads((R / f"inventory/{b}.json").read_text()) for b in BMS}
base = {b: json.loads((R / f"baselines/{b}.json").read_text()) for b in BMS}
bund = {b: rows_from([R / f"table1_eval_bundled/{b}/results.json"]) for b in BMS}
table, js = [], []
for b in BMS:
    for split in ["allseen", "unseen"]:
        if (b, split) not in PUB:
            continue
        parts = {p["run"]: p for p in inv[b]["partitions"] if p["split"] == split}
        nt = "/".join(f"{parts[r]['test']['n_succ']}:{parts[r]['test']['n_fail']}" for r in RUNS)
        bd = [bund[b].get((split, r)) for r in RUNS]
        cpu = {t: collect(t, b, split) for t in ["official", "seed1", "seed2"]}
        gpu = {t: collect(f"gpu_seed{t}", b, split) for t in [0, 1, 2]}
        cpu_all = [x for t in cpu.values() for x in t]
        gpu_all = [x for t in gpu.values() for x in t]
        cpu_seedmeans = [np.mean([x for x in v if x is not None]) if any(x is not None for x in v) else None for v in cpu.values()]
        gpu_seedmeans = [np.mean([x for x in v if x is not None]) if any(x is not None for x in v) else None for v in gpu.values()]
        bl = [r for r in base[b] if r["split"] == split]
        stac = [r["stac_cumsum"] for r in bl]
        knn = [r.get("cosine_knn") for r in bl] if "cosine_knn" in bl[0] else None
        rec = dict(benchmark=b, split=split, published=PUB[(b, split)], test_succ_fail=nt, bundled=bd,
                   cpu_retrain={k: v for k, v in cpu.items()}, gpu_retrain={f"seed{k}": v for k, v in gpu.items()},
                   stac_single=stac, cosine_knn=knn, published_stac=PUB_STAC.get((b, split)),
                   published_knn=PUB_KNN.get((b, split)))
        js.append(rec)
        table.append([f"{NAME[b]} {'seen' if split == 'allseen' else 'unseen'}", "%.1f" % PUB[(b, split)],
                      *fmt(bd), *fmt(cpu["official"]),
                      fmt(cpu_seedmeans)[0] + " [" + fmt(cpu_seedmeans)[1] + "]", fmt(cpu_all)[0],
                      fmt(gpu_seedmeans)[0] + " [" + fmt(gpu_seedmeans)[1] + "]", fmt(gpu_all)[0], nt,
                      ("%.1f" % PUB_STAC[(b, split)]) if (b, split) in PUB_STAC else "—",
                      fmt(stac)[0] + " [" + fmt(stac)[1] + "]",
                      ("%.1f" % PUB_KNN[(b, split)]),
                      (fmt(knn)[0] + " [" + fmt(knn)[1] + "]") if knn else "n/a (no hidden states)"])
hdr = ["setting", "published ActProbe", "bundled ckpt eval mean ± std", "bundled per run (r1/r2/r3)",
       "retrain CPU repo-exact (model seed 0) mean ± std", "retrain CPU seed 0 per run",
       "retrain CPU: mean ± std over model seeds 0/1/2 [seed means]", "retrain CPU: all seed×run AUCs mean ± std",
       "retrain GPU port: over seeds 0/1/2 [seed means]", "retrain GPU port: all 9 AUCs",
       "test succ:fail per run", "STAC-Single published", "STAC-Single ours [r1/r2/r3]",
       "Cosine kNN published", "Cosine kNN ours [r1/r2/r3]"]
md = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)] + ["| " + " | ".join(r) + " |" for r in table]
(R / "table1_repro.json").write_text(json.dumps(js, indent=1, default=float))
(R / "table1_repro_table.md").write_text("\n".join(md) + "\n")
notes = """# Table 1 (ActProbe row) reproduction — q=0.25 ROC-AUC (%), failure = positive

Generated by `scripts/make_table1.py` from the raw outputs listed below (re-run it to refresh pending cells).
Metric = the repo's Table-1 metric: max score in the first ceil(0.25 * per-task max test length) chunk steps
("taskmax", `third_party/actprobe/scripts/_table1_core.py::score`). "run_k" = fixed released partition k (see
`results/repo_inventory.md` (d)); std = population std (ddof=0) over the 3 runs, as in the repo.

Columns:
- bundled ckpt eval: `bash scripts/run_table1.sh` with ACTPROBE_PYTHON=./env/bin/python -> `results/table1_eval_bundled/`
  (log `logs/table1_eval_bundled.log`). Runner asserts |AUC - reference_auc| <= 0.01; all 27 passed.
- retrain CPU repo-exact (model seed 0): `run_table1.sh --mode train` (CPU, deterministic, seed 0 hard-coded) ->
  `results/table1_train_official/<bm>_<split>/`; for GR00T/OpenVLA the same worker split per run via
  `scripts/train_seeded.py --seed 0 --run run_k` (bit-identical to the official recipe, verified on RoboCasaL) ->
  `results/table1_train_cpuseed0/`.
- CPU over model seeds 0/1/2: seeds 1,2 = identical worker with only the RNG seed patched (`scripts/train_seeded.py`)
  -> `results/table1_train_seed{1,2}/` (not run on CPU for GR00T/OpenVLA: too slow, see GPU port).
- GPU port: same recipe, tensors on CUDA (`scripts/train_seeded.py --device cuda`), seeds 0/1/2 ->
  `results/table1_train_gpu_seed{0,1,2}/`. Not bitwise equal to CPU (cuDNN LSTM numerics).
- STAC-Single / Cosine kNN: `scripts/run_baselines.py` on the same fixed partitions and metric -> `results/baselines/`
  (log `logs/baselines.log`). STAC = cumsum of chunk_mse (repo stac.py); OpenVLA has no stac.py in the repo (paper
  omits STAC there) — we applied the same formula anyway. Cosine kNN needs hidden states: only pi0.5 ships them.
- Per-job training logs: `logs/train/`; launcher `scripts/launch_table1_train.sh`; session logs
  `logs/table1_train.log` (CPU), `logs/table1_train_gpu.log` (GPU).

"""
(R / "table1_repro.md").write_text(notes + "\n".join(md) + "\n")
print("\n".join(md))
