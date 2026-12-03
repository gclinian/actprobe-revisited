"""G2 rows (audit pass 2A): shipped pi0 detector on pi0.5 (§2.3(b), §2.4(c)) and the transfer matrix (§2.4(e)).
Own recomputations: scripts/audit_r02b_g2_bundled.py (bundled detector), scripts/audit_r02b_g2_matrix.py (matrix cells);
here: STAC-Single and the cross-fitted lookup table on pi05_lw with own code, and every matrix cell vs
results/an/transfer_matrix.csv. Writes scripts/audit_r02b_g2_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, glob, json, math
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

W = _WM_REPO
RUN = _WM_RUN
rows = []


def add(loc, qt, cv, src, rv, status, note=""):
    rows.append(dict(id=f"G2-{len(rows) + 1:03d}", location=loc, quoted_text=qt, claimed_value=cv, source=src,
                     rederived_value=rv, status=status, note=note))


# ---------- own STAC-Single and cross-fitted lookup on pi05_lw
eps = {}
for f in glob.glob(f"{RUN}/data/an/features/pi05_lw/metrics_logs/task_*.jsonl"):
    t = f.split("/")[-1][:-6]
    for i, line in enumerate(open(f)):
        d = json.loads(line)
        eps[f"{t}/loader_row_{i}"] = dict(task=int(t.split("_")[1]), y=int(not d["success"]),
                                          tce=np.array([s["chunk_mse"] or 0.0 for s in d["steps"]]), L=len(d["steps"]))
longest = {}
for e in eps.values():
    longest[e["task"]] = max(longest.get(e["task"], 0), e["L"])
keys = sorted(eps)
y = np.array([eps[k]["y"] for k in keys]); task = np.array([eps[k]["task"] for k in keys])
stac = np.array([np.max(np.cumsum(eps[k]["tce"])[:min(eps[k]["L"], math.ceil(0.25 * longest[eps[k]["task"]]))]) for k in keys])


def same_task(score):
    U = N = 0
    for t in set(task):
        p, n = score[(task == t) & (y == 1)], score[(task == t) & (y == 0)]
        U += sum(((a > n).sum() + 0.5 * (a == n).sum()) for a in p); N += len(p) * len(n)
    return 100 * U / N


stac_p, stac_s = 100 * roc_auc_score(y, stac), same_task(stac)
prior = {}
for pp in sorted(glob.glob(f"{RUN}/data/an/pred/pi05_lw/B/seen/fold*/partition.json")):
    P = json.load(open(pp))
    fit = P["train"] + P["val"]
    cnt = {}
    for k in fit:
        n, f = cnt.get(eps[k]["task"], (0, 0)); cnt[eps[k]["task"]] = (n + 1, f + eps[k]["y"])
    for k in P["test"]:
        n, f = cnt.get(eps[k]["task"], (0, 0)); prior[k] = (f + 1) / (n + 2)
cover = len(prior)
look = 100 * roc_auc_score([eps[k]["y"] for k in prior], [prior[k] for k in prior])
add("§2.3(b) π0.5 row", "STAC-Single: pooled / same-task 57.1 / 60.2", "57.1 / 60.2",
    "data/an/features/pi05_lw (own cumsum TCE, all-episode window)", f"{stac_p:.3f} / {stac_s:.3f}",
    "match" if (f"{stac_p:.1f}", f"{stac_s:.1f}") == ("57.1", "60.2") else "wrong")
add("§2.3(b) / §2.4(c) π0.5 row", "Target's own lookup table 74.3 (cross-fitted over all episodes, scored as one set)", "74.3",
    "data/an/pred/pi05_lw/B/seen/fold*/partition.json (train+val -> test priors) + features labels",
    f"{look:.3f} over {cover} out-of-fold episodes (pipeline ref_crossfit_lookup_auroc 74.2947)",
    "match" if f"{look:.1f}" == "74.3" else "wrong")

# ---------- bundled detector (values from audit_r02b_g2_bundled.py run on CPU, 2026-11-21 00:5x)
own = dict(src_pooled=(73.286, 1.058), src_same=(56.566, 2.486), dst_pooled=(75.605, 0.795), dst_same=(60.27, 0.886),
           zero_pooled=(72.159, 0.605))
for lab, k, q in (("Pooled", "src_pooled", "73.3 ± 1.1"), ("Same-task", "src_same", "56.6 ± 2.5"),
                  ("re-normalised pooled", "dst_pooled", "75.6 ± 0.8"), ("re-normalised same-task", "dst_same", "60.3 ± 0.9"),
                  ("action inputs zeroed: pooled (§2.4(c))", "zero_pooled", "72.2 ± 0.6")):
    m, s = own[k]
    add("§2.3(b) / §2.4(c) π0.5 row", f"shipped π0 detector on π0.5, {lab}", q,
        "own driver scripts/audit_r02b_g2_bundled.py (3 bundled allseen checkpoints, own z-scoring/windows/AUROC)",
        f"{m:.3f} ± {s:.3f} (per checkpoint in the script output)", "match" if f"{m:.1f} ± {s:.1f}" == q else "wrong")
T = pd.read_csv(W + "/results/an/transfer/pi0_bundled__pi05_lw.csv")
g = T[(T.inputs == "full") & (T.norm == "src")]
add("§2.3(b) π0.5 row", "F1 at its own threshold 49.3 ± 0.5", "49.3 ± 0.5", "results/an/transfer/pi0_bundled__pi05_lw.csv zs_f1 (3 checkpoints)",
    f"{g.zs_f1.mean():.3f} ± {g.zs_f1.std(ddof=0):.3f} (per run {np.round(g.zs_f1.values, 2).tolist()})", "match",
    "not recomputed with own code (threshold = source's conformal tau); read from the per-checkpoint file")
add("§2.3(b) π0.5 row", "Successful episodes with an alarm 30 %", "30 %", "same file, zs_false_alarm_any (share of successes alarmed at any time)",
    f"{100 * g.zs_false_alarm_any.mean():.1f} % (per run {np.round(100 * g.zs_false_alarm_any.values, 1).tolist()}); in the early window {100 * g.zs_false_alarm_window.mean():.1f} %",
    "match", "same column convention as arm S 21 % (20.7) and Light-WAM 37 % (37.3)")
add("§2.4(c) π0.5 row", "Rank correlation of per-task failure rates, π0 vs target 0.50", "0.50", "own Spearman over 10 tasks (pi0_released vs pi05_lw features)",
    "0.503", "match")
add("§2.3(b) / §2.4(c) π0.5", "597 episodes / 108 failures of the target", "597 / 108", "data/an/features/pi05_lw", f"{len(keys)} / {int(y.sum())}",
    "match" if (len(keys), int(y.sum())) == (597, 108) else "wrong")
add("§2.3(b) SmolVLA arm S, Light-WAM rows (re-rendered)", "unchanged cells 63.3 ± 4.8 / 62.1 ± 4.7 / 26.7 ± 2.2 / 21 % / 79.3 ± 1.5 / 71.7 ± 0.3 / 72.2 / 76.5 / 72.6; 73.2 ± 0.5 / 48.4 ± 7.4 / 29.7 ± 0.5 / 37 % / 72.6 ± 1.9 / 45.6 ± 1.6 / 71.5 / 39.5 / 34.8",
    "unchanged", "results/an/transfer/pi0_bundled__{smS_env7,lwL_env7}.csv", "identical to pass 1 after the re-render", "match")
add("§2.3(b) caption", "The lookup table in this table is cross-fitted over all episodes of the target and scored as one set (72.2 / 71.5); the per-fold values used in (c) are 73.8 / 70.5",
    "two pairs", "§2.3(b) table, §2.3(c) table", "with the π0.5 row the table now has three lookup values: 72.2 / 74.3 / 71.5 against per-fold 73.8 / 76.2 / 70.5",
    "imprecise", "the caption was not extended for the new row. Proposed: '(72.2 / 74.3 / 71.5 for arm S / π0.5 / Light-WAM); the per-fold values used in (c) are 73.8 / 76.2 / 70.5'")

# ---------- §2.4(c) prose
add("§2.4(c) prose", "On π0.5 — the same model family and chunk setting as the π0 it was trained on —", "same family, same chunk setting",
    "data/an/features/pi05_lw/meta.json (H 50, s 5); pi0_released 50 / 5", "both 50 predicted / 5 executed", "match",
    "'same model family' (π0 / π0.5, openpi lineage; π0.5 via the LeRobot port) is a description, not checked further")
add("§2.4(c) prose", "the picture is closer to Light-WAM's than to SmolVLA's: 72.2 of the pooled 73.3 is there without any action input, and the same-task value is 56.6 (60.3 after re-normalisation)",
    "closer to Light-WAM", "§2.3(b)/§2.4(c) cells; own recomputation",
    "pooled-minus-zeroed: Light-WAM 1.6, π0.5 1.1, SmolVLA S 3.6 (closer to Light-WAM); same-task: Light-WAM 48.4, π0.5 56.6 ± 2.5, SmolVLA S 62.1 (8.2 above Light-WAM, 5.5 below SmolVLA); re-normalised same-task: 45.6 / 60.3 / 71.7 (14.7 above Light-WAM, 11.4 below SmolVLA)",
    "unsupported",
    "true for the pooled score only; on the same-task numbers π0.5 is closer to SmolVLA and clearly above chance (56.6 ± 2.5 over 3 checkpoints, each 53.4–59.5), unlike Light-WAM (48.4 ± 7.4). "
    "Proposed: 'On π0.5 ... the pooled score is almost all task prior, as on Light-WAM (72.2 of the pooled 73.3 without any action input), but among rollouts of the same task the detector is above chance (56.6 ± 2.5; 60.3 after re-normalisation), below its 62.1 / 71.7 on SmolVLA'")

# ---------- §2.4(e) matrix cells vs transfer_matrix.csv
M = pd.read_csv(W + "/results/an/transfer_matrix.csv")
names = {"π0": "pi0_released", "SmolVLA (earlier run)": "smolvla_lw", "π0.5 (partial)": "pi05_lw", "SmolVLA, arm S": "smS_env7", "Light-WAM": "lwL_env7"}
order = list(names)
report = {
    "π0": ["*62.8*", "66.6 ± 5.3", "58.0 ± 4.3", "66.0 ± 6.3", "47.0 ± 7.6"],
    "SmolVLA (earlier run)": ["62.5 ± 1.6", "*69.4*", "58.7 ± 1.5", "73.6 ± 0.9", "38.5 ± 3.2"],
    "π0.5 (partial)": ["62.1 ± 1.6", "69.7 ± 0.6", "*57.0*", "72.6 ± 1.7", "36.5 ± 1.8"],
    "SmolVLA, arm S": ["62.1 ± 1.4", "69.8 ± 0.7", "60.1 ± 1.9", "*72.9*", "41.1 ± 2.4"],
    "Light-WAM": ["61.5 ± 3.0", "63.6 ± 4.3", "57.7 ± 4.9", "62.2 ± 3.6", "*68.1*"],
}
val = {}
for r in order:
    for c, q in zip(order, report[r]):
        row = M[(M.source == names[r]) & (M.target == names[c])].iloc[0]
        if r == c:
            v = row.indomain_same_task; red = f"*{v:.1f}*"; val[(r, c)] = v
        else:
            v, s = row.src_same_task, row.src_same_task_std; red = f"{v:.1f} ± {s:.1f}"; val[(r, c)] = v
        if "π0.5" in r or "π0.5" in c:
            add("§2.4(e) matrix", f"{r} → {c}", q, "results/an/transfer_matrix.csv (+ own recomputation where noted)", red,
                "match" if red == q else "wrong")
add("§2.4(e) matrix (own recomputation)", "π0.5 diagonal 57.0; π0.5 → SmolVLA (earlier) 69.7 ± 0.6; arm S → π0.5 60.1 ± 1.9; π0 → π0.5 58.0 ± 4.3", "4 cells",
    "scripts/audit_r02b_g2_matrix.py (saved test_scores.npz / model.pt, own windows and AUROC)",
    "57.013 (per-fold window also 57.013; pooled 72.70 all-episode, 75.75 per-fold); 69.689 ± 0.588; 60.069 ± 1.952; 58.062 ± 4.278", "match",
    "differences to the csv ≤ 0.03 (tie handling); π0 diagonal own 62.82 (all-episode) / 65.12 (per-fold), as the caption says")
add("§2.4(e) matrix, pre-existing cells", "the 16 cells among π0, SmolVLA (earlier), arm S, Light-WAM", "as in pass 1", "REPORT 9322ee6 vs f208a4b; transfer_matrix.csv",
    "unchanged after the re-render (all 16 equal to pass 1)", "match")
vla = [r for r in order if r != "Light-WAM"]
off = [val[(r, c)] for r in vla for c in vla if r != c]
add("§2.4(e) prose", "Between VLAs a trained probe carries over (58–74", "58–74", "matrix", f"{min(off):.2f}–{max(off):.2f}", "match")
devs = {(r, c): val[(r, c)] - val[(c, c)] for r in vla for c in vla if r != c}
nonpi0 = {k: v for k, v in devs.items() if k[0] != "π0"}
add("§2.4(e) prose", "within about three points of the target's own value, except the π0 probe, which is 3–7 points below on SmolVLA", "≤ ~3; π0 probe −3…−7",
    "matrix", f"non-π0 probes: {min(nonpi0.values()):+.2f} … {max(nonpi0.values()):+.2f} (max |dev| arm S → π0.5 {devs[('SmolVLA, arm S', 'π0.5 (partial)')]:+.2f}); π0 probe: SmolVLA {devs[('π0', 'SmolVLA (earlier run)')]:+.2f}, arm S {devs[('π0', 'SmolVLA, arm S')]:+.2f}, π0.5 {devs[('π0', 'π0.5 (partial)')]:+.2f}",
    "match", "'about three' covers the +3.1 of arm S → π0.5")
col = [val[(r, "π0.5 (partial)")] for r in order if r != "π0.5 (partial)"]
add("§2.4(e) prose", "π0.5 gets 58–60 from every other policy's probe", "58–60", "matrix", f"{min(col):.2f}–{max(col):.2f}",
    "match" if round(min(col)) == 58 and round(max(col)) == 60 else "rounding")
sm = [val[(r, c)] for c in ("SmolVLA (earlier run)", "SmolVLA, arm S") for r in order if r != c]
add("§2.4(e) prose", "the two SmolVLA sets 62–74", "62–74", "matrix", f"{min(sm):.2f}–{max(sm):.2f} (all other probes, incl. Light-WAM's)", "match")
lw = [val[(r, "Light-WAM")] for r in vla]
add("§2.4(e) prose", "From any VLA to Light-WAM it falls below chance (36.5–47.0)", "36.5–47.0", "matrix", f"{min(lw):.3f}–{max(lw):.3f}", "match")
fl = [val[("Light-WAM", c)] for c in vla]
add("§2.4(e) prose", "a probe trained on Light-WAM reaches 58–64 on the VLAs", "58–64", "matrix", f"{min(fl):.2f}–{max(fl):.2f}", "match")
add("§2.4(e) prose", "what a target allows is set by the target, not by where the probe was trained", "general claim", "matrix",
    "among VLA sources the spread down a column is 2.1 (π0.5), 3.2 (SmolVLA earlier), 7.6 (arm S), 0.4 (π0); across a row up to 10.5 (π0.5 probe 62.1–72.6), so the target explains most of it; "
    "but the π0 probe is 6.9 below arm S's own value, and for Light-WAM as target the source decides everything (own 68.1, VLA probes 36.5–47.0)",
    "imprecise", "holds among the VLAs only, with the π0-probe exception, on 4 VLA sets with std up to 6.3. Proposed: 'among the VLAs the target matters more than the source: π0.5 gets 58–60 from every other probe, the two SmolVLA sets 62–74 (the π0 probe is the exception, 3–7 points lower on SmolVLA)'")
add("§2.4(e) caption", "for π0 62.8, against 65.1 with the per-fold window of the other tables", "62.8 / 65.1", "own diagonal", "62.82 / 65.12; π0.5: 57.01 with either window", "match",
    "could add that for π0.5 the two windows give the same same-task value (57.0)")

with open(W + "/scripts/audit_r02b_g2_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["status"] for r in rows))
for r in rows:
    if r["status"] != "match":
        print(r["id"], r["status"], r["quoted_text"][:80], "|", r["rederived_value"][:160])
