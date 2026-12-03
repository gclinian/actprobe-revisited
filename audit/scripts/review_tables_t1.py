"""T1: ActProbe (full) minus STAC-Single, cell by cell (exp-V4 review tables).

Sources (read-only):
  results/audit_CV/metrics_summary.csv  rows (benchmark, protocol, detector in {full, stac_cumsum}, window in
      {q025, official_q25}, subset/pooling = all/pooled [PAPER] or atrisk/within [RUN]); columns seed0, seed1,
      seed2, mean, sd (ddof=1), ens (probes) and value (STAC-Single, deterministic).
  results/audit_CV/bootstrap.csv  rows metric in {PAPER, RUN}, kind=diff, detector='full - stac_cumsum',
      seedset in {ens, 0}: ep_lo/ep_hi (episode bootstrap, outcome-stratified within fold), task_lo/task_hi
      (task-cluster bootstrap). Window = cohort q025 only.
  results/review_tables/boot_official_q25.csv  same layout for metric PAPER_official / RUN_official (official_q25
      window), produced by scripts/review_tables_boot_official.py with the identical resamples (q025 rows of that
      run asserted identical to bootstrap.csv).
Out: results/review_tables/T1_cells.csv, T1_means.csv, scratch/v4/T1.md
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import (BENCH, SHORT, CELLS, NINE, read_csv, write_csv, write_frag, fnum, p1, ci,
                                  excl0, mean, sd, isnan)  # noqa: E402

MS = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
      for r in read_csv("results/audit_CV/metrics_summary.csv")}
BS = {}
for r in read_csv("results/audit_CV/bootstrap.csv"):
    BS[(r["benchmark"], r["protocol"], r["metric"], r["seedset"], r["detector"])] = ("results/audit_CV/bootstrap.csv", r)
for r in read_csv("results/review_tables/boot_official_q25.csv"):
    if r["metric"].endswith("_official"):
        BS[(r["benchmark"], r["protocol"], r["metric"], r["seedset"], r["detector"])] = (
            "results/review_tables/boot_official_q25.csv", r)

METRICS = {"PAPER": ("all", "pooled"), "RUN": ("atrisk", "within")}
WINDOWS = {"cohort": "q025", "official": "official_q25"}
SETS = ["ens", "mean", "seed0", "seed1", "seed2"]

rows = []
for (b, p) in CELLS:
    for m, (sub, pool) in METRICS.items():
        for wn, w in WINDOWS.items():
            f = MS[(b, p, "full", w, sub, pool)]
            s = MS[(b, p, "stac_cumsum", w, sub, pool)]
            stac = 100 * fnum(s["value"])
            r = dict(benchmark=b, protocol=p, metric=m, window=wn, window_key=w,
                     src_metrics=f"results/audit_CV/metrics_summary.csv: (benchmark={b}, protocol={p}, "
                                 f"detector=full|stac_cumsum, window={w}, subset={sub}, pooling={pool}); "
                                 f"full cols seed0,seed1,seed2,mean,sd,ens; stac col value",
                     stac=stac, full_sd=100 * fnum(f["sd"]), n_pairs=fnum(f["n_pairs"]),
                     n_fail=f["n_fail"], n_succ=f["n_succ"], n_tasks_within=f["n_tasks_within"])
            for k in SETS:
                r[f"full_{k}"] = 100 * fnum(f[k])
                r[f"diff_{k}"] = r[f"full_{k}"] - stac
            r["diff_sd"] = r["full_sd"]   # STAC-Single is deterministic: sd of the difference = sd of full
            bm = m if wn == "cohort" else m + "_official"
            for ss, tag in [("ens", "ens"), ("0", "seed0")]:
                src, br = BS.get((b, p, bm, ss, "full - stac_cumsum"), (None, None))
                if br is None:
                    for k in ["point", "ep_lo", "ep_hi", "task_lo", "task_hi"]:
                        r[f"boot_{tag}_{k}"] = float("nan")
                    r[f"boot_{tag}_src"] = "missing"
                    continue
                for k in ["point", "ep_lo", "ep_hi", "task_lo", "task_hi"]:
                    r[f"boot_{tag}_{k}"] = fnum(br[k])
                r[f"boot_{tag}_src"] = f"{src}: (benchmark={b}, protocol={p}, metric={bm}, seedset={ss}, " \
                                       f"kind=diff, detector='full - stac_cumsum')"
                # consistency: bootstrap point must equal the metrics_summary difference
                ref = r["diff_ens"] if tag == "ens" else r["diff_seed0"]
                assert abs(100 * r[f"boot_{tag}_point"] - ref) < 1e-6, (b, p, m, wn, tag)
            rows.append(r)
write_csv("T1_cells.csv", rows)

# ------------------------------------------------------------------ means / counts
GROUPS = {
    "nine (original table: all but pi0.5-L unseen)": NINE,
    "ten": CELLS,
    "seen (5)": [c for c in CELLS if c[1] == "seen"],
    "unseen (5, incl. pi0.5-L leave-one-task-out)": [c for c in CELLS if c[1] == "unseen"],
    "unseen (4, original)": [c for c in NINE if c[1] == "unseen"],
    "nine without OpenVLA (7)": [c for c in NINE if c[0] != "openvla_libero"],
    "ten without OpenVLA (8)": [c for c in CELLS if c[0] != "openvla_libero"],
    "seen without OpenVLA (4)": [c for c in CELLS if c[1] == "seen" and c[0] != "openvla_libero"],
    "unseen without OpenVLA (4)": [c for c in CELLS if c[1] == "unseen" and c[0] != "openvla_libero"],
}
idx = {(r["benchmark"], r["protocol"], r["metric"], r["window"]): r for r in rows}
mrows = []
for g, cells in GROUPS.items():
    for m in METRICS:
        for wn in WINDOWS:
            rr = [idx[(b, p, m, wn)] for (b, p) in cells]
            o = dict(group=g, n_cells=len(cells), metric=m, window=wn)
            for k in SETS:
                o[f"full_{k}"] = mean([x[f"full_{k}"] for x in rr])
                o[f"diff_{k}"] = mean([x[f"diff_{k}"] for x in rr])
                o[f"n_full_ahead_{k}"] = sum(x[f"diff_{k}"] > 0 for x in rr)
                o[f"n_stac_ahead_{k}"] = sum(x[f"diff_{k}"] < 0 for x in rr)
            o["stac"] = mean([x["stac"] for x in rr])
            o["diff_sd_over_seeds"] = sd([o["diff_seed0"], o["diff_seed1"], o["diff_seed2"]])
            for tag in ["ens", "seed0"]:
                for kind in ["ep", "task"]:
                    lo = [x[f"boot_{tag}_{kind}_lo"] for x in rr]
                    hi = [x[f"boot_{tag}_{kind}_hi"] for x in rr]
                    o[f"n_excl0_full_{tag}_{kind}"] = sum(1 for a in lo if a > 0)
                    o[f"n_excl0_stac_{tag}_{kind}"] = sum(1 for a in hi if a < 0)
            mrows.append(o)
write_csv("T1_means.csv", mrows)

# ------------------------------------------------------------------ markdown
L = ["## T1. ActProbe (full) minus STAC-Single, cell by cell", "",
     "Sources: `results/audit_CV/metrics_summary.csv` (detector `full` columns seed0/seed1/seed2/mean/sd/ens; "
     "detector `stac_cumsum` column value; PAPER = window, subset `all`, pooling `pooled`; same-task at-risk = "
     "subset `atrisk`, pooling `within`); intervals: `results/audit_CV/bootstrap.csv` (rows kind=diff, "
     "detector `full - stac_cumsum`, metric PAPER / RUN, seedset ens / 0; cohort window only) and, for the "
     "`official_q25` window, `results/review_tables/boot_official_q25.csv` (new, same resamples: its q025 rows are "
     "identical to bootstrap.csv, 120 rows asserted; `scripts/review_tables_boot_official.py`). "
     "Per-cell values: `results/review_tables/T1_cells.csv` (one row per cell × metric × window, every column "
     "with its source key); means: `T1_means.csv`. AUROC × 100; Δ = full − STAC-Single.", "",
     "**Windows.** *cohort* (`q025`): first ceil(0.25·T_g) calls, T_g = longest episode of the task in the whole "
     "released cohort (`folds_meta.json: cohort_T_g`; the draft's tables A/B use this). *official* "
     "(`official_q25`): T_g = longest episode of the task in the test fold, as the released `score()` does "
     "(checked against `auc_official_testfold_q25` in every `result.json`, `scripts/cv_metrics.py`). "
     "The same-task at-risk subset uses the same T_g as its window.", "",
     "**Which nine cells.** The draft's \"nine cells\" (Sec. 5.2, lines 332–335 of the 08:27 draft) are the nine cells of the "
     "published Table 1: all five settings seen + four unseen. π0.5 multi-stage (π0.5-L) unseen is left out "
     "because the published table has no unseen protocol for it (ActProbe paper, Table 10: RoboCasaL "
     "\"only the seen-task protocol is applicable\"); our π0.5-L unseen cell is a leave-one-task-out construction "
     "of ours over its five tasks (draft Sec. 5, Protocol). `scratch/review_r5/nine_cell.py` uses the same "
     "definition.", ""]
L += ["**OpenVLA: what \"STAC-Single\" is there.** Evidence:",
      "- Released feature code `third_party/actprobe/benchmarks/openvla_libero/scripts/collect/extract_features.py` "
      "lines 3–5: *\"OpenVLA is a token-based (autoregressive) VLA with execution horizon 1, so the 'chunk' is a "
      "single 7-D action and TCE reduces to the MSE between consecutive actions\"*; lines 145–146: "
      "`# TCE: consecutive-action MSE (exec_horizon = 1)` / `chunk_mse = float(np.mean((action - prev_action) ** 2))`.",
      "- Released evaluation `.../openvla_libero/code/eval/eval_main_table.py` line 37: *\"7 methods in paper Table 1 — "
      "NO Mahalanobis, NO STAC-Single (OpenVLA 不支持 [= not supported])\"*; the OpenVLA package has no "
      "`lib/methods/stac.py` (π0 has one).",
      "- Published Table 1 caption (ActProbe arXiv 2606.08508v1, local copy `papers/actprobe/actprobe_v1.txt` line 233): "
      "*\"STAC-Single is omitted on OpenVLA, which commits to a single action per inference\"*; the OpenVLA cells "
      "of the STAC-Single row are \"—\".",
      "- Our baseline (`scripts/cv_baselines.py` lines 10, 104–105) is `cumsum(chunk_mse)` = cumsum of column 1 of the "
      "released features in every setting, i.e. on OpenVLA a cumulative consecutive-action error, not a chunk-"
      "overlap disagreement.",
      "- Draft: Sec. 8.2 line 1259 says it correctly (*\"the chunk error is a consecutive-action error on OpenVLA\"*); "
      "Sec. 3 lines 241–242 define STAC-Single as *\"the cumulative sum of the temporal chunk error\"* and Sec. 5.2 "
      "line 336 says *\"On OpenVLA, where the chunk error carries no signal and STAC-Single is near chance\"* — "
      "neither says that the OpenVLA row is not the published baseline. Recommendation: label the OpenVLA cells "
      "\"cumulative consecutive-action error (STAC-Single not defined for OpenVLA)\" and report means without "
      "OpenVLA next to the means with it.", ""]


def cell_line(r):
    def d(k):
        return p1(r[k], True)
    s = (f"{p1(r['full_ens'])} / {p1(r['stac'])} | **{d('diff_ens')}** {ci(r['boot_ens_ep_lo'], r['boot_ens_ep_hi'])} "
         f"{ci(r['boot_ens_task_lo'], r['boot_ens_task_hi'])} | {d('diff_mean')} ± {p1(r['diff_sd'])} | "
         f"{d('diff_seed0')} / {d('diff_seed1')} / {d('diff_seed2')} | seed 0: {ci(r['boot_seed0_ep_lo'], r['boot_seed0_ep_hi'])} "
         f"{ci(r['boot_seed0_task_lo'], r['boot_seed0_task_hi'])}")
    return s


for wn in WINDOWS:
    for m in METRICS:
        title = {"PAPER": "paper metric (pooled, all episodes)", "RUN": "same-task at-risk AUROC"}[m]
        L += [f"### T1.{list(WINDOWS).index(wn)*2 + list(METRICS).index(m) + 1} {title}, {wn} window "
              f"(`{WINDOWS[wn]}`)", "",
              "| cell | full (ens) / STAC | Δ ens [episode] [task-cluster] | Δ seed mean ± sd | Δ seed 0 / 1 / 2 | "
              "Δ seed 0 intervals [episode] [task] |", "|---|---|---|---|---|---|"]
        for (b, p) in CELLS:
            r = idx[(b, p, m, wn)]
            star = " (not in nine)" if (b, p) not in NINE else ""
            L.append(f"| {SHORT[b]} {p}{star} | {cell_line(r)} |")
        L.append("")

L += ["### T1.5 Means of Δ (full − STAC-Single) over cell groups", "",
      "Mean over cells of the per-cell Δ (unweighted). `ahead` = number of cells with Δ > 0 (ActProbe ahead) / Δ < 0 "
      "(STAC-Single ahead) for the ensemble; `excl. 0` = cells whose ensemble interval excludes zero in ActProbe's / "
      "STAC-Single's favour (episode | task-cluster).", "",
      "| group | metric | window | mean full (ens) | mean STAC | Δ ens | Δ seed mean | Δ seed 0 / 1 / 2 (sd) | ahead ens: full / STAC | ahead seed mean | excl. 0 ens, episode: full / STAC | excl. 0 ens, task: full / STAC |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for o in mrows:
    L.append(f"| {o['group']} | {o['metric']} | {o['window']} | {p1(o['full_ens'])} | {p1(o['stac'])} | "
             f"**{p1(o['diff_ens'], True)}** | {p1(o['diff_mean'], True)} | {p1(o['diff_seed0'], True)} / "
             f"{p1(o['diff_seed1'], True)} / {p1(o['diff_seed2'], True)} ({p1(o['diff_sd_over_seeds'])}) | "
             f"{o['n_full_ahead_ens']} / {o['n_stac_ahead_ens']} | {o['n_full_ahead_mean']} / {o['n_stac_ahead_mean']} | "
             f"{o['n_excl0_full_ens_ep']} / {o['n_excl0_stac_ens_ep']} | {o['n_excl0_full_ens_task']} / {o['n_excl0_stac_ens_task']} |")
L.append("")
# reproduction check
g9 = {(o["metric"], o["window"]): o for o in mrows if o["group"].startswith("nine (")}
L += ["**Reproduction check (draft Sec. 5.2, lines 334–335):** \"ActProbe minus STAC-Single is +9.2 points on the "
      "pooled metric and −0.0 at run level (mean of the nine cells, ensembled scores; −0.3 with single models)\". "
      f"Recomputed: PAPER cohort, nine, ens = {p1(g9[('PAPER','cohort')]['diff_ens'], True, 2)}; RUN cohort, nine, "
      f"ens = {p1(g9[('RUN','cohort')]['diff_ens'], True, 2)} → both reproduced. \"−0.3 with single models\": "
      f"seed mean = {p1(g9[('RUN','cohort')]['diff_mean'], True, 2)}, seed 0 / 1 / 2 = "
      f"{p1(g9[('RUN','cohort')]['diff_seed0'], True, 2)} / {p1(g9[('RUN','cohort')]['diff_seed1'], True, 2)} / "
      f"{p1(g9[('RUN','cohort')]['diff_seed2'], True, 2)}: the draft's −0.3 is the seed-0 value; the mean over "
      "the three single models is −0.6 (seed 1 alone −1.2) → the draft should say \"seed 0\" or give −0.6 "
      "(range −0.3 to −1.2 over seeds).", "",
      "Note: for unseen cells the two windows coincide (a held-out task's test fold contains all its episodes, so "
      "test-fold T_g = cohort T_g); they differ only on seen cells.", ""]
write_frag("T1.md", L)
print("\n".join(L))
