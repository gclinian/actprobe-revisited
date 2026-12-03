"""Assemble results/review_tables/summary.md from the fragments written by review_tables_t1..t8 (exp-V4).
Run order: review_tables_boot_official.py (once), then t1 ... t8, then this script."""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import OUT, FRAG  # noqa

H = ["# Review tables T1–T8 (exp-V4, round 5)", "",
     f"Generated {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} by `scripts/review_tables_summary.py` from the "
     "fragments of `scripts/review_tables_t1.py` … `t8.py` (and `review_tables_boot_official.py` for the official-"
     "window intervals). CPU only; all numbers are read from, or recomputed from, existing files under `results/` "
     "(each table names file and row/column keys; every csv here has a `source` column or per-column source keys). "
     "AUROC × 100; differences in points. Nothing was trained.", "",
     "**Conventions.** *ens* = per-step mean of the three training seeds' scores; *seed mean ± sd* = over the three "
     "trained models (ddof 1). *Episode* interval = outcome-stratified episode bootstrap inside folds; *task* interval "
     "= task-cluster bootstrap (all tasks of the setting resampled); 2,000 resamples, 95 % percentile. *Cohort* window "
     "= first ceil(0.25 T_g) calls with T_g = longest episode of the task in the release; *official* window = T_g "
     "from the test fold (the released `score()`).", "",
     "**Web values.** Values marked [web] were copied from: ActProbe arXiv 2606.08508v1, Table 1 / Table 10 / "
     "Sec. 3.2 / App. A (local copy of the arXiv HTML text `papers/actprobe/actprobe_v1.txt`, already in the run "
     "directory; no new download), and SAFE arXiv 2506.09937, Table 1 (π0-FAST and OpenVLA columns) and "
     "App. B.5 (policy success rates), read on 2026-11-19 with WebFetch from https://arxiv.org/html/2506.09937.", "",
     "**Draft version.** Line numbers in T2 refer to `paper/draft.md` as read at the start (≈08:10, 1370 lines); the "
     "draft was edited at 08:27 (1436 lines). `T2_intervals.csv` column `current_line` maps each quoted interval to "
     "the current file (all found); line numbers quoted in T1, T7, T8 text are those of the 08:27 version.", "",
     "**Contents.** T1 ActProbe − STAC-Single per cell · T2 both interval types for every quoted interval · T3 decision "
     "table with row (7) and matched-loss comparison · T4 published vs ours · T5 policy success rates · T6 leave-one-"
     "task-out · T7 the two unseen false-alarm rows · T8 hard-task alarm claim with counts · Not computed · Files.", ""]
body = []
for i in range(1, 9):
    body += (FRAG / f"T{i}.md").read_text().splitlines() + [""]
NC = ["## Not computed / limits", "",
      "- T1/T2: bootstrap intervals exist only for the ensemble and seed 0 (not for seeds 1, 2 or the seed mean); the "
      "official-window intervals were newly computed with the identical resamples (`boot_official_q25.csv`).",
      "- T3: no intervals for matched-loss differences (needs per-episode abort times of every selected point and a "
      "bootstrap that re-interpolates the frontier on each resample; not in any file). The (7) − (5) pair has no "
      "interval of any kind in `results/opvalue/bootstrap.csv`. The matched-loss values depend on the stated "
      "interpolation rule (first crossing in budget order); the hull/step envelopes are given as optimistic bounds.",
      "- T2: `results/opvalue_own/types_bootstrap.csv` has only the twin-group interval (no task-cluster) for line 1138 "
      "(now 1200).",
      "- T4b: SAFE rows for π0, OpenVLA, GR00T cannot be reproduced (no released hidden states). T4c: SAFE's other "
      "Table 1 rows were not run; the STAC-Single gap on SAFE's data (−1.8 / −3.7) is unexplained.",
      "- T5: ActProbe gives no policy success rates; SAFE's are for its own rollouts — identity with ActProbe's "
      "released rollouts is not established.",
      "- T6: tasks are removed from evaluation only (no retraining without the task).", ""]
F = ["## Files", "", "Scripts: `scripts/review_tables_common.py`, `review_tables_boot_official.py`, `review_tables_t1.py` … "
     "`review_tables_t8.py`, `review_tables_summary.py`. Outputs in `results/review_tables/`:", ""]
for p in sorted(OUT.glob("*.csv")):
    F.append(f"- `{p.name}`")
(OUT / "summary.md").write_text("\n".join(H + body + NC + F) + "\n")
print(OUT / "summary.md", len(H + body + NC + F), "lines")
