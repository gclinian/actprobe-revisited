"""[exp-AuditB] Rows I checked myself (task 2 numbers outside the patch list, Paper A patches A2/A3, SYNC and
internal-consistency checks). Values were looked up with scripts/auditB_uncovered_check.py and the shell lookups
recorded in scratch/auditB/own_lookups.txt. Writes scratch/auditB/own_rows.csv."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
C=["id","document","location","quoted","source_file","source_locator","rederived","match","note","level","part"]
B="paper/B/draft.md"; A="paper/A/draft.md"
R=[
# ---- task 2: result-bearing numbers not covered by a patch row
("UN-01",B,"L47-48","1,500 with image noise, 1,500 with a shorter re-planning interval), and 1,500 each of π0.5 and of a weak π0 checkpoint on the same 500 scenes","data/smolvla_nominal/campaign7, campaign5, data/pi05_nominal/campaign6_valid episodes.jsonl","record counts; gpu field","1500 / 1500 / 1500 records, all gpu '1', 0 errors; 500 scenes each","match","The π0 '1,500' is the size of the GPU-0 π0 campaign (campaign3b; no valid set built, REBUILT_FROM_VALID of rep_decomp: 'not built'); see pending check: no marker on this clause",1,"abstract"),
("UN-02",B,"L217","Failed episodes always run to the step limit (22–50 policy calls)","data/smolvla_nominal/campaign1_valid/episodes.jsonl","n_calls of failed episodes by suite","spatial 22, object 28, goal 30, libero_10 50 (T = 220/280/300/500)","match","",1,"s4"),
("UN-03",B,"L224","a re-run of all 500 LIBERO-10 seed-0 episodes","results/perturb/S1_rerun_floor.csv","n of rows (a)-(c)","500","match","",1,"s4"),
("UN-04",B,"L248","one mean-pooled 2,880-dimensional prefix embedding per policy call","data/.../campaign1_valid npz 'emb' (K,2,4,960); scripts/e3_features.py docstring","hs = row 0, [agent-view, wrist, language] = 3 x 960","2880","match","data format, not a result",1,"s4"),
("UN-05",B,"L284","fixtures re-drawn, 1–20 mm away","results/rep/episodes.csv","campaign 1, in_E = 0 (250 fixture-shifted rollouts): fixture_disp_max_m","1.17–19.69 mm (median 10.3)","match","",1,"s5"),
("UN-06",B,"L328-329","188 of the 500 LIBERO-10 scenes … 244 scenes that always succeed or the 68 that always fail","results/rep_decomp/summary.md L57; rep/A4_matched_pairs.csv n_inits","'Scene types in E'; A4 q=0.25 n_inits","'always 68, mixed 188, never 244'; A4 q=0.25 n_inits 188","match","",1,"s6"),
("UN-07",B,"L346, L356, L387","1,190 matched pairs in 188 scenes","results/rep/A4_matched_pairs.csv","stac_single ALL q=0.25 n_pairs, n_inits","1190, 188","match","",1,"s6"),
("UN-08",B,"L360","q = 0.50 (815 pairs)","results/rep/A4_matched_pairs.csv","stac_single ALL q=0.50 n_pairs","815 (151 scenes)","match","",1,"s6"),
("UN-09",B,"L415","scenes: 244 never fail, 188 mixed, 68 always fail","results/rep_decomp/summary.md L57","Scene types in E","244 / 188 / 68","match","",1,"s6"),
("UN-10",B,"L594","Table F3 … 2,750 episodes","results/pre/summary.md L8","Main setting","2750 episodes, 902 failures, 500 initial states","match","",1,"s8"),
("UN-11",B,"L640","2,500 episodes, no failed run","results/perturb/S0_status.csv","planned / finished / errors per level","5 levels x 500 finished, errors 0","match","",1,"s9"),
("UN-12",B,"L675","1,500 episodes (sensor noise)","results/sensor/N0_status.csv; data/smolvla_nominal/campaign7","rows","1500; 1500 records gpu '1'","match","",1,"s9"),
("UN-13",B,"L832","1,500 episodes (re-planning)","results/replan/S0_status.csv; data/smolvla_nominal/campaign5","rows","1500; 1500 records gpu '1'","match","",1,"s10"),
("UN-14",B,"L900","validation parts hold about 240 attempts","results/rep_decision/summary.md L11 (folds: val 16 % of the scenes; 1,500 decision episodes = 3 later attempts x 500 scenes)","0.16 x 500 x 3","240","match","derived from the fold definition",1,"s11"),
("UN-15",B,"L965","Matched pairs exist only in scenes with both outcomes (188 of 500)","results/rep_decomp/summary.md L57","mixed scenes","188","match","",1,"s13"),
("UN-16",B,"L546","intervals of about ±6 points","results/own/event_conditioned.md L349","STAC-Single k=+1 64.2 [57.6, 70.3]; band z 62.2 [54.8, 68.7]","half-widths 6.4 and 7.0","match","only these two cells looked up; 'about' covers 6.4–7.0",1,"s7"),
("UN-17",B,"L397","the hidden-state probes tie (within 10⁻⁶)","results/own/twins.md L3","'Ties: exact for deterministic detectors, 1e-6 for neural probes'","1e-6","match","definition",1,"s6"),
("UN-18",B,"L742","a separate fine-tune of 10,000 steps","π0 checkpoint training configuration (external)","—","—","not-checked","configuration of an external checkpoint, not a result file",1,"s10"),
("UN-21",B,"L800","a π0-checkpoint rollout in 31 / 56 / 76 %","results/rep_pi0 (pending)","—","—","not-checked","pending (S-F); marker present at L801",1,"s10"),
("UN-22",B,"L231-235, L737, L739-740, L159-162, L267, L500, L784","published values: 90 / 96 / 92 / 71 (mean 87.3), 80.3 / 82.8, 71 %, 92.4 %, 85.2 %, 73 % / 48 %; Gunukula 61–84 % / 16–39 %; Soddy 0.86; STAC 32–256","literature (2506.01844, openpi, 2502.19645, workshop abstracts)","—","—","not-checked","literature values, not result files (outside the scope of a result audit); 87.3 = mean(90, 96, 92, 71) = 87.25 → 87.3 checked arithmetically",1,"literature"),
# ---- Paper A patches A2 / A3
("PA-01",A,"L613-615","same outcome in 500, the same length in 489 and bit-identical actions in 472; the 28 that differ are all from the four kitchen tasks … (median 13) at which simulator and robot state are still identical","results/perturb/S1_rerun_floor.csv; summary.md S1 L38, L40","(a) 500, (b) 489, (c) 472; 'Not bit-identical: 28 … median 13'; by task KITCHEN_SCENE3/4/6/8 40/45/45/42 of 50 (10+5+5+8 = 28); proprio and sim state identical in 28 of 28","500 / 489 / 472 / 28 / 13; all kitchen","match","drafts_patchlist_A2 row L611",1,"paperA"),
("PA-02",A,"L635","and 73.5 for the plain re-run of Paper B, Section 9","results/perturb/S4_replicate_reference.csv","level '0 (re-run)', m = 1, auroc","73.45","match","A2 row L633; same value in Paper B L248",1,"paperA"),
("PA-03",A,"L1039-1041","for π0.5 it cannot be resolved with 158 matched pairs … [pending re-run: π0 checkpoint (−4.2)]","results/rep_pi05/campaign_A4_matched_pairs.csv; campaign_P3_level_table.csv","stac_single ALL q=0.25 n_pairs; same-task 59.92 − matched 55.70","158 (79 scenes); difference 4.2 inside [46.2, 64.7]","match","A2 row L1039. The π0 marker stands after the next clause (objects in the air), one sentence away from the −4.2 it marks",1,"paperA"),
("PA-04",A,"L10-19 (status block)","Still pending: the π0 checkpoint (S-F) … figures … Resolved 07:20: SAFE-MLP sweep −2.0 / −0.0 … Resolved 06:50: re-run floor 500 / 489 / 472, 28, median 13, 73.5; π0.5 158 / 127","as PA-01, PA-02, PA-03, PA-05; results/rep_pi05/campaign_A4 q=0.50 n_pairs 127","—","all values as derived in PA-01…PA-05","match","A2 row L15 and A3 row L15 (status text)",1,"paperA"),
("PA-05",A,"L718-719","after a sweep of twelve configurations selected on validation scenes: −2.0 [−6.9, +2.9] / −0.0 [−4.9, +4.7]","results/rep_probes_sweep/test_results.csv","rule S1, level global (lr1e-5_reg1e-1), q=0.25 / q=0.50: diff [diff_init_lo, diff_init_hi]","−2.02 [−6.87, +2.86] / −7.6e-18 [−4.91, +4.74]","match","A3 row L717. The q .50 difference is exactly zero up to float error (share 0.754601 = STAC 0.754601); '−0.0' is a sign artefact",1,"paperA"),
("PA-06",A,"L720","that never saw its scene; Paper B, Table F4).","stage S-C3 rebuilt (results/rep_probes_sweep/REBUILT_FROM_VALID.txt)","marker removed","no marker","match","A3 row L719",1,"paperA"),
("PA-07",A,"L1042","except SAFE-MLP, which was also swept.","as PA-06","marker removed","no marker","match","A3 row L1041",1,"paperA"),
("PA-08",A,"L976","a checkpoint at half its architecture's published success rate [pending re-run: π0 checkpoint, its success rate of 42 %]","results/rep_pi0 (pending)","—","—","not-checked","pending; marker now present (round-07b B-245 fixed)",1,"paperA"),
# ---- consistency
("CS-01",B,"L421 vs L775","STAC-Single among same-task rollouts, first quarter: 70.9 [66.9, 74.5] (Table F7 (a)) and 70.9 [66.9, 74.4] (Table F5)","results/rep_decomp/decomp_smolvla.csv (a) q .25; results/rep_pi05/campaign_P3_level_table.csv SmolVLA stac_single_q025_same_task","70.876 [66.939, 74.481] vs 70.876 [66.854, 74.409]","same quantity, two bootstraps","ambiguous","each matches its own source; the draft prints the same quantity with two different upper ends",1,"consistency"),
]
assert all(len(r)==11 for r in R),[r[0] for r in R if len(r)!=11]
with open(_AUDIT_ROOT + "/scratch/auditB/own_rows.csv","w",newline="") as fh:
    w=csv.writer(fh); w.writerow(C); w.writerows(R)
print(len(R))
