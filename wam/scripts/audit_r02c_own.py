"""Round-2 audit pass 2B part 1, auditor's own part: re-check of the pass-2A corrections (commit 4d55df4) that
are not π0.5 numbers, and non-π0.5 changed lines of f208a4b..8e8d4f5. Writes scripts/audit_r02c_own_rows.csv."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv
import pandas as pd

W = _WM_REPO
RUN = W + "/../.."
fa = {t: pd.read_csv(f"{W}/results/an/{t}/folds_A.csv").query("kind == 'allseen'").iloc[0]
      for t in ("pi0_released", "smolvla_lw", "smS_env7", "lwL_env7", "pi05_full")}
sp = "; ".join(f"{t} {int(r.n_train)}/{int(r.n_val)}/{int(r.n_test)}" for t, r in fa.items())
rows = []
R = [
    ("REPORT §1.3 table rows Light-WAM / SmolVLA arm S", "500 (10 tasks × 50 initial states) / 500 (same scenes)", "500 / 500",
     "data/lw_campL_nas10, data/smolvla_campS_nas10 episodes.jsonl (pass-1 rows)", "500 / 500", "match", ""),
    ("REPORT §1.4", "predictions P1–P16", "P1–P16", "predictions.tsv", "P1 … P16 present", "match", ""),
    ("REPORT §2.2 caption (pass-2A O-003)", "convention holds for every cross-validated table except the transfer matrix of section 2.4(e), whose cells are means over the 15 models",
     "corrected", "results/an/transfer_matrix.csv", "off-diagonal cells = mean ± pop. std over 15 models; diagonal = OOF value", "match",
     "the diagonal is not a mean over models but the out-of-fold value; harmless"),
    ("REPORT §2.2 protocol-A caption (pass-2A O-004)", "splits … nominally 70/15/15, realised 342 / 68 / 90 episodes", "342 / 68 / 90",
     "results/an/<set>/folds_A.csv (allseen)", sp, "imprecise",
     "342 / 68 / 90 is π0's split only; the table now has five rows. Write 'realised 340–342 / 65–69 / 90–94 episodes (π0: 342 / 68 / 90)'"),
    ("REPORT §2.4(f) (pass-2A O-017)", "pooled over queries: SmolVLA 77–79 %", "77–79 %", "pass-1 F3-085 / pass-2A O-017", "earlier run 78.4 / 78.6, arm S 77.3 / 79.4", "match",
     "π0.5 82 %: H1 rows"),
    ("REPORT §2.2 caption", "'+1.3 [−1.1, +3.6]' now without its source file", "source dropped", "pass-1 F2-039 / pass-2A",
     "the pass-1 correction had added '(results/an/pi0_released/bootstrap.csv; indicative, because the three runs share episodes)'; the rewritten bullet drops it", "imprecise",
     "keep the source: '+1.3 [−1.1, +3.6] (results/an/pi0_released/bootstrap.csv; indicative, the three runs share episodes)'"),
    ("REPORT limitation 8", "The larger SmolVLA set and the π0.5 set come from an earlier run with its own harness, another GPU and a 500-step limit",
     "500-step limit", "data/an/features/{smolvla_lw,pi05_full}/meta.json", "max_env_steps 500 in both; earlier run on server-A GPU 1 (records' gpu field '1')", "match", ""),
    ("REPORT §3 intro (pass-2A G3-001)", "for P14 and P15 before any analysis of the episodes concerned, which another run recorded", "corrected", "predictions.tsv dates; H3 rows", "see H3 (registration vs first analysis output)", "match", "times checked in H3 rows"),
    ("REPORT §3 P3 / P6 short forms (pass-2A G3-004/007)", "(paired interval excluding 0) / and at least 1.3 in arm A", "corrected", "predictions.tsv P3, P6", "now equal to the registered wording", "match", ""),
    ("REPORT §3 P13 cell (pass-2A G3-014)", "0.82 (whole episode; 0.79 early) and 0.97 (early; 0.93 whole episode)", "corrected", "results/an/lwL_env7/signals.csv", "0.824 / 0.785; 0.967 / 0.934", "match", ""),
    ("REPORT §3 heading (pass-2A G3-019)", "What the failed or partly failed predictions taught", "corrected", "-", "-", "match", ""),
    ("REPORT Figure 2 / 3 / 4 / 5 / 6 captions (pass-2A G3-031..035)", "captions extended (panels, markers, detectors, bin rule, right panel)", "corrected", "figures/*.png (H3 rows)", "see H3 rows", "match", "figure content checked by H3"),
    ("STATUS 'Now' transfer ranges (pass-2A O-029)", "62-74 / 38-47 / 62-64", "stale", "STATUS.md (not in the 2B diff scope)", "not re-checked (STATUS outside this pass's scope)", "not-checkable",
     "STATUS.md is not in the diff scope of pass 2B part 1"),
    ("pass-2A G3-037 (figures contain partial arm B)", "known, to be re-rendered", "-", "lead's message", "not counted, per the lead", "not-checkable", "deferred to part 2 by the lead"),
]
for i, r in enumerate(R):
    rows.append(dict(zip(["location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"], r), id=f"H0-{i + 1:03d}"))
with open(W + "/scripts/audit_r02c_own_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"])
    w.writeheader()
    w.writerows(rows)
print(len(rows))
