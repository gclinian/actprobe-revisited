"""V4 diagnostics, track A (POST HOC, exploratory): score aggregation on the existing E1 models
(docs/plan/PLAN_1223_V4_DIAG.md section 3). Done after the V4 results were seen; changes no V4 reading.

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_aggregation.py aggregate
  CUDA_VISIBLE_DEVICES=<gpu> nice -n 10 $COMP_PY -B complementarity/scripts/v4_diag_aggregation.py reinfer

aggregate
  Step 1: with max, reproduce the rows of audit/results/final_1223_v4/e1/table_e1.csv (main E1 rows, every PERM and
  BERN row; value, lo95, hi95 to 1e-12), comp.v3.oof('M4'/'M7', 25) exactly from the stored models' per-call files,
  the E1 OOF scores (oof_scores.csv.gz) exactly, and confirm that both members of all 815 pairs have 25 valid calls.
  If any of these fails the program writes aggregation/checks.json and stops (exit 1) before any new number.
  Step 2: aggregation.csv (four aggregations x true / perm / bern labels).
  Step 3: aggregation/variation.csv (within-episode variation of the per-call risks by true outcome).
reinfer
  Spot check: reload 8 checkpoints of $COMP_WORK/v4/e1/models/*.pt (selected configurations of fold 0 seed 0 and
  fold 3 seed 2 for hybrid-perm-M7, bce0-perm-M7, hybrid-perm-M4, hybrid-true-M7), score all 3,000 episodes with
  comp.rq3_train.score_lstm on the GPU and compare with the stored percall arrays bit for bit.

Outputs in $COMP_WORK/out/final_1223_v4/diagnostics/: aggregation.csv, aggregation/{checks.json, manifest.json,
estimates_detail.csv, conditions.json, selected.csv, by_pair.csv.gz, variation.csv, reinfer_check.json}.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from comp import pairs as CP, rq3_data as RD, rq3_train as RT, v4_diag as VD  # noqa: E402

STATUS = ("post hoc exploratory diagnostic (docs/plan/PLAN_1223_V4_DIAG.md section 3), written after the V4 "
          "results were seen; described only, no reading")
NOTE = "post hoc; described only; the max rows repeat the original E1 metric; no V4 reading changes"
INTERVAL = ("95% percentile bootstrap, scenes resampled within task, 2,000 resamples (seed 20261118, [init]); "
            "differences per pair and per resample on the same pairs")
POP = "within-scene pairs (comp.pairs.build_pairs(25)): E, one failure and one success, both with 25 calls"
FOLD_USE = "test-fold (OOF) scores; config chosen by lowest validation BCE per fold and seed; mean of 3 training seeds"
LAB_NAME = {"true": "true labels", "perm": "within-task permuted labels (train and validation separately)",
            "bern": "Bernoulli labels (per part and task failure rate)"}
INPUTS = {"M4": "A + P", "M7": "A + P + V0 + Vt"}
# E1 table ids per (labels, quantity)
E1_ID = {("true", "BCE-M4"): "V4-E1-BCE-M4", ("true", "BCE-M7"): "V4-E1-BCE-M7",
         ("true", "HYB-M4"): "V4-E1-HYB-M4", ("true", "HYB-M7"): "V4-E1-HYB-M7",
         ("true", "G-BCE"): "V4-E1-G-BCE", ("true", "G-HYB"): "V4-E1-G-HYB", ("true", "I"): "V4-E1-I",
         ("true", "D4"): "V4-E1-D4", ("true", "D7"): "V4-E1-D7"}
for _l in ("perm", "bern"):
    _L = _l.upper()
    E1_ID.update({(_l, "HYB-M4"): f"V4-E1-{_L}-HYB-M4", (_l, "HYB-M7"): f"V4-E1-{_L}-HYB-M7",
                  (_l, "BCE-M4"): f"V4-E1-{_L}-BCE0-M4", (_l, "BCE-M7"): f"V4-E1-{_L}-BCE0-M7",
                  (_l, "G-HYB"): f"V4-E1-{_L}-G-HYB", (_l, "G-BCE"): f"V4-E1-{_L}-G-BCE0",
                  (_l, "I"): f"V4-E1-{_L}-I", (_l, "D4"): f"V4-E1-{_L}-D4", (_l, "D7"): f"V4-E1-{_L}-D7"})
NOT_JUDGED_TRUE = ("G-HYB", "I", "D7")      # V4 readings 'not judged' (true labels)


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


def bce_name(lab: str) -> str:
    return "BCE (stored main-run models)" if lab == "true" else "lambda = 0 (BCE only)"


def qid(lab: str, agg: str, q: str) -> str:
    qq = q if lab == "true" else q.replace("BCE", "BCE0")
    return f"VD-AGG-{lab.upper()}-{agg.upper()}-{qq}"


def quantity_text(lab: str, agg: str, q: str) -> tuple:
    b = bce_name(lab)
    t = {"HYB-M4": ("same-scene AUROC of M4, Hybrid", "AUROC (0-1)", "M4 (LSTM)", INPUTS["M4"]),
         "HYB-M7": ("same-scene AUROC of M7, Hybrid", "AUROC (0-1)", "M7 (LSTM)", INPUTS["M7"]),
         "BCE-M4": (f"same-scene AUROC of M4, {b}", "AUROC (0-1)", "M4 (LSTM)", INPUTS["M4"]),
         "BCE-M7": (f"same-scene AUROC of M7, {b}", "AUROC (0-1)", "M7 (LSTM)", INPUTS["M7"]),
         "G-HYB": ("G(Hybrid) = M7 - M4 under Hybrid", "difference in AUROC (0-1)", "M7 minus M4",
                   "A + P + V0 + Vt minus A + P"),
         "G-BCE": (f"G = M7 - M4 under {b}", "difference in AUROC (0-1)", "M7 minus M4",
                   "A + P + V0 + Vt minus A + P"),
         "I": (f"I = G(Hybrid) - G({b})", "difference of differences in AUROC (0-1)",
               "(M7 - M4) Hybrid minus (M7 - M4) BCE column", "A + P + V0 + Vt minus A + P"),
         "D4": (f"Delta4 = AUROC(M4, Hybrid) - AUROC(M4, {b})", "difference in AUROC (0-1)",
                "M4 Hybrid minus M4 BCE column", INPUTS["M4"]),
         "D7": (f"Delta7 = AUROC(M7, Hybrid) - AUROC(M7, {b})", "difference in AUROC (0-1)",
                "M7 Hybrid minus M7 BCE column", INPUTS["M7"])}[q]
    return (f"{t[0]}, {LAB_NAME[lab]}, aggregation {agg} ({VD.AGG_DEF[agg]})",) + t[1:]


# ----------------------------------------------------------------------------------------------------------------
def cmd_aggregate(a):
    t0 = time.time()
    out = out_root(a)
    sub = out / "aggregation"
    sub.mkdir(parents=True, exist_ok=True)
    repo = Path(os.environ["COMP_REPO"])
    from comp import v3
    ctx = VD.pair_context()
    P, d = ctx["P"], ctx["d"]
    md = e1_models(a)
    R = {"true": VD.replicate_estimates(md, "true", bce="stored", return_scores=True),
         "perm": VD.replicate_estimates(md, "perm", return_scores=True),
         "bern": VD.replicate_estimates(md, "bern", return_scores=True)}

    # ---------------------------------------------------------------- step 1: reproduction
    checks = dict(status=STATUS, n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks,
                  pairs_815_151_10=bool(len(P) == 815 and P.n_cells == 151 and P.n_tasks == 10))
    tab = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "e1" / "table_e1.csv",
                      float_precision="round_trip").set_index("id")
    rep, worst = {}, 0.0
    for (lab, q), tid in E1_ID.items():
        e = R[lab]["estimates"]["max"][q]
        o = tab.loc[tid]
        dd = max(abs(e["value"] - o.value), abs(e["lo95"] - o.lo95), abs(e["hi95"] - o.hi95))
        worst = max(worst, dd)
        rep[tid] = dict(value=e["value"], lo95=e["lo95"], hi95=e["hi95"], table_value=float(o.value),
                        table_lo95=float(o.lo95), table_hi95=float(o.hi95), max_abs_diff=dd)
    checks["table_e1_rows"] = rep
    checks["table_e1_n_rows"] = len(rep)
    checks["table_e1_max_abs_diff"] = worst
    checks["table_e1_reproduced_le_1e-12"] = bool(worst <= 1e-12)
    # comp.v3.oof from the stored models' per-call files
    v3c = {}
    for g in VD.GROUPS:
        mine = VD.agg_max(R["true"]["percall"][("bce", g)])
        ref = v3.oof(g, VD.C)
        v3c[g] = dict(exact=bool(np.array_equal(mine, ref)), max_abs_diff=float(np.max(np.abs(mine - ref))))
    checks["v3_oof_from_stored_percall"] = v3c
    checks["v3_oof_exact"] = all(v["exact"] for v in v3c.values())
    # E1 OOF scores (oof_scores.csv.gz of the E1 evaluation)
    oof = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "e1" / "oof_scores.csv.gz",
                      float_precision="round_trip")
    e1c = {}
    for lab, arms in (("true", ("hybrid",)), ("perm", ("hybrid", "bce0")), ("bern", ("hybrid", "bce0"))):
        for arm in arms:
            col = "hyb" if arm == "hybrid" else "bce"
            for g in VD.GROUPS:
                mine = VD.agg_max(R[lab]["percall"][(col, g)])
                ref = np.stack([oof[f"{arm}.{lab}.{g}.s{s}"].to_numpy() for s in VD.SEEDS])
                e1c[f"{arm}.{lab}.{g}"] = bool(np.array_equal(mine, ref))
    checks["e1_oof_scores_exact"] = e1c
    checks["e1_oof_all_exact"] = all(e1c.values())
    # 25 valid calls for both members of all pairs
    vc = {}
    for lab in R:
        vc.update(R[lab]["valid_calls"])
    checks["valid_calls"] = vc
    checks["all_pair_members_25_valid_calls"] = all(v["L_ge_25"] and v["n_calls_ge_25"] and v["percall_all_finite"]
                                                    for v in vc.values())
    # conditions (a)-(d) under max against readings.json
    rd = json.loads((repo / "audit" / "results" / "final_1223_v4" / "e1" / "readings.json").read_text())["conditions"]
    cm = R["perm"]["conditions"]["max"]
    pairs_c = {"a_M4_lo_not_above_0.5": "a_M4_lo_not_above_0.5", "a_M7_lo_not_above_0.5": "a_M7_lo_not_above_0.5",
               "a": "a", "b_G_hybrid_contains_0": "b_G_hybrid_perm_contains_0", "c_I_contains_0": "c_I_perm_contains_0",
               "d_M4_hyb_minus_bce_contains_0": "d_M4_hyb_minus_bce0_perm_contains_0",
               "d_M7_hyb_minus_bce_contains_0": "d_M7_hyb_minus_bce0_perm_contains_0"}
    checks["conditions_max_equal_readings"] = all(cm[k] == rd[v] for k, v in pairs_c.items())
    # selection equal to E1 selected.csv
    sel_e1 = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "e1" / "selected.csv")
    se = {(r.arm, r.labels, r.group, r.fold, r.seed): r.cfg for r in sel_e1.itertuples()}
    mism = [s["id"] for lab in ("true", "perm", "bern") for s in R[lab]["selected"]
            if s["arm"] != "stored" and se.get((s["arm"], s["labels"], s["group"], s["fold"], s["seed"])) != s["cfg"]]
    st_cfg = {g: v3.config(g, VD.C) for g in VD.GROUPS}
    mism += [s["id"] for s in R["true"]["selected"] if s["arm"] == "stored"
             and st_cfg[s["group"]][s["fold"], s["seed"]] != s["cfg"]]
    checks["selection_equal_to_e1_and_v3"] = not mism
    checks["selection_mismatches"] = mism
    passed = (checks["pairs_815_151_10"] and checks["table_e1_reproduced_le_1e-12"] and checks["v3_oof_exact"]
              and checks["e1_oof_all_exact"] and checks["all_pair_members_25_valid_calls"]
              and checks["conditions_max_equal_readings"] and checks["selection_equal_to_e1_and_v3"])
    checks["reproduction_passed"] = bool(passed)
    (sub / "checks.json").write_text(VD.dumps(checks))
    print(json.dumps({k: v for k, v in checks.items() if not isinstance(v, dict)}, indent=1, default=str))
    if not passed:
        sys.exit("reproduction failed: see aggregation/checks.json; no new number written")

    # ---------------------------------------------------------------- step 2: aggregation.csv
    main_cols = pd.read_csv(repo / "audit" / "results" / "final_1223_v4" / "e1" / "table_e1.csv", nrows=1).columns
    rows, det = [], []
    for lab in ("true", "perm", "bern"):
        for agg in VD.AGGS:
            for q in VD.QUANTITIES:
                e = R[lab]["estimates"][agg][q]
                quantity, unit, monitors, inputs = quantity_text(lab, agg, q)
                arm_b = "stored" if lab == "true" else "bce0"
                note = NOTE
                if lab == "bern":
                    note += "; Bernoulli labels listed only"
                if lab == "true" and q in NOT_JUDGED_TRUE and agg == "max":
                    note += "; V4 reading of this quantity: not judged"
                elif lab == "true" and q in NOT_JUDGED_TRUE:
                    note += "; the V4 quantity (max) is not judged"
                rows.append(dict(id=qid(lab, agg, q), block=f"V4 diagnostics A: aggregation {agg}, {lab} labels",
                                 quantity=quantity, unit=unit, policy="SmolVLA (LIBERO-10)", monitors=monitors,
                                 inputs=inputs, cutoff_calls=VD.C, cutoff_env_steps=10 * VD.C,
                                 pairing_or_population=POP, scoring=f"{agg}: {VD.AGG_DEF[agg]} of the per-call sigmoid",
                                 fold_use=FOLD_USE, n_pairs=len(P), n_scenes=P.n_cells, n_tasks=P.n_tasks,
                                 value=e["value"], lo95=e["lo95"], hi95=e["hi95"],
                                 value_pts=round(100 * e["value"], 1), lo_pts=round(100 * e["lo95"], 1),
                                 hi_pts=round(100 * e["hi95"], 1), interval=INTERVAL, status=STATUS, reading="",
                                 source_file="audit/results/final_1223_v4/diagnostics/aggregation/by_pair.csv.gz",
                                 source_selector=f"columns {agg}.<arm>.{lab}.<group>.s0..s2 (arms hybrid, {arm_b})",
                                 note=note, seed0=e["seeds"][0], seed1=e["seeds"][1], seed2=e["seeds"][2]))
                det.append(dict(id=qid(lab, agg, q), labels=lab, aggregation=agg, quantity=q, value=e["value"],
                                lo95=e["lo95"], hi95=e["hi95"], boot_se=e["boot_se"],
                                **{f"seed{i}": x for i, x in enumerate(e["seeds"])},
                                **{f"fold{i}": x for i, x in enumerate(e["folds"])}))
    tdf = pd.DataFrame(rows)
    tdf = tdf[list(main_cols) + ["seed0", "seed1", "seed2"]]
    assert tdf.id.is_unique and tdf.id.str.startswith("VD-AGG-").all()
    tdf.to_csv(out / "aggregation.csv", index=False, float_format="%.17g")
    pd.DataFrame(det).to_csv(sub / "estimates_detail.csv", index=False, float_format="%.17g")
    (sub / "conditions.json").write_text(VD.dumps({lab: R[lab]["conditions"] for lab in R}))
    srows = []
    for lab in R:
        for s in R[lab]["selected"]:
            s2 = dict(s)
            s2.update({f"val_bce_{k}": v for k, v in s2.pop("val_bce_grid").items()})
            srows.append(s2)
    pd.DataFrame(srows).drop_duplicates("id").to_csv(sub / "selected.csv", index=False, float_format="%.17g")
    # by_pair
    bcols = {}
    for lab in R:
        for agg in VD.AGGS:
            for (col, g), V in R[lab]["pair_values"][agg].items():
                arm = "hybrid" if col == "hyb" else ("stored" if lab == "true" else "bce0")
                for i, s in enumerate(VD.SEEDS):
                    bcols[f"{agg}.{arm}.{lab}.{g}.s{s}"] = V[i]
    bp = pd.DataFrame(dict(pair_index=np.arange(len(P)), pair_id=[CP.pair_id(f, s) for f, s in zip(P.f_key, P.s_key)],
                           scene=P.gi, task=P.task, test_fold=ctx["pair_fold"], f_row=ctx["f_rows"],
                           s_row=ctx["s_rows"], **bcols))
    bp.to_csv(sub / "by_pair.csv.gz", index=False)

    # ---------------------------------------------------------------- step 3: variation
    vrows = []
    for lab in R:
        for (col, g), pc in R[lab]["percall"].items():
            arm = "hybrid" if col == "hyb" else ("stored" if lab == "true" else "bce0")
            rr, paired = VD.variation_rows(pc, ctx)
            for r in rr + [paired]:
                vrows.append(dict(arm=arm, labels=lab, group=g, **r))
    vdf = pd.DataFrame(vrows)
    vdf.to_csv(sub / "variation.csv", index=False, float_format="%.17g")

    # ---------------------------------------------------------------- manifest
    inputs = {}
    for lab in R:
        for s in R[lab]["selected"]:
            p = (VD.stored_models_dir() if s["arm"] == "stored" else md) / f"{s['id']}.npz"
            rel = ("rq3/runs/main/models/" if s["arm"] == "stored" else "v4/e1/models/") + p.name
            inputs[rel] = sha256(p)
    for g in VD.GROUPS:
        inputs[f"rq3/scores/main/lstm-{g}-c25.npz"] = sha256(v3.score_path(g, VD.C))
    inputs["rq3/dataset.npz"] = sha256(RD.default_root() / "dataset.npz")
    for f in ("table_e1.csv", "oof_scores.csv.gz", "readings.json", "selected.csv"):
        inputs[f"audit/results/final_1223_v4/e1/{f}"] = sha256(repo / "audit" / "results" / "final_1223_v4" / "e1" / f)
    man = dict(item="V4 diagnostics A: score aggregation on the existing E1 models", status=STATUS,
               spec="docs/plan/PLAN_1223_V4_DIAG.md section 3", commit=git_head(repo),
               program="complementarity/scripts/v4_diag_aggregation.py aggregate; module comp/v4_diag.py",
               settings=dict(c=VD.C, tol=VD.TOL, aggregations=VD.AGG_DEF, n_boot=CP.N_BOOT, boot_seed=CP.BOOT_SEED,
                             boot_scheme="init", bce_column={"true": "stored main-run models",
                                                             "perm": "bce0 (lambda = 0)", "bern": "bce0 (lambda = 0)"},
                             variation="unique episodes of the failure ends / success ends of the 815 pairs; per "
                                       "seed, then mean of the 3 seeds; sd with ddof 0 over the 25 calls; peak = "
                                       "first call reaching the maximum; paired share: ties (exact) count 0.5"),
               n_inputs=len(inputs), inputs=inputs,
               files=sorted([str(p.relative_to(out)) for p in sub.iterdir() if not p.name.startswith(".")]
                            + ["aggregation.csv"]),
               eval_seconds=round(time.time() - t0, 1))
    (sub / "manifest.json").write_text(json.dumps(man, indent=1))
    show = tdf[["id", "value_pts", "lo_pts", "hi_pts", "seed0", "seed1", "seed2"]]
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(show.to_string())
        print(vdf.to_string())


# ----------------------------------------------------------------------------------------------------------------
REINFER = [("hybrid", "perm", "M7"), ("bce0", "perm", "M7"), ("hybrid", "perm", "M4"), ("hybrid", "true", "M7")]
REINFER_FS = [(0, 0), (3, 2)]


def cmd_reinfer(a):
    import torch
    from comp.rq3_models import MonitorLSTM
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set: export the GPU picked by tools/gpu_status.sh")
    RT.setup_torch(1)
    out = out_root(a) / "aggregation"
    out.mkdir(parents=True, exist_ok=True)
    md = e1_models(a)
    repo = Path(os.environ["COMP_REPO"])
    d = RD.load_dataset(RD.default_root() / "dataset.npz", RD.vis_path("dinov3_vitb16"), mmap_vis=False)
    dd = RT.DevData(d, "cuda", True)
    allidx = np.arange(d.N)
    res = dict(status=STATUS, commit=git_head(repo), gpu=torch.cuda.get_device_name(0),
               cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"), torch=torch.__version__, models={})
    ok = True
    for arm, lab, g in REINFER:
        for f, s in REINFER_FS:
            sel = VD.select(md, arm, lab, g, f, s)
            ck = torch.load(md / f"{sel['id']}.pt", map_location="cpu", weights_only=False)
            m = MonitorLSTM(ck["dims"], ck["n_tasks"]).to("cuda")
            m.load_state_dict(ck["state_dict"])
            pc = RT.score_lstm(m, dd, g, allidx, VD.C).astype(np.float32)
            with np.load(md / f"{sel['id']}.npz", allow_pickle=False) as z:
                ref = z["percall"]
                meta = json.loads(str(z["meta"]))
            same = bool(np.array_equal(pc, ref, equal_nan=True))
            dif = np.abs(pc.astype(np.float64) - ref.astype(np.float64))
            r = dict(cfg=sel["cfg"], bitwise_equal=same, nan_pattern_equal=bool(np.array_equal(np.isnan(pc),
                                                                                                np.isnan(ref))),
                     max_abs_diff=float(np.nanmax(dif)) if np.isfinite(dif).any() else 0.0,
                     n_episodes=int(len(pc)), gpu_of_fit=meta.get("host_gpu"), pt_sha256=sha256(md / f"{sel['id']}.pt"),
                     npz_sha256=sha256(md / f"{sel['id']}.npz"))
            res["models"][sel["id"]] = r
            ok &= same
            print(sel["id"], r["bitwise_equal"], r["max_abs_diff"], flush=True)
            del m
    res["n_models"] = len(res["models"])
    res["all_bitwise_equal"] = bool(ok)
    (out / "reinfer_check.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "models"}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["aggregate", "reinfer"])
    ap.add_argument("--e1", default=None, help="default $COMP_WORK/v4/e1 (read only)")
    ap.add_argument("--out", default=None, help="default $COMP_WORK/out/final_1223_v4/diagnostics")
    a = ap.parse_args()
    {"aggregate": cmd_aggregate, "reinfer": cmd_reinfer}[a.cmd](a)


if __name__ == "__main__":
    main()
