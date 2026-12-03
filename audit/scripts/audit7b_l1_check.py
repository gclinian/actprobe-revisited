"""[exp-Audit7b] Level-1 check of Part A: every number of the audited own-rollout texts looked up in
results/method_own/eval/RESULT.json (and, where the text cites them, the development screen / lock / run files),
compared at the printed precision. Writes scratch/audit7b/partA_l1_rows.json (rows for results/audit/round-07b.csv).

Status: match / off-by-one-last-digit / wrong / ambiguous / no-source / not-checked (manual rows carry their own
status and the evidence in 'rederived' and 'note')."""
import csv
import json
import math
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
R = json.load(open(RUN / "results/method_own/eval/RESULT.json"))
SRC = "results/method_own/eval/RESULT.json"
SCREEN = {r["variant"]: r for r in csv.DictReader(open(RUN / "results/method_own/screen.tsv"), delimiter="\t")}


def get(path):
    """P/... panel, F/... frontier, FP/... frontier_pooled, Rp/... replicate; '#i' = element of an interval."""
    idx = None
    if "#" in path:
        path, idx = path.split("#")
        idx = int(idx)
    head, *rest = path.split("/")
    x = {"P": R["panel"], "F": R["frontier"], "FP": R["frontier_pooled"], "Rp": R["replicate"], "M": R["meta"]}[head]
    for k in rest:
        x = x[k]
    return x[idx] if idx is not None else x


def parse(tok):
    t = tok.replace("−", "-").replace(",", "").replace("%", "").replace("+", "").strip()
    dp = len(t.split(".")[1]) if "." in t else 0
    return float(t), dp


def cmp(tok, val):
    p, dp = parse(tok)
    r = round(val, dp)
    s = f"{val:+.{dp}f}" if tok.strip()[0] in "+-−" else f"{val:.{dp}f}"
    if abs(r - p) < 0.5 * 10 ** -dp:
        return "match", s
    if abs(abs(r - p) - 10 ** -dp) < 0.5 * 10 ** -dp:
        return "off-by-one-last-digit", s
    return "wrong", s


ROWS = []
N = [0]


def add(doc, loc, quoted, pairs, src=SRC, locator=None, status=None, rederived=None, note="", level=1):
    """pairs: list of (printed token, path or float)."""
    sts, ders = [], []
    for tok, p in pairs:
        v = get(p) if isinstance(p, str) else p
        st, s = cmp(tok, v)
        sts.append(st)
        ders.append(s)
    if status is None:
        status = "wrong" if "wrong" in sts else ("off-by-one-last-digit" if "off-by-one-last-digit" in sts else "match")
    if rederived is None:
        rederived = " | ".join(ders)
    if locator is None:
        locator = "; ".join(sorted({p.split("#")[0] for _, p in pairs if isinstance(p, str)}))[:600]
    N[0] += 1
    bad = [f"{tok} -> {d}" for (tok, _), d, st in zip(pairs, ders, sts) if st != "match"]
    if bad and not note:
        note = "differs: " + "; ".join(bad)
    elif bad:
        note = note + " | differs: " + "; ".join(bad)
    ROWS.append(dict(id=f"A7b-{N[0]:03d}", document=doc, location=loc, quoted=quoted, source_file=src,
                     source_locator=locator, rederived=rederived, match=status, note=note, level=level, part="A"))


def ci(prefix, toks):
    """prefix path of a difference; toks = (point, s_lo, s_hi, t_lo, t_hi)."""
    keys = ["", "_scene_ci#0", "_scene_ci#1", "_task_ci#0", "_task_ci#1"]
    return [(t, prefix + k) for t, k in zip(toks, keys) if t is not None]


def fci(prefix, toks):
    keys = ["/primary", "/primary_scene_ci#0", "/primary_scene_ci#1", "/primary_task_ci#0", "/primary_task_ci#1"]
    return [(t, prefix + k) for t, k in zip(toks, keys) if t is not None]


m4 = lambda r, prot: f"P/{r}/{prot}/all/mean4"  # noqa: E731
fr = lambda r, prot, v="all": f"F/{prot}/{v}/{r}/mean4"  # noqa: E731
D7 = "rounds/07/REPORT.md"

# ===================================================================== rounds/07 §5.11
add(D7, "§5.11 heading (L690)", "run token 928f258", [], status="match", rederived="meta.token = 928f258; guards: HEAD 928f25816c...",
    locator="meta.token, meta.guards[0]")
add(D7, "§5.11 source (L696)", "group J7: 3 detectors x 10 folds x 3 seeds = 90 runs, all complete", [],
    src="results/own/audit/runs/all40/*/{full,safe_mlp,safe_lstm}/seed*/; J7_COMPLETE", status="match",
    rederived="30 seed dirs with scores.npz + val_scores.npz for each of full / safe_mlp / safe_lstm = 90; J7_COMPLETE present",
    locator="directory listing")
add(D7, "§5.11 source (L697)", "ActProbe's official test AUROC recomputed from the loaded scores equals the stored one in 30 of 30 runs",
    [], src="results/method_own/eval/e3c_baseline_check.json", locator="official.full.*.*.absdiff", status="match",
    rederived="full: 30 of 30 absdiff = 0.0 (SAFE-MLP / SAFE-LSTM: 27 + 27 of 60 exact, rest <= 1.1e-3; not claimed)")
add(D7, "§5.11 source (L698)", "SmolVLA, 40 LIBERO tasks, 4,000 valid episodes (every record GPU 1)", [],
    src="data/smolvla_nominal/campaign{1,2}_valid/episodes.jsonl; RESULT.json meta / run.log", status="ambiguous",
    rederived="campaign-1 valid set 4,000 (40 tasks); the run read 6,000 store episodes (4,000 + 2,000 campaign-2 LIBERO-10 replicates used by the matched-pair panel); all 6,000 records gpu = '1'",
    locator="valid_set.json present; run.log 'store: 6000 episodes (all gpu 1)'",
    note="4,000 is the test-fold population; the evaluation also used the 2,000 campaign-2 replicates (matched pairs), and 720 of the 2,160 locked episodes are among those")
add(D7, "§5.11 source (L698)", "five seen and five unseen folds of 800 test episodes", [],
    src="results/own/audit/folds/all40/*.json", status="match", rederived="10 folds x 800 test episodes; each protocol's test parts = the 4,000 campaign-1 episodes once",
    locator="len(test) per fold")
add(D7, "§5.11 source (L698)", "the 2,160 locked episodes read for the first time", [],
    src="cache/e3/protocol/lock.json; folds", status="ambiguous",
    rederived="lock = 2,160 distinct uids: 1,440 campaign-1 episodes (in the test folds: 160 x 4 + 800 per protocol) + 720 campaign-2 LIBERO-10 replicates (read only by the matched-pair panel); 'first time' not checked (no access log of the development runs audited)",
    locator="locked_uids", note="the test folds hold 1,440 locked episodes, not 2,160; 'read for the first time' not re-derived")
add(D7, "§5.11 changes (L702)", "SAFE-MLP: seed mean 67.2 with the snap, 68.2 without",
    [("67.2", "P/safe_mlp_seedmean/seen/all/mean4/run25"), ("68.2", "P/safe_mlp_seedmean/seen/all/mean4/run25_exact")])
add(D7, "§5.11 conclusion (L707)", "1.5 points ahead of ActProbe on the pooled metric with the explicit prior",
    [("1.5", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper")])
add(D7, "§5.11 conclusion (L708-709)", "No learned detector, ours included, is above the training-free score among same-task rollouts",
    [("0.5", m4("all_gbt", "seen") + "/d_stac_single_run25"), ("0.2", m4("all_stack", "seen") + "/d_stac_single_run25")],
    status="ambiguous", note="point estimates of both own variants ARE above STAC-Single (+0.5 / +0.2 seen, +0.5 / +0.3 unseen); "
    "true only as 'not resolved above' (task intervals include zero); say 'not distinguishable from'")
# table rows
T = [("`all_gbt` (ours)", "all_gbt", "73.0 | 73.1 | 83.6 (85.4) | 75.1 | 64.1 | 57.2"),
     ("`all_stack` (ours)", "all_stack", "72.7 | 72.9 | 82.4 (84.9) | 75.0 | 62.8 | 57.0"),
     ("STAC-Single", "stac_single", "72.5 | 72.6 | 78.7 (83.6) | 74.5 | 61.0 | 55.5"),
     ("ActProbe (ens)", "actprobe", "71.1 | 70.5 | 83.9 (83.8) | 70.4 | 64.6 | 49.9"),
     ("ActProbe (seed mean)", "actprobe_seedmean", "70.3 | 71.1 | 83.6 (83.6) | 70.3 | 63.2 | 46.1"),
     ("SAFE-MLP (ens)", "safe_mlp", "68.3 | 66.3 | 81.2 (80.1) | 66.4 | 52.1 | 33.0"),
     ("SAFE-LSTM (ens)", "safe_lstm", "64.5 | 61.1 | 79.4 (79.7) | 58.8 | 58.4 | 40.1")]
for lab, r, txt in T:
    toks = txt.replace("(", "").replace(")", "").replace("|", " ").split()
    paths = [m4(r, "seen") + "/run25", m4(r, "unseen") + "/run25", m4(r, "seen") + "/paper", m4(r, "seen") + "/paper_prior",
             m4(r, "unseen") + "/paper", fr(r, "seen") + "/level", fr(r, "unseen") + "/level"]
    add(D7, f"§5.11 table 1 row {lab}", txt, list(zip(toks, paths)))
add(D7, "§5.11 table 1 row lookup table", "50.0 | 50.0 | 76.2 | 50.0 | 43.4 | 30.0",
    list(zip(["50.0", "50.0", "76.2", "50.0", "43.4", "30.0"],
             [m4("lookup", "seen") + "/run25", m4("lookup", "unseen") + "/run25", m4("lookup", "seen") + "/paper",
              m4("lookup", "unseen") + "/paper", fr("lookup", "seen") + "/level", fr("lookup", "unseen") + "/level"])))
add(D7, "§5.11 table 1 row gate + timer", "43.4 | 29.7",
    [("43.4", fr("gate_timer", "seen") + "/level"), ("29.7", fr("gate_timer", "unseen") + "/level")])
# difference table
DT = [("same-task: all_gbt - ActProbe (ens)", "all_gbt", "d_actprobe_run25",
       ("+2.0", "−1.0", "+4.7", "−0.2", "+4.4"), ("+2.6", "−0.2", "+5.4", "−0.6", "+6.1")),
      ("same-task: all_gbt - ActProbe (seed mean)", "all_gbt", "d_actprobe_seedmean_run25",
       ("+2.7", "−0.1", "+5.3", "+0.4", "+4.9"), ("+1.9", "−0.6", "+4.4", "−0.9", "+5.1")),
      ("same-task: all_gbt - SAFE-LSTM (ens)", "all_gbt", "d_safe_lstm_run25",
       ("+8.5", "+3.9", "+13.1", "+3.7", "+13.2"), ("+11.9", "+7.6", "+16.2", "+5.9", "+16.8")),
      ("same-task: all_gbt - STAC-Single", "all_gbt", "d_stac_single_run25",
       ("+0.5", "−1.8", "+3.0", "−1.1", "+2.6"), ("+0.5", "−1.6", "+2.5", "−2.4", "+4.1")),
      ("same-task: all_stack - STAC-Single", "all_stack", "d_stac_single_run25",
       ("+0.2", "−1.6", "+2.2", "−1.0", "+1.8"), ("+0.3", "−1.4", "+1.8", "−1.3", "+2.2")),
      ("same-task: ActProbe (ens) - STAC-Single", "actprobe", "d_stac_single_run25",
       ("−1.4", "−3.8", "+1.2", "−3.0", "+0.1"), ("−2.1", "−4.7", "+0.4", "−4.2", "+0.2")),
      ("same-task: SAFE-LSTM (ens) - STAC-Single", "safe_lstm", "d_stac_single_run25",
       ("−8.0", "−12.8", "−3.0", "−13.0", "−2.1"), ("−11.4", "−15.6", "−7.3", "−15.5", "−7.0")),
      ("pooled: all_gbt with prior - ActProbe (ens)", "all_gbt", "d_actprobe_paper_prior_vs_paper",
       ("+1.5", "+0.2", "+2.8", "+0.4", "+2.6"), ("+4.7", "+2.2", "+7.3", "−3.7", "+7.1")),
      ("pooled: all_gbt without prior - ActProbe (ens)", "all_gbt", "d_actprobe_paper",
       ("−0.4", "−2.3", "+1.6", "−3.5", "+2.3"), None)]
for lab, r, key, ts, tu in DT:
    pr = ci(m4(r, "seen") + "/" + key, ts) + (ci(m4(r, "unseen") + "/" + key, tu) if tu else [])
    add(D7, f"§5.11 table 2 row {lab}", " ".join(ts) + (" | " + " ".join(tu) if tu else ""), pr)
FT = [("frontier: all_gbt alarm - ActProbe alarm", "all_gbt", "vs_actprobe",
       ("−0.5", "−2.7", "+1.1", "−2.1", "+1.4"), ("+7.3", "+5.7", "+9.9", "+0.8", "+13.2")),
      ("frontier: all_gbt alarm - STAC-Single alarm", "all_gbt", "vs_stac_single",
       ("+3.0", "+1.9", "+4.9", "+1.7", "+4.6"), ("+1.7", "+0.0", "+3.1", "−1.9", "+4.4")),
      ("frontier: all_gbt alarm - SAFE-LSTM alarm", "all_gbt", "vs_safe_lstm",
       ("+5.6", "+1.6", "+7.6", "+1.5", "+8.2"), ("+17.1", "+14.3", "+20.1", "+10.3", "+23.8")),
      ("frontier: all_stack alarm - ActProbe alarm", "all_stack", "vs_actprobe",
       ("−1.8", "−4.2", "−0.2", "−3.6", "+0.1"), ("+7.1", "+5.6", "+9.7", "+1.3", "+12.6")),
      ("frontier: ActProbe alarm - STAC-Single alarm", "actprobe", "vs_stac_single",
       ("+3.5", "+2.1", "+6.2", "+1.7", "+5.6"), ("−5.6", "−8.3", "−4.2", "−11.3", "+0.2"))]
for lab, r, ref, ts, tu in FT:
    add(D7, f"§5.11 table 2 row {lab}", " ".join(ts) + " | " + " ".join(tu),
        fci(fr(r, "seen") + "/" + ref, ts) + fci(fr(r, "unseen") + "/" + ref, tu))
add(D7, "§5.11 table 2 row frontier all_gbt - SAFE-LSTM (pooled over 40 tasks)", "+0.5 [−2.5, +5.0]",
    [("+0.5", "FP/seen/all_gbt/vs_safe_lstm/primary"), ("−2.5", "FP/seen/all_gbt/vs_safe_lstm/primary_ci#0"),
     ("+5.0", "FP/seen/all_gbt/vs_safe_lstm/primary_ci#1")])
# bullets
add(D7, "§5.11 bullet 1 (L740-741)", "ours (+0.5, +0.2) > ActProbe (−1.4) > SAFE-MLP (−4.2 [−8.7, +0.2] [−8.3, +1.1]) > SAFE-LSTM (−8.0)",
    [("+0.5", m4("all_gbt", "seen") + "/d_stac_single_run25"), ("+0.2", m4("all_stack", "seen") + "/d_stac_single_run25"),
     ("−1.4", m4("actprobe", "seen") + "/d_stac_single_run25")] +
    ci(m4("safe_mlp", "seen") + "/d_stac_single_run25", ("−4.2", "−8.7", "+0.2", "−8.3", "+1.1")) +
    [("−8.0", m4("safe_lstm", "seen") + "/d_stac_single_run25")])
add(D7, "§5.11 bullet 1 (L741)", "only the SAFE-LSTM gap is resolved", [], status="match",
    rederived="vs STAC seen: ActProbe [−3.8,+1.2][−3.0,+0.1], SAFE-MLP [−8.7,+0.2][−8.3,+1.1], ours incl. 0; SAFE-LSTM [−12.8,−3.0][−13.0,−2.1]",
    locator="P/*/seen/all/mean4/d_stac_single_run25_*_ci")
add(D7, "§5.11 bullet 1 (L742)", "The development screen had said +0.2 for all_gbt", [("+0.2", float(SCREEN["all_gbt"]["mean_seen_d_run25"]))],
    src="results/method_own/screen.tsv", locator="all_gbt mean_seen_d_run25 = 0.233")
add(D7, "§5.11 bullet 2 (L743-744)", "500 scenes, 1,190 pairs; STAC-Single 60.7; all_gbt −0.7, all_stack −0.2, ActProbe −1.0, SAFE-LSTM −1.3, SAFE-MLP −4.3",
    [("500", "Rp/stac_single/all/n_scenes"), ("1,190", "Rp/stac_single/all/within25_pairs"), ("60.7", "Rp/stac_single/all/within25"),
     ("−0.7", "Rp/all_gbt/all/d_stac_single_within25"), ("−0.2", "Rp/all_stack/all/d_stac_single_within25"),
     ("−1.0", "Rp/actprobe/all/d_stac_single_within25"), ("−1.3", "Rp/safe_lstm/all/d_stac_single_within25"),
     ("−4.3", "Rp/safe_mlp/all/d_stac_single_within25")])
add(D7, "§5.11 bullet 2 (L744-745)", "the same episodes for every row; every interval including zero", [], status="match",
    rederived="same_ids_as_stac = true for all rows; scene and task intervals of d_stac_single_within25 include 0 for all_gbt, all_stack, actprobe, safe_lstm, safe_mlp (ens rows; seed-mean SAFE rows' task intervals exclude 0, not cited)",
    locator="Rp/*/all/same_ids_as_stac, d_stac_single_within25_*_ci")
drops = {r: get(f"Rp/{r}/all/all25") - get(f"Rp/{r}/all/within25") for r in ("stac_single", "all_gbt", "all_stack", "actprobe", "safe_lstm", "safe_mlp")}
add(D7, "§5.11 bullet 2 (L745-746)", "the drop from all same-task pairs to pairs inside a scene is 9 to 11 points for every detector", [],
    status="match", rederived=", ".join(f"{k} {v:.1f}" for k, v in drops.items()), locator="Rp/<row>/all/all25 - within25",
    note="SAFE-MLP 8.96 rounds to 9")
add(D7, "§5.11 bullet 2 (L746-747)", "On the locked scenes alone all_gbt is 4.7 below STAC-Single ([−10.3, +0.7]), on the others 1.1 above",
    [("−4.7", "Rp/all_gbt/locked/d_stac_single_within25"), ("−10.3", "Rp/all_gbt/locked/d_stac_single_within25_scene_ci#0"),
     ("+0.7", "Rp/all_gbt/locked/d_stac_single_within25_scene_ci#1"), ("1.1", "Rp/all_gbt/other/d_stac_single_within25")],
    note="interval is the scene-level one (task [−9.9, +1.9]); not labelled")
add(D7, "§5.11 bullet 3 (L748)", "−0.4 without it, +1.5 with it",
    [("−0.4", m4("all_gbt", "seen") + "/d_actprobe_paper"), ("+1.5", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper")])
add(D7, "§5.11 bullet 4 (L750-751)", "level (−0.5) and both about 3 points above the training-free alarm (+3.0 and +3.5)",
    [("−0.5", fr("all_gbt", "seen") + "/vs_actprobe/primary"), ("+3.0", fr("all_gbt", "seen") + "/vs_stac_single/primary"),
     ("+3.5", fr("actprobe", "seen") + "/vs_stac_single/primary")])
add(D7, "§5.11 bullet 4 (L751)", "the development screen had said +3.2 for all_gbt", [("+3.2", float(SCREEN["all_gbt"]["mean_seen_fr_primary"]))],
    src="results/method_own/screen.tsv", locator="all_gbt mean_seen_fr_primary = 3.196 (DR-M5 frontier)")
add(D7, "§5.11 bullet 4 (L751-752)", "At 5 % and 10 % realised loss: −0.4 and −0.7 against the ActProbe alarm",
    [("−0.4", fr("all_gbt", "seen") + "/vs_actprobe/at5"), ("−0.7", fr("all_gbt", "seen") + "/vs_actprobe/at10")])
add(D7, "§5.11 bullet 5 (L753-755)", "+7.3 over ActProbe; 37.5 % at a 15 % target (STAC-Single 16.1 %, all_gbt 20.3 %; per-task spread 42.0 against 21.7 and 26.0)",
    [("+7.3", fr("all_gbt", "unseen") + "/vs_actprobe/primary"), ("37.5", m4("actprobe", "unseen") + "/fpr"),
     ("16.1", m4("stac_single", "unseen") + "/fpr"), ("20.3", m4("all_gbt", "unseen") + "/fpr"),
     ("42.0", m4("actprobe", "unseen") + "/far_sd"), ("21.7", m4("stac_single", "unseen") + "/far_sd"),
     ("26.0", m4("all_gbt", "unseen") + "/far_sd")],
    note="fpr = pooled false-alarm rate on test successes (tau from the fold's val successes, alpha .15), mean of the four suites")
add(D7, "§5.11 bullet 5 (L756-757)", "Against the training-free alarm the unseen gain is +1.7 with a task-level interval that includes zero",
    [("+1.7", fr("all_gbt", "unseen") + "/vs_stac_single/primary"), ("−1.9", fr("all_gbt", "unseen") + "/vs_stac_single/primary_task_ci#0")])
add(D7, "§5.11 bullet 6 (L758-759)", "frontier of all_gbt over STAC-Single +5.2 against +2.6 (by fold: +5.8 against +3.0), same sign; over ActProbe +1.9 against −1.4, intervals including zero",
    [("+5.2", fr("all_gbt", "seen", "locked") + "/vs_stac_single/primary"), ("+2.6", fr("all_gbt", "seen", "other") + "/vs_stac_single/primary"),
     ("+5.8", fr("all_gbt", "seen", "lockfold") + "/vs_stac_single/primary"), ("+3.0", fr("all_gbt", "seen", "otherfolds") + "/vs_stac_single/primary"),
     ("+1.9", fr("all_gbt", "seen", "locked") + "/vs_actprobe/primary"), ("−1.4", fr("all_gbt", "seen", "other") + "/vs_actprobe/primary")],
    note="seen folds (protocol not named in the bullet); ActProbe intervals include 0 (locked [−3.6,+4.8][−2.4,+5.2], other [−3.2,+0.4][−3.1,+0.7]) - correct")
add(D7, "§5.11 bullet 7 (L760-762)", "SAFE-LSTM 8 to 11 points below the training-free score among same-task rollouts; +5.6 per suite, +0.5 pooled over 40 tasks",
    [("8", -get(m4("safe_lstm", "seen") + "/d_stac_single_run25")), ("11", -get(m4("safe_lstm", "unseen") + "/d_stac_single_run25")),
     ("+5.6", fr("all_gbt", "seen") + "/vs_safe_lstm/primary"), ("+0.5", "FP/seen/all_gbt/vs_safe_lstm/primary")],
    locator="P/safe_lstm/{seen,unseen}/all/mean4/d_stac_single_run25; F/seen/all/all_gbt/mean4/vs_safe_lstm; FP/seen/all_gbt/vs_safe_lstm",
    note="−8.0 (seen), −11.4 (unseen)")
add(D7, "§5.11 bullet 8 (L763)", "Variants scored on the own-rollout test folds so far: two (all_gbt, all_stack), once", [],
    status="match", rederived="RESULT.json rows of ours: stac_single, lookup (references), all_gbt, all_stack; one run (meta.resumed false); one RESULT.json, no other eval output dir",
    locator="panel keys; meta")
# verdict paragraph (numbers; verdict words in the Q47 rows)
add(D7, "§5.11 verdict Q47 (L765-770)", "(+2.0, task interval [−0.2, +4.4]); (+2.7 [+0.4, +4.9]); (+8.5, outside −2 to +5); (−0.5 and +3.0 [+1.7, +4.6]); (+7.3; +1.7); (+1.5); (−1.4; task interval [−3.0, +0.1])",
    [("+2.0", m4("all_gbt", "seen") + "/d_actprobe_run25"), ("−0.2", m4("all_gbt", "seen") + "/d_actprobe_run25_task_ci#0"),
     ("+4.4", m4("all_gbt", "seen") + "/d_actprobe_run25_task_ci#1"), ("+2.7", m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25"),
     ("+0.4", m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25_task_ci#0"), ("+4.9", m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25_task_ci#1"),
     ("+8.5", m4("all_gbt", "seen") + "/d_safe_lstm_run25"), ("−0.5", fr("all_gbt", "seen") + "/vs_actprobe/primary"),
     ("+3.0", fr("all_gbt", "seen") + "/vs_stac_single/primary"), ("+1.7", fr("all_gbt", "seen") + "/vs_stac_single/primary_task_ci#0"),
     ("+4.6", fr("all_gbt", "seen") + "/vs_stac_single/primary_task_ci#1"), ("+7.3", fr("all_gbt", "unseen") + "/vs_actprobe/primary"),
     ("+1.7", fr("all_gbt", "unseen") + "/vs_stac_single/primary"), ("+1.5", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper"),
     ("−1.4", m4("actprobe", "seen") + "/d_stac_single_run25"), ("−3.0", m4("actprobe", "seen") + "/d_stac_single_run25_task_ci#0"),
     ("+0.1", m4("actprobe", "seen") + "/d_stac_single_run25_task_ci#1")])
# §6 paragraph
add(D7, "§6 own-rollout paragraph (L782-786)",
    "same-task +0.5 [−1.1, +2.6]; +2.0 [−0.2, +4.4]; +8.5 [+3.7, +13.2]; pooled +1.5 [+0.4, +2.6]; decision −0.5 [−2.1, +1.4]; +3.0 [+1.7, +4.6]; +7.3 [+0.8, +13.2]",
    [("+0.5", m4("all_gbt", "seen") + "/d_stac_single_run25"), ("−1.1", m4("all_gbt", "seen") + "/d_stac_single_run25_task_ci#0"),
     ("+2.6", m4("all_gbt", "seen") + "/d_stac_single_run25_task_ci#1"), ("+2.0", m4("all_gbt", "seen") + "/d_actprobe_run25"),
     ("−0.2", m4("all_gbt", "seen") + "/d_actprobe_run25_task_ci#0"), ("+4.4", m4("all_gbt", "seen") + "/d_actprobe_run25_task_ci#1"),
     ("+8.5", m4("all_gbt", "seen") + "/d_safe_lstm_run25"), ("+3.7", m4("all_gbt", "seen") + "/d_safe_lstm_run25_task_ci#0"),
     ("+13.2", m4("all_gbt", "seen") + "/d_safe_lstm_run25_task_ci#1"), ("+1.5", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper"),
     ("+0.4", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper_task_ci#0"), ("+2.6", m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper_task_ci#1"),
     ("−0.5", fr("all_gbt", "seen") + "/vs_actprobe/primary"), ("−2.1", fr("all_gbt", "seen") + "/vs_actprobe/primary_task_ci#0"),
     ("+1.4", fr("all_gbt", "seen") + "/vs_actprobe/primary_task_ci#1"), ("+3.0", fr("all_gbt", "seen") + "/vs_stac_single/primary"),
     ("+1.7", fr("all_gbt", "seen") + "/vs_stac_single/primary_task_ci#0"), ("+4.6", fr("all_gbt", "seen") + "/vs_stac_single/primary_task_ci#1"),
     ("+7.3", fr("all_gbt", "unseen") + "/vs_actprobe/primary"), ("+0.8", fr("all_gbt", "unseen") + "/vs_actprobe/primary_task_ci#0"),
     ("+13.2", fr("all_gbt", "unseen") + "/vs_actprobe/primary_task_ci#1")])
add(D7, "§6 own-rollout paragraph (L786-787)", "(Development screen, §5.9: +0.2 same-task, +3.0 [+1.7, +4.3] decision value.)",
    [("+0.2", float(SCREEN["all_gbt"]["mean_seen_d_run25"])), ("+3.0", float(SCREEN["all_gbt"]["mean_seen_d_dec10"])),
     ("+1.7", float(SCREEN["all_gbt"]["mean_seen_d_dec10_lo"])), ("+4.3", float(SCREEN["all_gbt"]["mean_seen_d_dec10_hi"]))],
    src="results/method_own/screen.tsv", locator="all_gbt mean_seen_d_run25, mean_seen_d_dec10(_lo/_hi)", status="ambiguous",
    note="numbers match, but +3.0 [+1.7, +4.3] is the fixed 10 % budget value; the test-fold numbers next to it are DR-M5 frontier values; the development frontier is +3.2 [+1.4, +5.2] (mean_seen_fr_primary), as §5.11 bullet 4 says")

# ===================================================================== REPORT.md §0
DR = "REPORT.md"
add(DR, "§0 own-rollout bullet (L56-57)", "boosted model 73.0, training-free 72.5, ActProbe 71.1, SAFE-MLP 68.3, SAFE-LSTM 64.5",
    [("73.0", m4("all_gbt", "seen") + "/run25"), ("72.5", m4("stac_single", "seen") + "/run25"), ("71.1", m4("actprobe", "seen") + "/run25"),
     ("68.3", m4("safe_mlp", "seen") + "/run25"), ("64.5", m4("safe_lstm", "seen") + "/run25")])
add(DR, "§0 own-rollout bullet (L57-58)", "+0.5 [−1.1, +2.6] over training-free, +2.0 [−0.2, +4.4] over ActProbe and +8.5 [+3.7, +13.2] over SAFE-LSTM (task-level intervals)",
    ci(m4("all_gbt", "seen") + "/d_stac_single_run25", ("+0.5", None, None, "−1.1", "+2.6")) +
    ci(m4("all_gbt", "seen") + "/d_actprobe_run25", ("+2.0", None, None, "−0.2", "+4.4")) +
    ci(m4("all_gbt", "seen") + "/d_safe_lstm_run25", ("+8.5", None, None, "+3.7", "+13.2")))
add(DR, "§0 own-rollout bullet (L58-59)", "inside a scene every detector is within 1.3 points of the training-free score except SAFE-MLP (−4.3, interval including zero)",
    [("1.3", abs(get("Rp/safe_lstm/all/d_stac_single_within25"))), ("−4.3", "Rp/safe_mlp/all/d_stac_single_within25")],
    note="all_gbt −0.7, all_stack −0.2, ActProbe −1.0, SAFE-LSTM −1.30; SAFE-MLP intervals [−9.4, +0.7] [−7.5, +0.7] include 0")
add(DR, "§0 own-rollout bullet (L59-60)", "Pooled metric with the explicit prior: 85.4 against 83.9 for ActProbe (+1.5 [+0.4, +2.6])",
    [("85.4", m4("all_gbt", "seen") + "/paper_prior"), ("83.9", m4("actprobe", "seen") + "/paper")] +
    ci(m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper", ("+1.5", None, None, "+0.4", "+2.6")),
    note="83.9 is ActProbe without a prior (its own prior-adjusted value is 83.8)")
add(DR, "§0 own-rollout bullet (L60-62)", "level with ActProbe's alarm on seen tasks (−0.5 [−2.1, +1.4]), 3.0 [+1.7, +4.6] above the training-free alarm; on unseen tasks +7.3 [+0.8, +13.2]; 37.5 % false alarms at a 15 % target",
    fci(fr("all_gbt", "seen") + "/vs_actprobe", ("−0.5", None, None, "−2.1", "+1.4")) +
    fci(fr("all_gbt", "seen") + "/vs_stac_single", ("3.0", None, None, "+1.7", "+4.6")) +
    fci(fr("all_gbt", "unseen") + "/vs_actprobe", ("+7.3", None, None, "+0.8", "+13.2")) + [("37.5", m4("actprobe", "unseen") + "/fpr")])
add(DR, "§0 own-rollout bullet (L62-64)", "No deployable variant - raw action chunks, hidden-state dynamics, proprioceptive events - is above the training-free score among same-task rollouts or inside a scene (development screen and test folds agree)",
    [], status="ambiguous", src="RESULT.json; results/method_own/screen.tsv",
    rederived="test folds scored only all_gbt / all_stack (+0.5 / +0.2 same-task above STAC-Single as points, intervals incl. 0; inside a scene −0.7 / −0.2); the listed variant families were scored on development data only",
    locator="panel keys; screen.tsv", note="'test folds agree' covers only the two promoted variants; 'not above' holds as 'not resolved above'")

# ===================================================================== paper/M/draft.md
DM = "paper/M/draft.md"
add(DM, "abstract (L32)", "4,000 episodes, one test run", [], status="ambiguous",
    rederived="4,000 campaign-1 test-fold episodes; the matched-pair numbers use 2,000 further campaign-2 replicates", locator="folds; run.log")
add(DM, "abstract (L33-36)", "1.5 points ahead (task-level interval [+0.4, +2.6]), level among same-task (+2.0 [−0.2, +4.4]) and in decision value on seen tasks (−0.5 [−2.1, +1.4]), 8.5 points ahead of SAFE-LSTM",
    ci(m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper", ("1.5", None, None, "+0.4", "+2.6")) +
    ci(m4("all_gbt", "seen") + "/d_actprobe_run25", ("+2.0", None, None, "−0.2", "+4.4")) +
    fci(fr("all_gbt", "seen") + "/vs_actprobe", ("−0.5", None, None, "−2.1", "+1.4")) +
    [("8.5", m4("all_gbt", "seen") + "/d_safe_lstm_run25")])
add(DM, "abstract (L36)", "no learned detector is above the training-free score there", [], status="ambiguous",
    rederived="all_gbt +0.5 [−1.1, +2.6], all_stack +0.2 (points above; not resolved); ActProbe −1.4, SAFE-MLP −4.2, SAFE-LSTM −8.0",
    locator="P/*/seen/all/mean4/d_stac_single_run25", note="as rounds/07 §5.11 conclusion: true as 'not resolved above'")
add(DM, "§5 Open, Done bullet (L116-117)", "73.0, training-free 72.5, ActProbe 71.1, SAFE-MLP 68.3, SAFE-LSTM 64.5",
    [("73.0", m4("all_gbt", "seen") + "/run25"), ("72.5", m4("stac_single", "seen") + "/run25"), ("71.1", m4("actprobe", "seen") + "/run25"),
     ("68.3", m4("safe_mlp", "seen") + "/run25"), ("64.5", m4("safe_lstm", "seen") + "/run25")])
add(DM, "§5 Open, Done bullet (L118-120)", "85.4 against 83.9; −0.5; +3.0 [+1.7, +4.6]; +7.3 [+0.8, +13.2]",
    [("85.4", m4("all_gbt", "seen") + "/paper_prior"), ("83.9", m4("actprobe", "seen") + "/paper"),
     ("−0.5", fr("all_gbt", "seen") + "/vs_actprobe/primary")] +
    fci(fr("all_gbt", "seen") + "/vs_stac_single", ("+3.0", None, None, "+1.7", "+4.6")) +
    fci(fr("all_gbt", "unseen") + "/vs_actprobe", ("+7.3", None, None, "+0.8", "+13.2")))
add(DM, "§5 Open, Done bullet (L120)", "Inside a scene nothing is above the training-free score", [], status="match",
    rederived="matched pairs d STAC: all_gbt −0.7, all_stack −0.2, ActProbe −1.0, SAFE-LSTM −1.3, SAFE-MLP −4.3 (all points below)",
    locator="Rp/*/all/d_stac_single_within25")
add(DM, "§5 Open, Done bullet (L120-121)", "Development screen before it (Q38, Q41): +3.0 [+1.7, +4.3] decision value, no same-task gain",
    [("+3.0", float(SCREEN["all_gbt"]["mean_seen_d_dec10"])), ("+1.7", float(SCREEN["all_gbt"]["mean_seen_d_dec10_lo"])),
     ("+4.3", float(SCREEN["all_gbt"]["mean_seen_d_dec10_hi"]))], src="results/method_own/screen.tsv",
    locator="all_gbt mean_seen_d_dec10", status="ambiguous",
    note="fixed 10 % budget value, next to frontier numbers of the test folds; development frontier +3.2 [+1.4, +5.2]")
tw = {k: float(SCREEN[k]["mean_seen_d_run25"]) for k in SCREEN if k.startswith("replicate_twin")}
add(DM, "§5 Open, Done bullet (L121-122)", "+9 to +15 points of same-task AUROC for rollouts of a twin scene", [], status="ambiguous",
    src="results/method_own/screen.tsv", locator="replicate_twin_* mean_seen_d_run25",
    rederived=", ".join(f"{k} {v:+.1f}" for k, v in tw.items()),
    note="+8.8 to +14.8 holds for the twin rows composed with STAC (and m2 / m4 plain); the plain m1 twin row is +3.4")

# ===================================================================== rounds/08 §0
D8 = "rounds/08/REPORT.md"
add(D8, "§0 update 2026-11-21 (L23-25)", "ActProbe 71.1, SAFE-LSTM 64.5, training-free 72.5, raw-signal model 73.0 (+2.0 [−0.2, +4.4] over ActProbe)",
    [("71.1", m4("actprobe", "seen") + "/run25"), ("64.5", m4("safe_lstm", "seen") + "/run25"), ("72.5", m4("stac_single", "seen") + "/run25"),
     ("73.0", m4("all_gbt", "seen") + "/run25")] + ci(m4("all_gbt", "seen") + "/d_actprobe_run25", ("+2.0", None, None, "−0.2", "+4.4")))
add(D8, "§0 update 2026-11-21 (L25)", "decision value level with ActProbe on seen tasks", [("−0.5", fr("all_gbt", "seen") + "/vs_actprobe/primary")],
    rederived="−0.5 [−2.1, +1.4]", status="match")

# ===================================================================== predictions.tsv Q47 outcome
DP = "predictions.tsv"
add(DP, "Q47 outcome (a)", "all_gbt 73.0, ActProbe 71.1 / 70.3, SAFE-LSTM 64.5, STAC-Single 72.5; +2.0 [−1.0, +4.7] [−0.2, +4.4]; +2.7 [−0.1, +5.3] [+0.4, +4.9]; +8.5 [+3.9, +13.1] [+3.7, +13.2]",
    [("73.0", m4("all_gbt", "seen") + "/run25"), ("71.1", m4("actprobe", "seen") + "/run25"), ("70.3", m4("actprobe_seedmean", "seen") + "/run25"),
     ("64.5", m4("safe_lstm", "seen") + "/run25"), ("72.5", m4("stac_single", "seen") + "/run25")] +
    ci(m4("all_gbt", "seen") + "/d_actprobe_run25", ("+2.0", "−1.0", "+4.7", "−0.2", "+4.4")) +
    ci(m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25", ("+2.7", "−0.1", "+5.3", "+0.4", "+4.9")) +
    ci(m4("all_gbt", "seen") + "/d_safe_lstm_run25", ("+8.5", "+3.9", "+13.1", "+3.7", "+13.2")))
add(DP, "Q47 outcome (b)", "−0.5 [−2.7, +1.1] [−2.1, +1.4] seen, +7.3 [+5.7, +9.9] [+0.8, +13.2] unseen; 37.5 %; +3.0 [+1.9, +4.9] [+1.7, +4.6] seen, +1.7 [+0.0, +3.1] [−1.9, +4.4] unseen",
    fci(fr("all_gbt", "seen") + "/vs_actprobe", ("−0.5", "−2.7", "+1.1", "−2.1", "+1.4")) +
    fci(fr("all_gbt", "unseen") + "/vs_actprobe", ("+7.3", "+5.7", "+9.9", "+0.8", "+13.2")) + [("37.5", m4("actprobe", "unseen") + "/fpr")] +
    fci(fr("all_gbt", "seen") + "/vs_stac_single", ("+3.0", "+1.9", "+4.9", "+1.7", "+4.6")) +
    fci(fr("all_gbt", "unseen") + "/vs_stac_single", ("+1.7", "+0.0", "+3.1", "−1.9", "+4.4")))
add(DP, "Q47 outcome (c)", "all_gbt with prior 85.4 against ActProbe 83.9: +1.5 [+0.2, +2.8] [+0.4, +2.6]",
    [("85.4", m4("all_gbt", "seen") + "/paper_prior"), ("83.9", m4("actprobe", "seen") + "/paper")] +
    ci(m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper", ("+1.5", "+0.2", "+2.8", "+0.4", "+2.6")))
add(DP, "Q47 outcome (d)", "1,190 pairs, 500 scenes, STAC-Single (60.7): all_gbt −0.7, all_stack −0.2, ActProbe −1.0, SAFE-LSTM −1.3, intervals including zero",
    [("1,190", "Rp/stac_single/all/within25_pairs"), ("500", "Rp/stac_single/all/n_scenes"), ("60.7", "Rp/stac_single/all/within25"),
     ("−0.7", "Rp/all_gbt/all/d_stac_single_within25"), ("−0.2", "Rp/all_stack/all/d_stac_single_within25"),
     ("−1.0", "Rp/actprobe/all/d_stac_single_within25"), ("−1.3", "Rp/safe_lstm/all/d_stac_single_within25")])
add(DP, "Q47 outcome (e)", "+5.8 against +3.0 by fold, +5.2 against +2.6 by episode (seen); +0.9 against +1.9 and +2.4 against +1.2 (unseen)",
    [("+5.8", fr("all_gbt", "seen", "lockfold") + "/vs_stac_single/primary"), ("+3.0", fr("all_gbt", "seen", "otherfolds") + "/vs_stac_single/primary"),
     ("+5.2", fr("all_gbt", "seen", "locked") + "/vs_stac_single/primary"), ("+2.6", fr("all_gbt", "seen", "other") + "/vs_stac_single/primary"),
     ("+0.9", fr("all_gbt", "unseen", "lockfold") + "/vs_stac_single/primary"), ("+1.9", fr("all_gbt", "unseen", "otherfolds") + "/vs_stac_single/primary"),
     ("+2.4", fr("all_gbt", "unseen", "locked") + "/vs_stac_single/primary"), ("+1.2", fr("all_gbt", "unseen", "other") + "/vs_stac_single/primary")],
    note="unseen pairs are by fold then by episode (not labelled)")
add(DP, "Q47 outcome (f)", "−1.4 [−3.8, +1.2] [−3.0, +0.1] (seed mean −2.1 [−4.4, +0.4] [−3.8, −0.6])",
    ci(m4("actprobe", "seen") + "/d_stac_single_run25", ("−1.4", "−3.8", "+1.2", "−3.0", "+0.1")) +
    ci(m4("actprobe_seedmean", "seen") + "/d_stac_single_run25", ("−2.1", "−4.4", "+0.4", "−3.8", "−0.6")))
add(DP, "Q47 outcome header", "run token 928f258, results 8ba88e8; 90 retrained baseline runs complete", [], status="ambiguous",
    rederived="token 928f258 = meta.token; 90 runs complete; commit 8ba88e8 adds only e3c_report.md + JOURNAL.md: RESULT.json and scores/ are git-ignored (results/ in .gitignore) and in no commit",
    locator="git show --stat 8ba88e8; git ls-files results/method_own/eval",
    note="'results 8ba88e8' does not version the ground-truth file; RESULT.json md5 141736ea60c79b442c358b9d3b4c8cb6 at audit time")

# ===================================================================== results.tsv
DT_ = "results.tsv"
add(DT_, "row own_rollouts_test_evaluation_all_gbt key_metric",
    "73.0 / 72.5 / 71.1 / 68.3 / 64.5; +2.0 [−0.2, +4.4]; +8.5 [+3.7, +13.2]; +0.5 [−1.1, +2.6]; 85.4 vs 83.9 (+1.5 [+0.4, +2.6]); −0.5 [−2.1, +1.4] seen, +7.3 [+0.8, +13.2] unseen; +3.0 [+1.7, +4.6] seen",
    [("73.0", m4("all_gbt", "seen") + "/run25"), ("72.5", m4("stac_single", "seen") + "/run25"), ("71.1", m4("actprobe", "seen") + "/run25"),
     ("68.3", m4("safe_mlp", "seen") + "/run25"), ("64.5", m4("safe_lstm", "seen") + "/run25")] +
    ci(m4("all_gbt", "seen") + "/d_actprobe_run25", ("+2.0", None, None, "−0.2", "+4.4")) +
    ci(m4("all_gbt", "seen") + "/d_safe_lstm_run25", ("+8.5", None, None, "+3.7", "+13.2")) +
    ci(m4("all_gbt", "seen") + "/d_stac_single_run25", ("+0.5", None, None, "−1.1", "+2.6")) +
    [("85.4", m4("all_gbt", "seen") + "/paper_prior"), ("83.9", m4("actprobe", "seen") + "/paper")] +
    ci(m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper", ("+1.5", None, None, "+0.4", "+2.6")) +
    fci(fr("all_gbt", "seen") + "/vs_actprobe", ("−0.5", None, None, "−2.1", "+1.4")) +
    fci(fr("all_gbt", "unseen") + "/vs_actprobe", ("+7.3", None, None, "+0.8", "+13.2")) +
    fci(fr("all_gbt", "seen") + "/vs_stac_single", ("+3.0", None, None, "+1.7", "+4.6")))
add(DT_, "row own_rollouts_test_evaluation_all_gbt n_episodes", "4000", [], status="ambiguous",
    rederived="4,000 campaign-1 test-fold episodes + 2,000 campaign-2 replicates used by the matched-pair panel (6,000 read)", locator="folds; run.log")
add(DT_, "row own_rollouts_test_evaluation_all_gbt description", "including the 2,160 locked episodes", [], status="ambiguous",
    rederived="2,160 = 1,440 test-fold (campaign 1) + 720 campaign-2 replicates", locator="cache/e3/protocol/lock.json")
add(DT_, "row own_rollouts_test_evaluation_all_gbt description", "Q47: (a) fails, (b) seen holds / unseen fails, (c)-(f) hold", [],
    status="match", rederived="same as my mechanical reading of Q47 (see the Q47 verdict rows)", locator="predictions.tsv Q47")

# ===================================================================== Q47 verdict words (mechanical, registered text)
g = lambda p: get(p)  # noqa: E731
a_ens, a_ens_t = g(m4("all_gbt", "seen") + "/d_actprobe_run25"), g(m4("all_gbt", "seen") + "/d_actprobe_run25_task_ci")
a_sm, a_sm_t = g(m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25"), g(m4("all_gbt", "seen") + "/d_actprobe_seedmean_run25_task_ci")
a_sl, a_sl_t = g(m4("all_gbt", "seen") + "/d_safe_lstm_run25"), g(m4("all_gbt", "seen") + "/d_safe_lstm_run25_task_ci")
inc0 = lambda c: c[0] <= 0 <= c[1]  # noqa: E731
VER = []
VER.append(("(a)", "fails (SAFE-LSTM part outside; ActProbe part holds vs ensemble, fails vs seed mean)",
            f"registered: all_gbt - ActProbe in [-1, +5] and - SAFE-LSTM in [-2, +5], task intervals incl. 0. ens {a_ens:+.2f} "
            f"[{a_ens_t[0]:+.2f}, {a_ens_t[1]:+.2f}] -> in range, incl. 0: holds; seed mean {a_sm:+.2f} [{a_sm_t[0]:+.2f}, {a_sm_t[1]:+.2f}] "
            f"-> excl. 0: fails; SAFE-LSTM {a_sl:+.2f} [{a_sl_t[0]:+.2f}, {a_sl_t[1]:+.2f}] -> outside, excl. 0: fails. Part (a) fails",
            "match", "own independent-per-suite task bootstrap gives the same zero-inclusion pattern (ens [−0.23, +4.00]; seed mean [+0.40, +4.73])"))
b = {k: (g(fr("all_gbt", p) + f"/{k}/primary"), g(fr("all_gbt", p) + f"/{k}/primary_scene_ci"), g(fr("all_gbt", p) + f"/{k}/primary_task_ci"))
     for p in ("seen", "unseen") for k in ("vs_actprobe", "vs_stac_single") for _ in [0]} if False else None
bs = {}
for p in ("seen", "unseen"):
    for k in ("vs_actprobe", "vs_stac_single"):
        bs[(p, k)] = (g(fr("all_gbt", p) + f"/{k}/primary"), g(fr("all_gbt", p) + f"/{k}/primary_scene_ci"), g(fr("all_gbt", p) + f"/{k}/primary_task_ci"))
txt = "; ".join(f"{p} {k}: {v[0]:+.2f} scene [{v[1][0]:+.2f}, {v[1][1]:+.2f}] task [{v[2][0]:+.2f}, {v[2][1]:+.2f}]" for (p, k), v in bs.items())
VER.append(("(b)", "holds on the seen folds, fails on the unseen folds",
            "registered: vs ActProbe alarm in [-2, +4] incl. 0; vs STAC alarm in [+1, +5] excl. 0. " + txt +
            ". Seen: both parts hold; unseen: vs ActProbe +7.3 > +4 fails; vs STAC +1.7 in range but task interval incl. 0 (scene interval excl. 0 by 0.002)",
            "match", "the registered text names no interval level; with the scene-level interval the unseen STAC part would hold (its ActProbe part fails anyway)"))
c_ = g(m4("all_gbt", "seen") + "/d_actprobe_paper_prior_vs_paper")
VER.append(("(c)", "holds", f"registered: within +-2 of ActProbe. all_gbt with prior - ActProbe (no prior) = {c_:+.3f}; against ActProbe's own prior-adjusted 83.84: "
            f"{g(m4('all_gbt', 'seen') + '/paper_prior') - g(m4('actprobe', 'seen') + '/paper_prior'):+.3f}", "match", ""))
dd = {r: g(f"Rp/{r}/all/d_stac_single_within25") for r in ("all_gbt", "all_stack", "actprobe", "safe_lstm")}
VER.append(("(d)", "holds", "registered: all four within 3 points of STAC-Single: " + ", ".join(f"{k} {v:+.2f}" for k, v in dd.items()), "match", ""))
e_ = [g(fr("all_gbt", p, v) + "/vs_stac_single/primary") for p in ("seen", "unseen") for v in ("lockfold", "otherfolds", "locked", "other")]
VER.append(("(e)", "holds", "registered: locked folds agree in sign with the other folds for (b) vs STAC: seen lockfold/otherfolds "
            f"{e_[0]:+.2f}/{e_[1]:+.2f}, unseen {e_[4]:+.2f}/{e_[5]:+.2f} (by episode: {e_[2]:+.2f}/{e_[3]:+.2f}, {e_[6]:+.2f}/{e_[7]:+.2f})", "match", ""))
f_ = (g(m4("actprobe", "seen") + "/d_stac_single_run25"), g(m4("actprobe_seedmean", "seen") + "/d_stac_single_run25"))
VER.append(("(f)", "holds on the point estimate", f"registered: ActProbe below STAC-Single, seen mean: ens {f_[0]:+.2f}, seed mean {f_[1]:+.2f}; no range registered", "match", ""))
for part, word, der, st, note in VER:
    add(DP, f"Q47 verdict {part}", word, [], src="predictions.tsv Q47 prediction column; RESULT.json", locator="registered text vs RESULT.json",
        status=st, rederived=der, note=note)
add(DP, "Q47 verdict, hypothesis summary",
    "Hypothesis refuted for SAFE (4-8 points below our variants and the training-free score among same-task rollouts) and for the decision rule on unseen tasks; stands for ActProbe among same-task rollouts and in decision value on seen tasks",
    [], status="ambiguous",
    rederived=f"SAFE gaps: SAFE-MLP vs STAC −4.2 [−8.3, +1.1] (not resolved), vs all_gbt −4.8 [−8.5, −0.5]; SAFE-LSTM vs STAC −8.0, vs all_gbt −8.5, vs all_stack −8.2: range 4.2-8.5. "
    f"ActProbe same-task: vs ens +2.0 [−0.2, +4.4] (level) but vs seed mean +2.7 [+0.4, +4.9] (resolved)",
    locator="P/*/seen/all/mean4/d_*_run25", note="'stands for ActProbe among same-task rollouts' holds against the seed ensemble only; "
    "'4-8 points' is 4.2-8.5 and the SAFE-MLP gap to the training-free score is not resolved")
add(D7, "§5.11 verdict Q47 (L765-772), verdict words", "(a) fails; (b) holds seen / fails unseen; (c)-(e) hold; (f) holds on the point estimate; hypothesis refuted for SAFE and unseen decision rule, stands for ActProbe same-task and seen decision value",
    [], status="ambiguous", src="predictions.tsv Q47; RESULT.json", locator="as the predictions.tsv Q47 verdict rows",
    rederived="part words (a)-(f) agree with my mechanical reading; the summary sentence as in the predictions.tsv row",
    note="same remark as the predictions.tsv summary: 'stands for ActProbe among same-task rollouts' only against the seed ensemble (seed mean +2.7 [+0.4, +4.9])")
add(D7, "§5.11 conclusion (L707-709)", "level with ActProbe among same-task rollouts", [("+2.0", m4("all_gbt", "seen") + "/d_actprobe_run25")],
    status="ambiguous", rederived="vs ens +2.0 [−0.2, +4.4]; vs seed mean +2.7 [+0.4, +4.9] (excludes 0)",
    note="'level' depends on the ens / seed-mean choice the prediction did not fix")

out = RUN / "scratch/audit7b/partA_l1_rows.json"
out.write_text(json.dumps(ROWS, indent=1))
from collections import Counter  # noqa: E402
print(len(ROWS), Counter(r["match"] for r in ROWS))
for r in ROWS:
    if r["match"] != "match":
        print(r["id"], r["document"], r["location"], r["match"], "|", r["note"][:300])
