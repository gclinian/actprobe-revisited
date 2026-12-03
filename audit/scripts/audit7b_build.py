"""[exp-Audit7b] Assemble results/audit/round-07b.csv from
  scratch/audit7b/partA_l1_rows.json   (level 1 + verdict + statement rows, scripts/audit7b_l1_check.py)
  scratch/audit7b/l2_values.json, l2_boot.json, l2_boot2.json   (level 2, scripts/audit7b_l2.py, audit7b_l2_boot2.py)
  method-check rows (below; evidence gathered by the commands listed in results/audit/round-07b.md §4)
  scratch/audit7b/partB_rows.csv       (Part B, scripts/audit7b_partB*.py)
and print totals. Columns: those of results/audit/round-07.csv + level + part."""
import csv
import json
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
S = RUN / "scratch/audit7b"
R = json.load(open(RUN / "results/method_own/eval/RESULT.json"))
P, F, Rp = R["panel"], R["frontier"], R["replicate"]
V = json.load(open(S / "l2_values.json"))
B1 = json.load(open(S / "l2_boot.json"))
B2 = json.load(open(S / "l2_boot2.json"))
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
COLS = ["id", "document", "location", "quoted", "source_file", "source_locator", "rederived", "match", "note", "level", "part"]
rows = json.load(open(S / "partA_l1_rows.json"))
n = len(rows)
TOL = 0.05     # own vs RESULT.json, points; the printed precision is 0.1


def nid():
    global n
    n += 1
    return f"A7b-{n:03d}"


def l2(doc, loc, quoted, own, res, text_ok=True, note="", locator="", src="results/method_own/eval/scores/*.npz + valid records (own code); RESULT.json"):
    d = max(abs(a - b) for a, b in zip(own, res))
    st = "match" if d < TOL and text_ok else "wrong"
    rows.append(dict(id=nid(), document=doc, location=loc, quoted=quoted, source_file=src, source_locator=locator,
                     rederived="own " + ", ".join(f"{x:.3f}" for x in own) + " | RESULT " + ", ".join(f"{x:.3f}" for x in res)
                     + f" | max |own - RESULT| = {d:.1e}", match=st, note=note, level=2, part="A"))


D7 = "rounds/07/REPORT.md"
TXT = {("all_gbt", "seen"): "73.0", ("all_gbt", "unseen"): "73.1", ("all_stack", "seen"): "72.7", ("all_stack", "unseen"): "72.9",
       ("stac_single", "seen"): "72.5", ("stac_single", "unseen"): "72.6", ("actprobe", "seen"): "71.1", ("actprobe", "unseen"): "70.5",
       ("safe_mlp", "seen"): "68.3", ("safe_mlp", "unseen"): "66.3", ("safe_lstm", "seen"): "64.5", ("safe_lstm", "unseen"): "61.1",
       ("actprobe_seedmean", "seen"): "70.3", ("actprobe_seedmean", "unseen"): "71.1"}
for (r, prot), t in TXT.items():
    if r.endswith("seedmean"):
        own = [V[f"run25/{r}/{prot}"]["mean4"]]
        res = [P[r][prot]["all"]["mean4"]["run25"]]
        q = f"same-task AUROC q .25, {prot}, four-suite mean = mean over seeds of per-seed values: {t}"
    else:
        own = [V[f"run25/{r}/{prot}"]["per_suite"][s] for s in SUITES] + [V[f"run25/{r}/{prot}"]["mean4"]]
        res = [P[r][prot]["all"][s]["run25"] for s in SUITES] + [P[r][prot]["all"]["mean4"]["run25"]]
        q = f"same-task AUROC q .25, {prot}: four suites (L10, spatial, goal, object) and mean {t}"
    l2(D7, f"§5.11 table 1, {r} {prot} (level 2)", q, own, res, text_ok=f"{own[-1]:.1f}" == t,
       locator=f"panel/{r}/{prot}/all/<suite>/run25, mean4/run25")
for r, t, tp in (("all_gbt", "83.6", "85.4"), ("stac_single", "78.7", "83.6"), ("actprobe", "83.9", "83.8"),
                 ("all_stack", "82.4", "84.9"), ("safe_lstm", "79.4", "79.7"), ("safe_mlp", "81.2", "80.1")):
    own = [V[f"paper/{r}/seen"]["mean4"], V[f"paper_prior/{r}/seen"]["mean4"]]
    res = [P[r]["seen"]["all"]["mean4"]["paper"], P[r]["seen"]["all"]["mean4"]["paper_prior"]]
    l2(D7, f"§5.11 table 1, {r} pooled metric seen (level 2)", f"pooled metric seen {t} (with task prior {tp})", own, res,
       text_ok=(f"{own[0]:.1f}" == t and f"{own[1]:.1f}" == tp),
       note="prior-adjusted scores are NOT saved; own Platt fit (own Newton logistic regression, C = 1e6 equivalent) on each fold's val, task prior from train (Laplace), as defined in e3_eval.with_prior",
       locator=f"panel/{r}/seen/all/mean4/paper, paper_prior")
for r, t in (("stac_single", "60.7"), ("all_gbt", "−0.7"), ("actprobe", "−1.0"), ("safe_lstm", "−1.3"), ("all_stack", "−0.2"), ("safe_mlp", "−4.3")):
    m = V[f"matched/{r}/all"]
    ms = V["matched/stac_single/all"]
    if r == "stac_single":
        own, res = [m["within"][0], m["within"][1], m["n_scenes"]], [Rp[r]["all"]["within25"], Rp[r]["all"]["within25_pairs"], Rp[r]["all"]["n_scenes"]]
        ok = f"{own[0]:.1f}" == t and own[1] == 1190 and own[2] == 500
        q = "matched pairs inside a scene, STAC-Single 60.7, 1,190 pairs, 500 scenes"
    else:
        own = [m["within"][0] - ms["within"][0], m["within"][1]]
        res = [Rp[r]["all"]["d_stac_single_within25"], Rp[r]["all"]["within25_pairs"]]
        ok = f"{own[0]:+.1f}".replace("-", "−") == t
        q = f"matched pairs inside a scene, {r} − STAC-Single {t}"
    l2(D7, f"§5.11 bullet 2, matched pairs {r} (level 2)", q, own, res, text_ok=ok,
       note="exact replicate set E re-derived from the store's scene arrays (seed 1 kept only as an exact twin of seed 0)",
       locator=f"replicate/{r}/all/within25 (pairs), d_stac_single_within25")
for r, t in (("actprobe", "37.5"), ("stac_single", "16.1"), ("all_gbt", "20.3")):
    a = V[f"alarms/{r}/unseen"]
    own, res = [a["fpr"], a["far_sd"]], [P[r]["unseen"]["all"]["mean4"]["fpr"], P[r]["unseen"]["all"]["mean4"]["far_sd"]]
    l2(D7, f"§5.11 bullet 5, false alarms {r} unseen (level 2)", f"false-alarm rate at the 15 % target, unseen: {t} % (and per-task spread)",
       own, res, text_ok=f"{own[0]:.1f}" == t, locator=f"panel/{r}/unseen/all/mean4/fpr, far_sd",
       note="own conformal threshold on each fold's val successes (all suites, alpha .15), alarms on test successes; per suite, mean of four")
for nm, t, prot in (("all_gbt-actprobe", "−0.5", "seen"), ("all_gbt-stac_single", "+3.0", "seen"), ("all_gbt-actprobe", "+7.3", "unseen"),
                    ("all_gbt-stac_single", "+1.7", "unseen"), ("all_gbt-safe_lstm", "+5.6", "seen"), ("actprobe-stac_single", "+3.5", "seen")):
    a, b = nm.split("-")
    d = V[f"frontier_diff/{a}-{b}/{prot}"]
    x = F[prot]["all"][a]["mean4"][f"vs_{b}"]
    own, res = [d["primary"], d["at5"], d["at10"]], [x["primary"], x["at5"], x["at10"]]
    l2(D7, f"§5.11 table 2, frontier {a} − {b} {prot} (level 2, project rule library)", f"frontier 3-12 % {t} (with at 5 %, at 10 %)",
       own, res, text_ok=f"{own[0]:+.1f}".replace("-", "−") == t, locator=f"frontier/{prot}/all/{a}/mean4/vs_{b}",
       note="point estimate (draw 0) from saved scores with an own driver (folds restricted to suite, per-suite curves, mean of four); "
            "rule grid, timer, alarm threshold and budget selection from src/method_own/{frontier,decision}.py + scripts/opv_analysis2.py (not re-implemented)")
for r, prot, t in (("all_gbt", "seen", "64.1"), ("actprobe", "seen", "64.6"), ("stac_single", "seen", "61.0"), ("gate_timer", "seen", "43.4"),
                   ("all_gbt", "unseen", "57.2"), ("actprobe", "unseen", "49.9"), ("stac_single", "unseen", "55.5"), ("safe_lstm", "seen", "58.4")):
    own = [V[f"frontier_level/{r}/{prot}"]["per_suite"][s] for s in SUITES] + [V[f"frontier_level/{r}/{prot}"]["mean4"]]
    res = [F[prot]["all"][r][s]["level"] for s in SUITES] + [F[prot]["all"][r]["mean4"]["level"]]
    l2(D7, f"§5.11 table 1, frontier level {r} {prot} (level 2, project rule library)", f"decision frontier level {t}", own, res,
       text_ok=f"{own[-1]:.1f}" == t, locator=f"frontier/{prot}/all/{r}/<suite>/level, mean4/level")
# differences, point
for a, b, key, t, prot in (("all_gbt", "actprobe", "d_actprobe_run25", "+2.0", "seen"), ("all_gbt", "actprobe_seedmean", "d_actprobe_seedmean_run25", "+2.7", "seen"),
                           ("all_gbt", "stac_single", "d_stac_single_run25", "+0.5", "seen"), ("all_gbt", "safe_lstm", "d_safe_lstm_run25", "+8.5", "seen"),
                           ("actprobe", "stac_single", "d_stac_single_run25", "−1.4", "seen")):
    own = [V[f"run25/{a}/{prot}"]["mean4"] - V[f"run25/{b}/{prot}"]["mean4"]]
    res = [P[a][prot]["all"]["mean4"][key]]
    l2(D7, f"§5.11 table 2, same-task {a} − {b} {prot} (level 2)", f"difference {t}", own, res,
       text_ok=f"{own[0]:+.1f}".replace("-", "−") == t, locator=f"panel/{a}/{prot}/all/mean4/{key}")
own = [V["paper_prior/all_gbt/seen"]["mean4"] - V["paper/actprobe/seen"]["mean4"], V["paper/all_gbt/seen"]["mean4"] - V["paper/actprobe/seen"]["mean4"]]
res = [P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_paper_prior_vs_paper"], P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_paper"]]
l2(D7, "§5.11 table 2, pooled all_gbt (with / without prior) − ActProbe seen (level 2)", "+1.5 with prior, −0.4 without", own, res,
   text_ok=f"{own[0]:+.1f}" == "+1.5" and f"{own[1]:+.1f}" == "-0.4", locator="panel/all_gbt/seen/all/mean4/d_actprobe_paper_prior_vs_paper, d_actprobe_paper")

# bootstrap intervals
BI = [("run25 all_gbt - actprobe(ens) seen", "same-task all_gbt − ActProbe (ens), seen, task interval [−0.2, +4.4]", B1),
      ("paper all_gbt prior - actprobe(ens) raw seen", "pooled all_gbt with prior − ActProbe, seen, task interval [+0.4, +2.6]", B1),
      ("run25 all_gbt - stac_single seen", "same-task all_gbt − STAC-Single, seen, task interval [−1.1, +2.6]", B1),
      ("run25 all_gbt - safe_lstm(ens) seen", "same-task all_gbt − SAFE-LSTM, seen, task interval [+3.7, +13.2]", B1)]
FILECI = {"run25 all_gbt - actprobe(ens) seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_run25_task_ci"],
          "paper all_gbt prior - actprobe(ens) raw seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_paper_prior_vs_paper_task_ci"],
          "run25 all_gbt - stac_single seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_stac_single_run25_task_ci"],
          "run25 all_gbt - safe_lstm(ens) seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_safe_lstm_run25_task_ci"]}
for key, q, Bd in BI:
    fc = FILECI[key]
    c, i = Bd[f"{key} | coupled across suites"], Bd[f"{key} | independent per suite"]
    zc = ((fc[0] - c["lo_mean"]) / c["lo_sd"], (fc[1] - c["hi_mean"]) / c["hi_sd"])
    zi = ((fc[0] - i["lo_mean"]) / i["lo_sd"], (fc[1] - i["hi_mean"]) / i["hi_sd"])
    okc = max(abs(z) for z in zc) <= 3
    oki = max(abs(z) for z in zi) <= 3
    st = "match" if okc and oki else ("ambiguous" if okc else "wrong")
    rows.append(dict(id=nid(), document=D7, location="§5.11 table 2 (level 2, own task bootstrap)", quoted=q,
                     source_file="own resampling (scripts/audit7b_l2.py), 20 x 2,000 draws per scheme", source_locator=key,
                     rederived=f"RESULT [{fc[0]:+.2f}, {fc[1]:+.2f}]; own, draws coupled across suites (as e3_eval): [{c['lo_mean']:+.2f} ± {c['lo_sd']:.2f}, {c['hi_mean']:+.2f} ± {c['hi_sd']:.2f}] (z {zc[0]:+.1f}, {zc[1]:+.1f}); "
                               f"own, independent per suite: [{i['lo_mean']:+.2f} ± {i['lo_sd']:.2f}, {i['hi_mean']:+.2f} ± {i['hi_sd']:.2f}] (z {zi[0]:+.1f}, {zi[1]:+.1f})",
                     match=st, level=2, part="A",
                     note="allowance |z| <= 3 (MC sd of one 2,000-draw endpoint from 20 replicates). " +
                          ("agrees under both schemes" if st == "match" else
                           "agrees only when the task draws are coupled across the four suites as e3_eval does (rep_common.boot_weights with the same seed per suite); with independent per-suite draws the ends differ beyond MC error; zero inclusion unchanged")))
for key in ("all_gbt - actprobe_seedmean seen", "actprobe(ens) - stac_single seen", "actprobe_seedmean - stac_single seen",
            "all_gbt - actprobe(ens) unseen"):
    c, i = B2[f"{key} | coupled"], B2[f"{key} | independent"]
    fc = c["file"]
    zc = ((fc[0] - c["lo"]) / c["lo_sd"], (fc[1] - c["hi"]) / c["hi_sd"])
    zi = ((fc[0] - i["lo"]) / i["lo_sd"], (fc[1] - i["hi"]) / i["hi_sd"])
    st = "match" if max(map(abs, zc)) <= 3 and max(map(abs, zi)) <= 3 else ("ambiguous" if max(map(abs, zc)) <= 3 else "wrong")
    rows.append(dict(id=nid(), document="predictions.tsv", location="Q47 outcome (level 2, own task bootstrap)", quoted=f"task interval of {key}",
                     source_file="own resampling (scripts/audit7b_l2_boot2.py), 20 x 2,000 draws", source_locator=key,
                     rederived=f"RESULT [{fc[0]:+.2f}, {fc[1]:+.2f}]; coupled [{c['lo']:+.2f} ± {c['lo_sd']:.2f}, {c['hi']:+.2f} ± {c['hi_sd']:.2f}]; "
                               f"independent [{i['lo']:+.2f} ± {i['lo_sd']:.2f}, {i['hi']:+.2f} ± {i['hi_sd']:.2f}]",
                     match=st, level=2, part="A",
                     note="allowance |z| <= 3; " + ("" if st == "match" else "coupled-draw artefact as above") +
                          (" | verdict-relevant: with independent draws the seed-mean interval's upper end is −0.01 ± 0.07, at zero" if key.startswith("actprobe_seedmean") else "")))

# method checks (evidence: commands in round-07b.md §4)
M = [("(i) single non-resumed run", "match",
      "RUN_STARTED.json started 2026-11-20 23:43:27 (token 928f258 committed 23:43:16; file unchanged since commit 97bd954); run.log has exactly one 'THE run' line and no 'RESUMED'; RESULT.json meta.resumed = false; score files written in order (stac_single / lookup 23:43, all_gbt 00:15, all_stack 01:16, baselines 01:16-01:17), RESULT.json 01:22; no change of the evaluation code paths (e3_eval.py, e3_screen.py, src/method_own, opv_analysis*.py, rep_common.py) between 928f258 and HEAD",
      "results/method_own/eval/{RUN_STARTED.json, run.log, RESULT.json meta}; git", "RESULT.json and scores/ are git-ignored (not versioned): md5 RESULT.json 141736ea60c79b442c358b9d3b4c8cb6 at audit time"),
     ("(ii) 800 test episodes per fold; lock 2,160 distinct", "match",
      "every fold file results/own/audit/folds/all40/{seen,unseen}_{0..4}.json has 800 test ids, no train/val/test overlap; each protocol's test parts cover the 4,000 campaign-1 episodes once; lock.json: 2,160 uids, 2,160 distinct, all in the valid sets; 1,440 campaign 1 (360 per suite) + 720 campaign-2 LIBERO-10",
      "results/own/audit/folds/all40/*.json; cache/e3/protocol/lock.json", "only 1,440 of the 2,160 locked episodes are test-fold episodes; the other 720 enter only through the matched-pair panel"),
     ("(iii) every episode record is a GPU-1 record", "match",
      "valid-set field 'gpu': campaign 1: 4,000 of 4,000 = '1' (source_dir campaign1 2,100 originals, campaign1_gpu1 1,900 re-runs of GPU-0 keys); campaign 2: 2,000 of 2,000 = '1' (970 + 1,030); every record matched to its source-campaign record by launch + pid, whose own 'gpu' field is '1' (6,000 of 6,000); no record with gpu 0; the store meta of all 6,000 episodes gpu '1'",
      "data/smolvla_nominal/campaign{1,2}_valid/episodes.jsonl (field gpu, source_dir, rerun_of_gpu0); campaign{1,2}{,_gpu1}/episodes.jsonl",
      "the episode files' own meta 'gpu' is the device name (RTX 3090, both GPUs), so the index is known only from the launch records; the J7 baselines' training data were not traced beyond the guard (fold md5 / ids equal)")]
for loc, st, der, src, note in M:
    rows.append(dict(id=nid(), document="rounds/07/REPORT.md", location=f"§5.11 method {loc}", quoted=loc, source_file=src,
                     source_locator="see round-07b.md §4", rederived=der, match=st, note=note, level=1, part="A"))

for r in csv.DictReader(open(S / "partB_rows.csv")):
    r["level"] = ""
    r["part"] = "B"
    rows.append(r)
with open(RUN / "results/audit/round-07b.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in COLS})
for part in ("A", "B"):
    c = Counter(r["match"] for r in rows if r["part"] == part)
    print(part, sum(c.values()), dict(c))
    if part == "A":
        for lv in (1, 2):
            print("  level", lv, dict(Counter(r["match"] for r in rows if r["part"] == "A" and r["level"] == lv)))
print("A rows by document:", dict(Counter(r["document"] for r in rows if r["part"] == "A")))
for r in rows:
    if r["part"] == "A" and r["level"] == 2 and r["match"] != "match":
        print(r["id"], r["location"], r["match"], r["rederived"][:300])
