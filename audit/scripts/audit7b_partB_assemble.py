"""[exp-Audit7b] Part B, step 3: assemble scratch/audit7b/partB_rows.csv (columns of results/audit/round-07.csv plus
level, part) from the patch-list check (scripts/audit7b_partB.py), the sample check (audit7b_partB_sample_check.py),
the nine re-worded claims and the pending markers (both read by hand from paper/A/draft.md; the assessments are the
strings below, each with the numbers that support it, all re-derived in audit7b_partB.py).

  env/bin/python scripts/audit7b_partB.py && env/bin/python scripts/audit7b_partB_sample_check.py && \
  env/bin/python scripts/audit7b_partB_assemble.py
"""
import csv
import re
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
P = pd.read_csv(RUN / "scratch/audit7b/partB_rows_patch.csv")
S = pd.read_csv(RUN / "scratch/audit7b/partB_rows_sample.csv")
DOC = "paper/A/draft.md"
FIX = {  # locators without a file name: the file the derivation reads
    "decomp": "results/rep_decomp/decomp_smolvla.csv", "failure rate": "results/own/audit/metrics_summary.csv",
    "published": "results/own/audit/metrics_summary.csv", "Spatial success": "results/own/audit/metrics_summary.csv",
    "87.3": "results/own/audit/metrics_summary.csv", "71 −": "results/own/audit/metrics_summary.csv",
    "as 7.1": "results/own/audit/metrics_summary.csv", "acct_model": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json; results/own/audit/metrics_summary.csv",
    "perturb": "results/perturb (pending S-D)", "rep_probes_sweep": "results/rep_probes_sweep (pending S-C3)",
    "rep_pi0": "results/rep_pi0 (pending S-F)", "rep_pi05": "results/rep_pi05 (pending S-E)", "as line 703": "results/rep_probes/matched_pairs.csv",
}
out = []
last = ""
for _, r in P.iterrows():
    loc = str(r["loc"])
    m = re.search(r"[\w./_*-]+\.(csv|json|md)", loc)
    if m:
        src = m.group(0)
        src = src if src.startswith("results/") or src.startswith("scripts/") else "results/" + src
        if "acct_model" in loc:
            src = FIX["acct_model"]
    else:
        src = next((v for k, v in FIX.items() if k in loc), None) or (
            "results/rep_decomp/decomp_smolvla.csv" if loc.startswith("as abstract") and ("q" in loc or r.n in (13, 15, 21, 23, 153, 154))
            else last)
        if loc.startswith("as abstract") and r.n == 97:
            src = "results/own/audit/metrics_summary.csv"
    last = src
    note = r.note if isinstance(r.note, str) else ""
    if r.status not in ("not-checked",):
        note = (f"patch-list new = {r.pnew}; old (snapshot results_before_gpu0_rerun/, derived {r.dold}) = patch old {r.pold}. "
                + note).strip()
    out.append(dict(id="", document=DOC, location=f"L{int(r.dl) if pd.notna(r.dl) else '?'} (patchlist row {r.n})",
                    quoted=r.expect if isinstance(r.expect, str) else r.text, source_file=src, source_locator=loc,
                    rederived=r.dnew, match=r.status, note=note, level="", part="B"))
for _, s in S.iterrows():
    out.append(dict(id="", document=DOC, location=f"L{s.line} (sample {s.sid})", quoted=s.printed, source_file=s.source.split(" ")[0] if s.source.startswith(("own", "rep", "cache", "results")) else s.source,
                    source_locator=s.source, rederived=s.derived, match="match" if s.match else "wrong",
                    note=("random sample, seed 20261121; pool of uncovered numbers = 25 (< 30), so all 25 were checked; S26-S29 are 4 extra numbers from Section 3 (own-rollout sentence edited in the same pass, outside the patch list's scope)" if s.sid == "S01" else ""),
                    level="", part="B"))
RW = [
    ("L58-60 (re-word 1)", "about half (46–59 %) of the above-chance part ... disappears in the first quarter", "46.4–58.5 % over the five detectors (STAC 48.9, full 54.6, feat_only 58.5, SAFE-MLP 46.4, SAFE-LSTM 56.8)", "rep_decomp/decomp_smolvla.csv (a), (b) q .25", "match", "'about half' fits 46–59 %"),
    ("L60 (re-word 2)", "a fifth to a quarter (19–26 %) at its middle", "19.0–25.7 %", "decomp (a), (b) q .50", "match", "'a fifth to a quarter' fits 19–26 %"),
    ("L127 (re-word 3)", "about half (46–59 %) ... inside a scene in the first quarter", "46.4–58.5 %", "decomp q .25", "match", "contribution 8 = abstract = Section 3 = 7.3"),
    ("L128 (re-word 4)", "a fifth to a quarter (19–26 %) at mid-episode", "19.0–25.7 %", "decomp q .50", "match", "abstract / contribution 8 / Section 3 (L225) / 7.3 (L741) now agree (19–26 %; before: 17–29 vs 17–26)"),
    ("L690-692 (re-word 5)", "−1.0 [−3.4, +1.6] [−3.0, +0.7] ... both intervals include zero, so the probe is not above the training-free score there and its deficit is not resolved; same for the action-only probe (−2.5 [−5.3, +0.4] [−5.4, +0.2])", "full − STAC RUN seen −1.01 [−3.43, +1.63] [−2.95, +0.71]; feat_only − STAC −2.51 [−5.27, +0.36] [−5.38, +0.21]", "own/audit/bootstrap.csv ens diff RUN seen", "match", "supported; contribution 7 (L122-123) says the same ('the deficit is not resolved')"),
    ("L740 (re-word 6)", "share of the above-chance part lost: 46–59 % in the first quarter", "46.4–58.5 %", "decomp q .25", "match", ""),
    ("L741 (re-word 7)", "19–26 % at mid-episode, where the difference for SAFE-MLP no longer excludes zero", "19.0–25.7 %; SAFE-MLP q .50 (b)−(c) −5.1 [−10.1, +0.1]", "decomp q .50", "match", "supported. Not said: SAFE-MLP q .25 (b)−(c) −6.6 has a TASK interval [−13.8, +1.7] that now includes zero (scene interval [−12.1, −0.9] excludes); the paragraph uses scene intervals throughout, so not wrong"),
    ("L883-884 (re-word 8)", "+9.9 points ... ([+6.6, +13.1]; task-cluster [−3.1, +25.4], so over tasks the gain is not resolved) and +19.5 on LIBERO-10", "+9.91 [+6.59, +13.07] [−3.08, +25.42]; LIBERO-10 +19.54 [+14.60, +24.38] [−3.48, +38.91]", "opvalue_own/bootstrap.csv (6)-(3) 10 %", "match", "supported for all 40 tasks. Observation: the LIBERO-10 gain's task interval also includes zero (as before the rebuild: [−2.4, +41.0]) and the sentence attaches 'not resolved' only to the all-40 value"),
    ("L896-901 (re-word 9)", "+4.7 ([+2.7, +6.9]; over tasks [−4.4, +14.9]) at 5 % ... small at a 10 % budget and somewhat larger at 5 %, but over tasks it is resolved at neither budget (both task-cluster intervals include zero)", "5 %: +4.71 [+2.67, +6.89] [−4.45, +14.87]; 10 %: +2.55 [+1.10, +4.16] [−2.50, +9.53]", "opvalue_own/bootstrap.csv (g+full|T)-(6)", "match", "supported (also the patch list's note on L891-892 is applied)"),
]
for loc, q, der, src, st, note in RW:
    out.append(dict(id="", document=DOC, location=loc, quoted=q, source_file="results/" + src.split(" ")[0], source_locator=src,
                    rederived=der, match=st, note=note, level="", part="B"))
PM = [
    ("L610-612 (pending marker)", "499 / 490 / 477, the 23, median 16 — [pending re-run: campaign-4 re-run floor, 499 / 490 / 477 and the 23]", "match", "marker present at the end of the sentence (S-D)"),
    ("L629-633 (pending marker)", "29.2 % for noise seed 0 alone ... 73.7 for the plain re-run [pending re-run: campaign-4 re-run floor, the 73.7 and the re-run's 29.2 %]", "ambiguous",
     "73.7 correctly marked. '29.2 %' as printed is now the rebuilt campaign-1 seed-0 recording (rep/episodes.csv campaign 1 seed 0: 146/500 = 29.2 %, old 29.4) and is not pending; the re-run floor's own value (29.2 before the rebuild) is the pending one. The old text gave the range 29.2–29.4 %; after S-D the range may need to come back. The marker reads as if the printed 29.2 were the pending re-run value"),
    ("L715-717 (pending marker)", "after a sweep of twelve configurations ...: −1.0 [−5.8, +4.0] / +2.0 [−2.9, +6.8] [pending re-run: SAFE-MLP sweep values]", "match", "S-C3"),
    ("L752-754 (pending marker)", "π0 checkpoint ... 42 % ... (b) − (c) = −4.2 [−8.2, −0.5]; row (g) 52.0 and 59.9 [pending re-run: π0 checkpoint]", "match", "S-F"),
    ("L1035-1037 (pending marker)", "−4.2 against −10.3 points; for π0.5 ... 158 matched pairs [pending re-run: π0 checkpoint (−4.2); π0.5 matched pairs (158)]", "match", "S-F, S-E"),
    ("L1038 (pending marker)", "SAFE-MLP, which was also swept [pending re-run: SAFE-MLP sweep]", "match", "S-C3"),
    ("L971-972 (pending marker)", "the second policy of the companion paper turned out to be a checkpoint at half its architecture's published success rate", "wrong",
     "MISSING marker: Section 8.3 item 0 rests on the π0 checkpoint's success rate (42 %, own campaign 3b), which the patch list declares pending (S-F, row 162 / L744). Section 8.3 is outside the patch list's scope and the status block calls 8.3 'confirmed unchanged', but this sentence is about own rollouts"),
    ("L704, L741 (pending marker)", "Fig. A8 (also Fig. A7 L1062, Fig. A11 L1066)", "ambiguous",
     "figures on own rollouts are not rebuilt (status block L15-16 says so) but the in-text figure references carry no [pending re-run] marker; not one of the four pending stages named in the brief"),
]
for loc, q, st, note in PM:
    out.append(dict(id="", document=DOC, location=loc, quoted=q, source_file="results/gpu0_rerun/drafts_patchlist_A.md",
                    source_locator="pending rows / status block", rederived="", match=st, note=note, level="", part="B"))
SHORT = {"results/decomp": "results/rep_decomp/decomp_smolvla.csv", "results/selected.csv": "results/opvalue_own/selected.csv",
         "results/alarms_agg.csv": "results/own/audit/alarms_agg.csv", "results/alarms_thirds.csv": "results/own/audit/alarms_thirds.csv",
         "results/summary_types.md": "results/opvalue_own/summary_types.md"}
SAMPLE_SRC = {"S01": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json", "S02": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json",
              "S03": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json", "S04": "results/rep_decomp/decomp_smolvla.csv",
              "S05": "results/rep_decomp/decomp_smolvla.csv", "S06": "results/rep_decomp/decomp_smolvla.csv", "S07": "results/rep_decomp/decomp_smolvla.csv",
              "S08": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json", "S09": "cache/e3/features/c1/*.npz (valid-set feature store)",
              "S10": "results/rep/episodes.csv", "S11": "results/own/audit/metrics_summary.csv", "S12": "results/own/audit/metrics_summary.csv",
              "S13": "results/rep/episodes.csv", "S14": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json",
              "S15": "results/own/audit/metrics_summary.csv", "S16": "results/own/audit/metrics_summary.csv", "S17": "results/own/audit/metrics_summary.csv",
              "S18": "results/own/audit/bootstrap.csv", "S19": "results/own/audit/bootstrap.csv", "S20": "results/own/audit/bootstrap.csv",
              "S21": "results/own/audit/bootstrap.csv", "S22": "results/own/audit/bootstrap.csv", "S23": "results/rep_decomp/decomp_smolvla.csv",
              "S24": "results/rep_decomp/decomp_smolvla.csv", "S25": "results/own/audit/baselines/all40/seen_*/task_prior/episodes.json",
              "S26": "results/rep_decomp/decomp_smolvla.csv", "S27": "results/rep_decomp/decomp_smolvla.csv", "S28": "results/rep_decomp/decomp_smolvla.csv",
              "S29": "results/rep_decomp/decomp_smolvla.csv"}
for o in out:
    o["source_file"] = SHORT.get(o["source_file"], o["source_file"])
    m = re.search(r"\(sample (S\d\d)\)", o["location"])
    if m:
        o["source_file"] = SAMPLE_SRC[m.group(1)]
for k, o in enumerate(out, 1):
    o["id"] = f"B-{k:03d}"
cols = ["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"]
with open(RUN / "scratch/audit7b/partB_rows.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(out)
print(pd.Series([o["match"] for o in out]).value_counts().to_dict(), len(out))
