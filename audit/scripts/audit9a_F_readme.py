"""[exp-Audit9a] fork F: values behind the 20 sampled README caption passages (seed 20261121), read from the
plotted-values csv (paper/figures/data) AND the rebuilt result files (results/). Read-only; prints and writes
scratch/audit9a/F_readme_vals.txt."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import csv
import random
import numpy as np
import pandas as pd

ROOT = _AUDIT_ROOT
D = f"{ROOT}/paper/figures/data"
Rz = f"{ROOT}/results"
out = []
P = lambda *a: out.append(" ".join(str(x) for x in a))  # noqa: E731

rows = list(csv.reader(open(f"{ROOT}/scratch/figg/readme_changes.tsv"), delimiter="\t"))[1:]
samp = sorted(random.Random(20261121).sample(range(len(rows)), 20))
P("sample (0-based data-row index):", samp, "-> 1-based rows", [i + 1 for i in samp])

f = lambda n: pd.read_csv(f"{D}/{n}_values.csv")  # noqa: E731

# row 1: fig 8 'other' count
ft = pd.read_csv(f"{Rz}/own/failure_types_t6_band_clock_reference.csv")
P("#1 fig8 types for stac_single:", ft[ft.detector == "stac_single"][["type", "n_fail"]].values.tolist())
f8 = f("fig8_alarm_timing_by_type")
P("#1 fig8 csv n_fail_clock:", f8[["type", "n_fail_clock"]].values.tolist(),
  "ALL - listed types =", int(f8[f8.type == "ALL_FAILURES"].n_fail_clock.iloc[0] - f8[f8.type != "ALL_FAILURES"].n_fail_clock.sum()))

# rows 5, 6: fig 11 pair counts, csv and metrics_summary
f11 = f("fig11_own_levels")
P("#5/#6 fig11 csv n_pairs_paper/run:", f11.groupby("protocol")[["n_pairs_paper", "n_pairs_run"]].agg(lambda s: sorted(set(s.dropna()))).to_dict())
ms = pd.read_csv(f"{Rz}/own/audit/metrics_summary.csv")
for prot in ["seen", "unseen"]:
    m = ms[(ms.benchmark == "all40") & (ms.protocol == prot) & (ms.window == "q025") & (ms.detector == "stac_single")]
    P(f"#5/#6 metrics_summary all40 {prot} q025 stac_single:", m[["subset", "pooling", "n_pairs", "n_within_pairs"]].drop_duplicates().values.tolist())

# row 11: fig 13 horizontal refs: results/own/audit/summary.md libero_10 / seen
s = open(f"{Rz}/own/audit/summary.md").read()
i = s.find("libero_10 / seen")
blk = s[i:i + 6000]
for line in blk.split("\n"):
    if line.startswith("|") and ("stac_single" in line or "hs0_logreg" in line or "detector" in line.lower()):
        P("#11 summary.md libero_10/seen:", line[:300])
m = ms[(ms.benchmark == "libero_10") & (ms.protocol == "seen") & (ms.detector.isin(["stac_single", "hs0_logreg"]))
       & (ms.window.isin(["q025", "first_call", "first"]))]
P("#11 metrics_summary libero_10 seen:", m[["detector", "window", "subset", "pooling", "mean", "value"]].values.tolist()[:20])

# row 12: fig 13 panel c
a3 = pd.read_csv(f"{Rz}/rep/A3_fixture_shift.csv")
P("#12 A3_fixture_shift:", a3[a3.subset == "all"][["group", "D1", "DE", "d", "d_init_lo", "d_init_hi"]].values.tolist())
f13 = f("fig13_replicates")
P("#12 fig13 csv panel c:", f13[f13.panel == "c"][["series", "group", "value", "lo", "hi"]].values.tolist())

# rows 13, 18: fig 14 (A4_matched_pairs, E, ALL)
a4 = pd.read_csv(f"{Rz}/rep/A4_matched_pairs.csv")
m = a4[(a4.detector == "stac_single") & (a4.pairs == "E") & (a4.fail_type == "ALL")]
P("#13 A4 stac E ALL:", (m[["window", "n_pairs", "n_inits", "share", "init_lo", "init_hi"]].assign(
    share=lambda x: 100 * x.share, init_lo=lambda x: 100 * x.init_lo, init_hi=lambda x: 100 * x.init_hi)).round(4).values.tolist())
f14 = f("fig14_matched_pairs")
b = f14[f14.panel == "b"]
pre = b[(b.x >= -50) & (b.x <= -10)]
P("#18 fig14 panel b d in [-50,-10]: min", pre.value.min(), "max", pre.value.max(), "by series", pre.groupby("series").value.agg(["min", "max"]).to_dict())
ev = pd.read_csv(f"{Rz}/rep/A4_event_aligned.csv")
P("#18 A4_event_aligned columns:", list(ev.columns))
evm = ev[(ev.fail_type == "ALL") & (ev.pairs == "E")] if "pairs" in ev.columns else ev[ev.fail_type == "ALL"]
mm_ = evm[(evm.offset >= -50) & (evm.offset <= -10)]
P("#18 A4_event_aligned ALL E d in [-50,-10]: min", round(100 * mm_.share.min(), 3), "max", round(100 * mm_.share.max(), 3), "n_pairs at -50/0/+50:", evm[evm.offset.isin([-50, 0, 50])][["series", "offset", "n_pairs", "n_pairs_with_event"]].values.tolist())

# row 20: fig 15
f15 = f("fig15_levels_schematic")
P("#20 fig15 csv:", f15[["key", "value"]].values.tolist())

# rows 22, 23, 24: fig 16 panel a / b
f16 = f("fig16_rep_decision")
pa = f16[f16.panel == "a"]
P("#22/#23 fig16 panel a:", pa[["rule", "label", "budget", "x_succ_lost_pct", "y_fail_time_saved_pct"]].round(3).values.tolist())
mn = pd.read_csv(f"{Rz}/rep_decision/main.csv")
mm = mn[mn["mode"] == "perfold"]
P("#22/#23 main.csv perfold (rule,budget,saved,lost):", mm[["rule", "budget"]].assign(
    saved=100 * mm.eval_saved, lost=100 * mm.eval_lost).round(3).values.tolist())
pb = f16[f16.panel == "b"]
P("#24 fig16 panel b:", pb[["label", "history_k", "x_succ_lost_pct", "y_fail_time_saved_pct", "value_pct", "n_eps", "fail_rate_pct"]].round(3).values.tolist())
bk = pd.read_csv(f"{Rz}/rep_decision/by_k.csv")
bkm = bk[(bk.rule == "R1") & (bk.budget == 0.1) & (bk["mode"] == "perfold") & (bk.group == "k")]
P("#24 by_k R1 0.1 perfold:", bkm[["value", "n_eps", "fail_saved", "succ_lost"]].round(4).values.tolist())

# row 25: C2 counts
c2 = pd.read_csv(f"{Rz}/review_controls/C2_all_five_attempts.csv")
P("#25 C2 columns:", list(c2.columns)[:30])
P("#25 C2 head:", c2.head(3).values.tolist())
sm = open(f"{Rz}/review_controls/summary.md").read()
j = sm.find("C2")
for line in sm[j:j + 4000].split("\n"):
    if any(w in line for w in ["1710", "1,710", "790", "attempts", "successes"]):
        P("#25 review_controls summary C2:", line[:250])

# row 27: C1 gate, 0.1 mm
c1 = pd.read_csv(f"{Rz}/review_controls/C1_gate.csv")
m = c1[(c1.history == "H2 (seeds 2, 3)") & (c1.rule == ">= 2 of 2 failed")]
P("#27 C1 H2 >=2of2:", m[["decision", "fail_avoided_count", "succ_refused"]].assign(
    fail_avoided_count=lambda x: 100 * x.fail_avoided_count, succ_refused=lambda x: 100 * x.succ_refused).round(3).values.tolist())
pd16 = f16[f16.panel == "d"]
P("#27 fig16 panel d:", pd16[["label", "value_pct", "lo", "hi", "taskonly_pct"]].round(3).values.tolist())

# rows 30, 31, 34: fig 17 / pre_curve points
pc = pd.read_csv(f"{Rz}/pre_curve/points.csv")
for cv in ["N", "R"]:
    for mdl in ["M3plan", "M3+plan", "M2"]:
        g = pc[(pc.curve == cv) & (pc.model == mdl)]
        if len(g):
            P(f"#30/#31 pre_curve {cv} {mdl}:", g[["x", "auroc", "n_draws"]].round(3).values.tolist())
P("#30 pre_curve models:", sorted(pc.model.unique()), "curves", sorted(pc.curve.unique()))
f17 = f("fig17_pre_curve")
P("#34 fig17 ref rows:", f17[f17.panel.astype(str).str.contains("ref")][["panel", "x_label", "model", "auroc_pct", "source"]].values.tolist())
P("#30/#31 fig17 model rows:", f17[f17.model.isin(["M3+plan", "M2", "M3plan"])][["panel", "x_label", "model", "auroc_pct"]].round(2).values.tolist())

# rows 38, 39: fig 20 / rep_decomp
dc = pd.read_csv(f"{Rz}/rep_decomp/decomp_smolvla.csv")
P("#38/#39 decomp detectors/stats:", sorted(set(zip(dc.detector, dc.stat)))[:40])
f20 = f("fig20_decomp")
P("#39 fig20 csv detectors/stats:", sorted(set(zip(f20.detector, f20.stat, f20.pairing))))
for q in [0.25, 0.5]:
    g = f20[f20.q == q]
    for det, st, pr in sorted(set(zip(g.detector, g.stat, g.pairing))):
        h = g[(g.detector == det) & (g.stat == st) & (g.pairing == pr)].set_index("contrast").auroc_x100
        if "a" in h and "b" in h:
            P(f"#39 q={q} {det} {st} {pr}: (b)-(a) {h['b'] - h['a']:+.3f}  (e)-(d) {h.get('e', np.nan) - h.get('d', np.nan):+.3f}  a={h['a']:.3f}")
rs = open(f"{Rz}/rep_decomp/summary.md").read()
k = rs.find("probes' pair set")
P("#38 rep_decomp summary near \"probes' pair set\":", rs[max(0, k - 300):k + 1500].replace("\n", " || ")[:2200])

# rows 42, 43: fig 21
eb = pd.read_csv(f"{Rz}/own/event_conditioned_B_auroc.csv")
m = eb[(eb.population == "first_failed_grasp_excl_post_grasp") & (eb.pairing == "task")]
P("#42 excl_post_grasp pairs/fail/succ by score,k<=0:", m[m.k <= 0][["score", "k", "pairs", "n_fail", "n_succ"]].drop_duplicates(["score", "pairs", "n_fail", "n_succ"]).values.tolist()[:12])
er = pd.read_csv(f"{Rz}/own/event_conditioned_B_reference.csv")
m = er[(er.population == "first_failed_grasp") & (er.reference.str.startswith("R2")) & (er.k.isin([1, 2, 3]))]
P("#43 R2 k=1..3:", m.groupby("score").auroc_x100.agg(["min", "max"]).round(3).to_dict())
open(f"{ROOT}/scratch/audit9a/F_readme_vals.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
