"""V4 diagnostics, plan section 4.7 (POST HOC, exploratory): reference values of UNTRAINED models
(docs/plan/PLAN_1223_V4_DIAG.md section 4.7). Added after the track A results and before any label-permutation
replicate r >= 1 was evaluated; changes no V4 reading. Described only.

  source <mirror>/complementarity/env.sh
  CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=<gpu> nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_init.py score
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_init.py analyze

score (GPU; E1 ran on the same GPU model)
  For M4 and M7 and every (fold 0-4, seed 0-2) build the monitor exactly as comp.v4_train.fit_v4 does up to the point
  just before the first optimizer step: torch.manual_seed(seed_int(seed, fold, 25)); MonitorLSTM(slot_dims(group),
  n_tasks).to(device); set_stats(slot_stats(train episodes of the fold, c = 25)). No label is read, nothing is
  trained. state_sha1 of this model (parameters AND the input-statistics buffers mu_/sd_) is compared with the
  'init_sha1' stored in the meta of EVERY E1 model file of the same (group, fold, seed) (all arms, label schemes and
  grid configurations). If any comparison fails the program writes init_reference/checks.json and stops (exit 1)
  before scoring anything. Otherwise all 3,000 episodes are scored in eval mode with comp.rq3_train.score_lstm and
  stored as $COMP_WORK/v4/diag/init/models/init-<group>-c25-f<fold>-s<seed>.npz (meta, percall, part, keys_sha).
  Also (descriptive): relative parameter distance between the initial weights and the selected permuted-label E1
  models (aggregation/selected.csv, labels perm, arms hybrid and bce0), read from $COMP_WORK/v4/e1/models/*.pt.
analyze (CPU)
  Out-of-fold per-call risks (test-fold rows of each (fold, seed) model), the 815 pairs, pair values with tolerance
  1e-6, seed mean, scene bootstrap (comp.v4_diag, as track A). For max, last, mean, last5: same-scene AUROC of the
  untrained M4 and M7 and G = M7 - M4 with 95 % interval, bootstrap SE and the three per-seed values.

Outputs in $COMP_WORK/out/final_1223_v4/diagnostics/: init_reference.csv, init_reference/{checks.json, manifest.json,
estimates_detail.csv, by_pair.csv.gz, variation.csv, weight_distance.csv}.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, rq3_train as RT, v4_diag as VD  # noqa: E402
from comp.v4_train import state_sha1  # noqa: E402

STATUS = ("post hoc exploratory diagnostic (docs/plan/PLAN_1223_V4_DIAG.md section 4.7), added after the track A "
          "results and before any replicate r >= 1 was evaluated; untrained models, no labels; described only")
NOTE = "untrained, no labels, described only; post hoc; no V4 reading changes"
INTERVAL = ("95% percentile bootstrap, scenes resampled within task, 2,000 resamples (seed 20261118, [init]); "
            "differences per pair and per resample on the same pairs")
POP = "within-scene pairs (comp.pairs.build_pairs(25)): E, one failure and one success, both with 25 calls"
FOLD_USE = ("test-fold (OOF) scores of the untrained model of each (fold, seed); initial weights do not depend on the "
            "grid configuration, so one model per (group, fold, seed) and no selection; mean of 3 training seeds")
INPUTS = {"M4": "A + P", "M7": "A + P + V0 + Vt"}
FEATS = "dinov3_vitb16"


def git_head(root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:          # noqa: BLE001
        return "unknown"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def out_root(a) -> Path:
    return Path(a.out or RD.work_dir() / "out" / "final_1223_v4" / "diagnostics")


def e1_models(a) -> Path:
    return Path(a.e1 or RD.work_dir() / "v4" / "e1") / "models"


def init_models(a) -> Path:
    return Path(a.work or RD.work_dir() / "v4" / "diag" / "init") / "models"


def init_id(group: str, fold: int, seed: int) -> str:
    return f"init-{group}-c{VD.C}-f{fold}-s{seed}"


def e1_init_index(md: Path) -> dict:
    """{(group, fold, seed): [(file name, arm, labels, cfg, init_sha1)]} over every E1 model file of M4 and M7."""
    idx = defaultdict(list)
    for f in sorted(glob.glob(str(md / "*.npz"))):
        m = RT.read_meta(f)
        if m["group"] not in VD.GROUPS:
            continue
        idx[(m["group"], int(m["fold"]), int(m["seed"]))].append(
            dict(file=Path(f).name, arm=m["arm"], labels=m["labels"], cfg=m["cfg"], init_sha1=m["init_sha1"],
                 seed_int=int(m["seed_int"]), model_cls=m.get("model_cls"), vis=m.get("vis"), c=int(m["c"])))
    return idx


def build_untrained(dd, d, sp, group: str, seed: int):
    """The model of comp.v4_train.fit_v4 just before the first optimizer step (same calls, same order)."""
    import torch
    from comp.rq3_models import MonitorLSTM
    slots = RD.GROUPS[group]
    si = RT.seed_int(seed, sp.fold, VD.C)
    torch.manual_seed(si)
    model = MonitorLSTM(RD.slot_dims(group), d.n_tasks).to(dd.device)
    model.set_stats(RT.slot_stats(dd, slots, sp.train, VD.C))
    return model, si


def nvidia_smi_index_of_current_device() -> int | None:
    """nvidia-smi index of the CUDA device 0 of this process (matched by PCI bus id; the bus id is not stored)."""
    import torch
    try:
        p = torch.cuda.get_device_properties(0)
        mine = f"{p.pci_domain_id:08x}:{p.pci_bus_id:02x}:{p.pci_device_id:02x}"
        out = subprocess.run(["nvidia-smi", "--query-gpu=index,pci.bus_id", "--format=csv,noheader"],
                             capture_output=True, text=True, check=True).stdout
        for line in out.strip().splitlines():
            i, bus = [x.strip() for x in line.split(",")]
            if bus.lower().split(".")[0] == mine:
                return int(i)
    except Exception:          # noqa: BLE001
        return None
    return None


# ----------------------------------------------------------------------------------------------------------------
def cmd_score(a):
    import torch
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: export the GPU picked by tools/gpu_status.sh")
    if os.environ.get("CUDA_DEVICE_ORDER") != "PCI_BUS_ID":
        sys.exit("set CUDA_DEVICE_ORDER=PCI_BUS_ID so that the CUDA index equals the nvidia-smi index")
    t0 = time.time()
    RT.setup_torch(1)
    repo = Path(os.environ["COMP_REPO"])
    out = out_root(a) / "init_reference"
    out.mkdir(parents=True, exist_ok=True)
    md_init = init_models(a)
    md_init.mkdir(parents=True, exist_ok=True)
    md_e1 = e1_models(a)
    smi_index = nvidia_smi_index_of_current_device()
    print(f"cuda device 0 = nvidia-smi index {smi_index} ({torch.cuda.get_device_name(0)})", flush=True)
    if a.require_index is not None and smi_index != a.require_index:
        sys.exit(f"device is nvidia-smi index {smi_index}, required {a.require_index}: stop")
    e1 = e1_init_index(md_e1)
    d = RD.load_dataset(RD.default_root() / "dataset.npz", RD.vis_path(FEATS), mmap_vis=False)
    dd = RT.DevData(d, "cuda", True)
    allidx = np.arange(d.N)
    keys_sha = RD.keys_sha(d.keys)
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    checks = dict(status=STATUS, commit=git_head(repo), gpu=torch.cuda.get_device_name(0),
                  cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
                  cuda_device_order=os.environ.get("CUDA_DEVICE_ORDER"), nvidia_smi_index=smi_index,
                  torch=torch.__version__, models={})
    # (1) does the initial weight depend on anything but (group, fold, seed)? (E1 metas)
    dep = {}
    for k, rows in sorted(e1.items()):
        shas = sorted({r["init_sha1"] for r in rows})
        dep[f"{k[0]}-f{k[1]}-s{k[2]}"] = dict(n_e1_files=len(rows), n_distinct_init_sha1=len(shas),
                                              cfgs=sorted({r["cfg"] for r in rows}),
                                              arms_labels=sorted({f"{r['arm']}.{r['labels']}" for r in rows}))
    checks["e1_init_sha1_by_group_fold_seed"] = dep
    checks["e1_n_files_M4_M7"] = int(sum(len(v) for v in e1.values()))
    checks["init_independent_of_grid_config_arm_labels"] = bool(
        len(dep) == 2 * RD.N_FOLDS * len(VD.SEEDS) and all(v["n_distinct_init_sha1"] == 1 for v in dep.values()))
    # (2) rebuild and compare, every (group, fold, seed); no scoring before all comparisons pass
    built = {}
    for g in VD.GROUPS:
        for f in range(RD.N_FOLDS):
            for s in VD.SEEDS:
                model, si = build_untrained(dd, d, splits[f], g, s)
                mine = state_sha1(model)
                rows = e1[(g, f, s)]
                eq = [r["init_sha1"] == mine for r in rows]
                checks["models"][init_id(g, f, s)] = dict(
                    group=g, fold=f, seed=s, seed_int=si, init_sha1=mine, n_e1_files_compared=len(rows),
                    n_equal=int(sum(eq)), all_equal=bool(rows and all(eq)),
                    e1_seed_int_equal=bool(all(r["seed_int"] == si for r in rows)),
                    e1_model_cls=sorted({str(r["model_cls"]) for r in rows}))
                built[(g, f, s)] = model
    # determinism: build one model twice
    again = {g: state_sha1(build_untrained(dd, d, splits[0], g, 0)[0]) for g in VD.GROUPS}
    checks["rebuild_twice_equal"] = all(again[g] == checks["models"][init_id(g, 0, 0)]["init_sha1"] for g in VD.GROUPS)
    passed = (checks["init_independent_of_grid_config_arm_labels"] and checks["rebuild_twice_equal"]
              and all(m["all_equal"] and m["e1_seed_int_equal"] for m in checks["models"].values()))
    checks["n_models"] = len(checks["models"])
    checks["n_comparisons"] = int(sum(m["n_e1_files_compared"] for m in checks["models"].values()))
    checks["init_sha1_reproduced"] = bool(passed)
    if not passed:
        (out / "checks.json").write_text(json.dumps(checks, indent=1))
        sys.exit("E1 init_sha1 not reproduced: see init_reference/checks.json; nothing scored")
    # (3) score all 3,000 episodes (eval mode) with the untrained models
    for (g, f, s), model in built.items():
        model.eval()
        pc = RT.score_lstm(model, dd, g, allidx, VD.C).astype(np.float32)
        meta = dict(id=init_id(g, f, s), group=g, fold=f, seed=s, c=VD.C, trained=False, labels_used=None,
                    seed_int=checks["models"][init_id(g, f, s)]["seed_int"],
                    init_sha1=checks["models"][init_id(g, f, s)]["init_sha1"], slots=[list(x) for x in RD.GROUPS[g]],
                    vis=RD.vis_path(FEATS).name if RD.needs_vision(g) else None, n_train=len(splits[f].train),
                    device="cuda", host_gpu=torch.cuda.get_device_name(0), torch=torch.__version__,
                    commit=checks["commit"], status=STATUS)
        tmp = md_init / f".{init_id(g, f, s)}.{os.getpid()}.tmp.npz"
        np.savez(tmp, meta=np.array(json.dumps(meta)), percall=pc, part=splits[f].part(d.N),
                 keys_sha=np.array(keys_sha))
        os.replace(tmp, md_init / f"{init_id(g, f, s)}.npz")
        print(init_id(g, f, s), "scored", flush=True)
    # (4) descriptive: distance of the selected permuted-label E1 models from their initial weights
    sel = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "diagnostics" / "aggregation" / "selected.csv")
    sel = sel[(sel.labels == "perm") & sel.arm.isin(["hybrid", "bce0"])]
    wrows = []
    for r in sel.itertuples():
        init_sd = {k: v.detach().cpu().double() for k, v in built[(r.group, int(r.fold), int(r.seed))].state_dict().items()}
        ck = torch.load(md_e1 / f"{r.id}.pt", map_location="cpu", weights_only=False)
        sd = {k: v.double() for k, v in ck["state_dict"].items()}
        par = [k for k in sd if not (k.startswith("mu_") or k.startswith("sd_"))]
        buf = [k for k in sd if k.startswith("mu_") or k.startswith("sd_")]
        diff2 = sum(float(((sd[k] - init_sd[k]) ** 2).sum()) for k in par)
        n0 = sum(float((init_sd[k] ** 2).sum()) for k in par)
        wrows.append(dict(id=r.id, arm=r.arm, labels=r.labels, group=r.group, fold=int(r.fold), seed=int(r.seed),
                          cfg=r.cfg, best_epoch=int(r.best_epoch), epochs_run=int(r.epochs_run),
                          n_steps_per_epoch=int((len(splits[int(r.fold)].train) + RT.BATCH - 1) // RT.BATCH),
                          rel_param_distance=float(np.sqrt(diff2 / n0)),
                          max_abs_param_change=float(max(float((sd[k] - init_sd[k]).abs().max()) for k in par)),
                          input_stats_buffers_equal=bool(all(torch.equal(sd[k], init_sd[k]) for k in buf))))
    wdf = pd.DataFrame(wrows)
    wdf.to_csv(out / "weight_distance.csv", index=False, float_format="%.17g")
    checks["weight_distance_n_models"] = len(wdf)
    checks["weight_distance_input_stats_buffers_all_equal"] = bool(wdf.input_stats_buffers_equal.all())
    checks["score_seconds"] = round(time.time() - t0, 1)
    (out / "checks.json").write_text(json.dumps(checks, indent=1))
    print(json.dumps({k: v for k, v in checks.items() if not isinstance(v, dict)}, indent=1), flush=True)


# ----------------------------------------------------------------------------------------------------------------
def load_oof_init(md: Path, group: str, keys_sha: str, n: int) -> np.ndarray:
    pc = np.full((len(VD.SEEDS), n, VD.C), np.nan, np.float32)
    filled = np.zeros((len(VD.SEEDS), n), bool)
    for fold in range(RD.N_FOLDS):
        for si, seed in enumerate(VD.SEEDS):
            with np.load(md / f"{init_id(group, fold, seed)}.npz", allow_pickle=False) as z:
                x, part = z["percall"], z["part"]
                if str(z["keys_sha"]) != keys_sha:
                    raise AssertionError(f"{init_id(group, fold, seed)}: episode order differs")
            assert x.shape == (n, VD.C)
            te = np.flatnonzero(part == RD.PART_TEST)
            assert not filled[si, te].any()
            pc[si, te] = x[te]
            filled[si, te] = True
    assert filled.all()
    return pc


def cmd_analyze(a):
    t0 = time.time()
    repo = Path(os.environ["COMP_REPO"])
    out = out_root(a)
    sub = out / "init_reference"
    checks = json.loads((sub / "checks.json").read_text())
    if not checks.get("init_sha1_reproduced"):
        sys.exit("score step did not pass: no new number")
    md = init_models(a)
    ctx = VD.pair_context()
    P, d = ctx["P"], ctx["d"]
    pcs = {g: load_oof_init(md, g, ctx["keys_sha"], d.N) for g in VD.GROUPS}
    ac = dict(n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks,
              pairs_815_151_10=bool(len(P) == 815 and P.n_cells == 151 and P.n_tasks == 10),
              valid_calls={g: VD.pair_valid_calls(pcs[g], ctx) for g in VD.GROUPS})
    ac["all_pair_members_25_valid_calls"] = all(v["L_ge_25"] and v["n_calls_ge_25"] and v["percall_all_finite"]
                                                for v in ac["valid_calls"].values())
    est, pv = {}, {}
    for agg in VD.AGGS:
        S = {g: VD.aggregate(pcs[g], agg) for g in VD.GROUPS}
        V = {g: VD.pair_values(S[g], ctx) for g in VD.GROUPS}
        M = {g: V[g].mean(0) for g in VD.GROUPS}
        q = {}
        for name, mv, sv in (("M4", M["M4"], V["M4"]), ("M7", M["M7"], V["M7"]),
                             ("G", M["M7"] - M["M4"], V["M7"] - V["M4"])):
            st = VD.stat(mv, ctx)
            st["seeds"] = [float(x) for x in sv.mean(1)]
            q[name] = st
        est[agg] = q
        pv[agg] = V
        ac[f"share_tied_pairs_{agg}"] = {g: float((V[g] == 0.5).mean()) for g in VD.GROUPS}
    checks["analysis"] = ac
    passed = ac["pairs_815_151_10"] and ac["all_pair_members_25_valid_calls"]
    checks["analysis_passed"] = bool(passed)
    (sub / "checks.json").write_text(VD.dumps(checks))
    if not passed:
        sys.exit("analysis checks failed: see init_reference/checks.json")

    main_cols = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "e1" / "table_e1.csv", nrows=1).columns
    rows, det = [], []
    for agg in VD.AGGS:
        for name in ("M4", "M7", "G"):
            e = est[agg][name]
            if name == "G":
                quantity = "G = M7 - M4, untrained models"
                unit, monitors, inputs = "difference in AUROC (0-1)", "M7 minus M4", "A + P + V0 + Vt minus A + P"
            else:
                quantity = f"same-scene AUROC of {name}, untrained (initial weights of fit_v4, no training)"
                unit, monitors, inputs = "AUROC (0-1)", f"{name} (LSTM)", INPUTS[name]
            rid = f"VD-INIT-{agg.upper()}-{name}"
            rows.append(dict(id=rid, block=f"V4 diagnostics 4.7: untrained reference, aggregation {agg}",
                             quantity=f"{quantity}, no labels, aggregation {agg} ({VD.AGG_DEF[agg]})",
                             unit=unit, policy="SmolVLA (LIBERO-10)", monitors=monitors, inputs=inputs,
                             cutoff_calls=VD.C, cutoff_env_steps=10 * VD.C, pairing_or_population=POP,
                             scoring=f"{agg}: {VD.AGG_DEF[agg]} of the per-call sigmoid", fold_use=FOLD_USE,
                             n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks, value=e["value"], lo95=e["lo95"],
                             hi95=e["hi95"], value_pts=round(100 * e["value"], 1), lo_pts=round(100 * e["lo95"], 1),
                             hi_pts=round(100 * e["hi95"], 1), interval=INTERVAL, status=STATUS, reading="",
                             source_file="audit/results/final_1223_v4/diagnostics/init_reference/by_pair.csv.gz",
                             source_selector=f"columns {agg}.init.<group>.s0..s2", note=NOTE,
                             seed0=e["seeds"][0], seed1=e["seeds"][1], seed2=e["seeds"][2]))
            det.append(dict(id=rid, aggregation=agg, quantity=name, value=e["value"], lo95=e["lo95"], hi95=e["hi95"],
                            boot_se=e["boot_se"], **{f"seed{i}": x for i, x in enumerate(e["seeds"])},
                            **{f"fold{i}": x for i, x in enumerate(e["folds"])}))
    tdf = pd.DataFrame(rows)[list(main_cols) + ["seed0", "seed1", "seed2"]]
    assert tdf.id.is_unique
    tdf.to_csv(out / "init_reference.csv", index=False, float_format="%.17g")
    pd.DataFrame(det).to_csv(sub / "estimates_detail.csv", index=False, float_format="%.17g")
    bcols = {}
    for agg in VD.AGGS:
        for g in VD.GROUPS:
            for i, s in enumerate(VD.SEEDS):
                bcols[f"{agg}.init.{g}.s{s}"] = pv[agg][g][i]
    bp = pd.DataFrame(dict(pair_index=np.arange(len(P)), pair_id=[CP.pair_id(f, s) for f, s in zip(P.f_key, P.s_key)],
                           scene=P.gi, task=P.task, test_fold=ctx["pair_fold"], f_row=ctx["f_rows"],
                           s_row=ctx["s_rows"], **bcols))
    bp.to_csv(sub / "by_pair.csv.gz", index=False)
    vrows = []
    for g in VD.GROUPS:
        rr, paired = VD.variation_rows(pcs[g], ctx)
        for r in rr + [paired]:
            vrows.append(dict(arm="init", labels="none", group=g, **r))
    vdf = pd.DataFrame(vrows)
    vdf.to_csv(sub / "variation.csv", index=False, float_format="%.17g")
    inputs = {f"v4/diag/init/models/{p.name}": sha256(p) for p in sorted(md.glob("init-*.npz"))}
    inputs["rq3/dataset.npz"] = sha256(RD.default_root() / "dataset.npz")
    sel = repo / "audit" / "results" / "final_1223_v4" / "diagnostics" / "aggregation" / "selected.csv"
    inputs["audit/results/final_1223_v4/diagnostics/aggregation/selected.csv"] = sha256(sel)
    man = dict(item="V4 diagnostics 4.7: reference values of untrained models", status=STATUS,
               spec="docs/plan/PLAN_1223_V4_DIAG.md section 4.7", commit=git_head(repo),
               score_commit=checks.get("commit"),
               program="complementarity/scripts/v4_diag_init.py score (GPU) and analyze (CPU); module comp/v4_diag.py",
               settings=dict(c=VD.C, tol=VD.TOL, aggregations=VD.AGG_DEF, n_boot=CP.N_BOOT, boot_seed=CP.BOOT_SEED,
                             boot_scheme="init", init=("torch.manual_seed(comp.rq3_train.seed_int(seed, fold, 25)); "
                                                       "MonitorLSTM(slot_dims(group), n_tasks); set_stats(slot_stats("
                                                       "train episodes of the fold, c = 25)); no optimizer step"),
                             weight_distance=("selected permuted-label E1 models (hybrid, bce0; aggregation/"
                                              "selected.csv): sqrt(sum (theta - theta0)^2 / sum theta0^2) over the "
                                              "parameters (buffers mu_/sd_ excluded)")),
               n_inputs=len(inputs), inputs=inputs,
               files=sorted([str(p.relative_to(out)) for p in sub.iterdir() if not p.name.startswith(".")]
                            + ["init_reference.csv"]),
               eval_seconds=round(time.time() - t0, 1))
    (sub / "manifest.json").write_text(json.dumps(man, indent=1))
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(tdf[["id", "value_pts", "lo_pts", "hi_pts", "seed0", "seed1", "seed2"]].to_string())
        print(pd.DataFrame(det)[["id", "boot_se"]].to_string())
        print(vdf.to_string())
        print(json.dumps({k: v for k, v in ac.items() if k != "valid_calls"}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["score", "analyze"])
    ap.add_argument("--e1", default=None, help="default $COMP_WORK/v4/e1 (read only)")
    ap.add_argument("--work", default=None, help="default $COMP_WORK/v4/diag/init")
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/diagnostics")
    ap.add_argument("--require-index", type=int, default=None,
                    help="stop unless CUDA device 0 is this nvidia-smi index")
    a = ap.parse_args()
    {"score": cmd_score, "analyze": cmd_analyze}[a.cmd](a)


if __name__ == "__main__":
    main()
