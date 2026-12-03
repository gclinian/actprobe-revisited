"""[exp-Audit6] Level-2 table: own value (scratch/audit6/l2.json, mean and MC sd of the interval ends over 10 independent
2,000-draw bootstraps) vs the rebuilt result file vs the text -> scratch/audit6/l2_table.md. z = (file end - own mean) / own sd."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json
from pathlib import Path

import pandas as pd

RUN = Path(_AUDIT_ROOT)
L2 = json.load(open(RUN / "scratch/audit6/l2.json"))
R = RUN / "results"


def row(csvf, flt, col, scale=1.0):
    d = pd.read_csv(R / csvf, dtype={"level": str, "scope": str})
    for k, val in flt.items():
        d = d[d[k].astype(str) == val]
    assert len(d) == 1, (csvf, flt, len(d))
    r = d.iloc[0]
    out = [scale * float(r[col])]
    for suf in ("_init_lo", "_init_hi", "_task_lo", "_task_hi"):
        out.append(scale * float(r[col + suf]) if (col + suf) in r.index and pd.notna(r[col + suf]) else None)
    return out


# (label, own key, own scale, file, filter, column, file scale, text)
SPEC = [
    ("Q27 (a) within displaced scene", "Q27a_within_displaced", 1, "perturb_rep/D1_within.csv", {"scope": "pooled"}, "icc_displaced", 1, "0.490 [0.413, 0.558] [0.406, 0.593]"),
    ("Q27 original, same seeds", "Q27a_original_same_seeds", 1, "perturb_rep/D1_within.csv", {"scope": "pooled"}, "icc_original_same_seeds", 1, "0.448 [0.369, 0.510]"),
    ("Q27 original, all exact", "Q27a_original_all_exact", 1, "perturb_rep/D1_within.csv", {"scope": "pooled"}, "icc_original_exact", 1, "0.479 [0.414, 0.529]"),
    ("Q27 displaced - original exact", "Q27a_displaced_minus_original_exact", 1, "perturb_rep/D1_within.csv", {"scope": "pooled"}, "diff_displaced_minus_original_exact", 1, "+0.011 [-0.079, +0.095] [-0.026, +0.057]"),
    ("Q27 displaced - original same seeds", "Q27a_displaced_minus_original_same_seeds", 1, "perturb_rep/D1_within.csv", {"scope": "pooled"}, "diff_displaced_minus_original_same_seeds", 1, "(not in text)"),
    ("Q27 (b) cross, different seed (with seed 1)", "Q27b_cross_diff_seed_with_seed1", 1, "perturb_rep/D2_cross.csv", {"scope": "pooled"}, "icc_cross_diff_seed", 1, "0.246 [0.175, 0.305] [0.216, 0.279]"),
    ("Q27 cross, same seed", "Q27b_cross_same_seed_with_seed1", 1, "perturb_rep/D2_cross.csv", {"scope": "pooled"}, "icc_cross_same_seed", 1, "0.257 [0.176, 0.322]"),
    ("Q27 latent correlation", "Q27b_latent_with_seed1", 1, "perturb_rep/D3_latent.csv", {"scope": "pooled", "variant": "original all exact"}, "rho", 1, "0.507 [0.380, 0.618] [0.461, 0.563]"),
    ("S3 other-noise corr. 0 mm", "S3_cross_0um", 1, "perturb/S3_different_noise.csv", {"level": "0", "group": "pooled"}, "icc_cross", 1, "0.46"),
    ("S3 0.1 mm", "S3_cross_100um", 1, "perturb/S3_different_noise.csv", {"level": "100", "group": "pooled"}, "icc_cross", 1, "0.44"),
    ("S3 1 mm", "S3_cross_1000um", 1, "perturb/S3_different_noise.csv", {"level": "1000", "group": "pooled"}, "icc_cross", 1, "0.35"),
    ("S3 3 mm", "S3_cross_3000um", 1, "perturb/S3_different_noise.csv", {"level": "3000", "group": "pooled"}, "icc_cross", 1, "0.21"),
    ("S3 10 mm", "S3_cross_10000um", 1, "perturb/S3_different_noise.csv", {"level": "10000", "group": "pooled"}, "icc_cross", 1, "0.17"),
    ("S2 same-noise flips 0.1 mm, %", "S2_flips_vs_level0_100um", 1, "perturb/S2_same_noise.csv", {"level_um": "100"}, "dis_vs_level0", 100, "15.8 [12.8, 18.8]"),
    ("S2 fresh noise (level 0 vs s2-5), %", "S2_fresh_noise_level0_vs_s2_5", 1, "perturb/S2_same_noise.csv", {"level_um": "100"}, "fresh_noise_level0_vs_s2_5", 100, "18.7"),
    ("N1 failure noisy, %", "N1_fail_noisy", 1, "sensor/N1_failure_rate.csv", {"scope": "pooled"}, "fail_noisy", 100, "30.9 [28.0, 33.7]"),
    ("N1 failure clean matched, %", "N1_fail_clean_matched", 1, "sensor/N1_failure_rate.csv", {"scope": "pooled"}, "fail_clean_matched", 100, "31.1 (pre-rebuild)"),
    ("N1 noisy - clean matched, points", "N1_noisy_minus_clean_matched", 1, "sensor/N1_failure_rate.csv", {"scope": "pooled"}, "diff_noisy_minus_clean_matched", 100, "-0.2 [-2.3, +1.9] (pre-rebuild)"),
    ("N2 same-seed flips, %", "N2_disagree_same_seed", 1, "sensor/N2_same_noise.csv", {"scope": "pooled"}, "disagree", 100, "16.9 [14.7, 19.2]"),
    ("N2 fresh noise same scenes, %", "N2_fresh_noise_same_scenes", 1, "sensor/N2_same_noise.csv", {"scope": "pooled"}, "fresh_noise_same_scenes", 100, "18.4 (pre-rebuild)"),
    ("N2 flips - fresh, points", "N2_disagree_minus_fresh", 1, "sensor/N2_same_noise.csv", {"scope": "pooled"}, "disagree_minus_fresh", 100, "-1.6 [-3.4, +0.2]"),
    ("N3 within noisy", "N3_icc_noisy", 1, "sensor/N3_icc.csv", {"scope": "pooled"}, "icc_noisy", 1, "0.452 [0.378, 0.516]"),
    ("N3 noisy - clean matched", "N3_noisy_minus_clean_matched", 1, "sensor/N3_icc.csv", {"scope": "pooled"}, "diff_noisy_minus_clean_matched", 1, "+0.004 [-0.069, +0.082] (pre-rebuild)"),
    ("N3 noisy - clean exact", "N3_noisy_minus_clean_exact", 1, "sensor/N3_icc.csv", {"scope": "pooled"}, "diff_noisy_minus_clean_exact", 1, "-0.028 [-0.092, +0.036]"),
    ("N4 noisy x clean, same seed", "N4_same_noise", 1, "sensor/N4_cross.csv", {"scope": "pooled"}, "icc_same_noise", 1, "0.522 [0.453, 0.577]"),
    ("N4 noisy x clean, other seeds", "N4_other_noise", 1, "sensor/N4_cross.csv", {"scope": "pooled"}, "icc_other_noise", 1, "0.460 [0.400, 0.510] (pre-rebuild)"),
    ("N4 other - clean among", "N4_other_minus_clean_among", 1, "sensor/N4_cross.csv", {"scope": "pooled"}, "icc_other_minus_among", 1, "-0.020 [-0.054, +0.013] (pre-rebuild)"),
    ("G4 pi0.5 within-scene ICC", "G4_icc_pi05", 1, "rep_pi05_s012/campaign_A1_icc.csv", {"task": "pooled"}, "icc_pair", 1, "0.245 [0.136, 0.339]"),
    ("B8 re-plan 5 - 10 failure, points", "B8_replan5_minus_10_fail", 1, "replan/S1_failure_rate.csv", {"scope": "pooled"}, "diff_r5_minus_r10_matched", 100, "+1.7"),
    ("B8 re-plan 5 ICC", "B8_icc_replan5", 1, "replan/S2_icc.csv", {"scope": "pooled"}, "icc_r5", 1, "0.47"),
]
lines = ["| quantity | own point | own [init] (MC sd) | own [task] | file | z init lo / hi | z task lo / hi | text |",
         "|---|---|---|---|---|---|---|---|"]
zmax = 0
for lab, k, s, f, flt, col, fs, text in SPEC:
    o = L2[k]
    if f.endswith("A1_icc.csv"):
        d = pd.read_csv(R / f)
        r = d[d.task == "pooled"].iloc[0]
        fv = [float(r.icc_pair), float(r.icc_pair_init_lo), float(r.icc_pair_init_hi), float(r.icc_pair_task_lo), float(r.icc_pair_task_hi)]
    elif f.endswith("D3_latent.csv"):
        d = pd.read_csv(R / f)
        r = d[(d.scope == "pooled") & (d.variant == "original all exact")].iloc[0]
        fv = [float(r.rho), float(r.rho_init_lo), float(r.rho_init_hi), float(r.rho_task_lo), float(r.rho_task_hi)]
    else:
        fv = row(f, flt, col, fs)
    zs = []
    for j, (lo_hi, sd_key, mean_key) in enumerate(((1, "init_sd", "init"), (2, "init_sd", "init"), (3, "task_sd", "task"), (4, "task_sd", "task"))):
        if fv[lo_hi] is None or sd_key not in o:
            zs.append(None)
            continue
        sd = o[sd_key][(lo_hi - 1) % 2]
        zs.append((fv[lo_hi] - o[mean_key][(lo_hi - 1) % 2]) / sd if sd > 0 else 0.0)
    zmax = max([zmax] + [abs(z) for z in zs if z is not None])
    fmt = (lambda x: f"{x:.3f}") if abs(fv[0]) < 2 else (lambda x: f"{x:.2f}")
    fs_ = fmt(fv[0]) + (f" [{fmt(fv[1])}, {fmt(fv[2])}]" if fv[1] is not None else "") + (f" [{fmt(fv[3])}, {fmt(fv[4])}]" if fv[3] is not None else "")
    zt = lambda a, b: "/".join("-" if z is None else f"{z:+.1f}" for z in (a, b))
    lines.append(f"| {lab} | {fmt(o['point'])} (|diff| {abs(o['point'] - fv[0]):.1e}) | [{fmt(o['init'][0])}, {fmt(o['init'][1])}] ({o['init_sd'][0]:.4f}, {o['init_sd'][1]:.4f}) | "
                 f"[{fmt(o['task'][0])}, {fmt(o['task'][1])}] | {fs_} | {zt(zs[0], zs[1])} | {zt(zs[2], zs[3])} | {text} |")
lines.append(f"\nmax |z| over all interval ends: {zmax:.2f}")
(RUN / "scratch/audit6/l2_table.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
