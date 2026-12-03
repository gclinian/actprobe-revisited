"""Audit L3 rows (pass 2B part 3): P18 / relcons and the related-work sentences. Values from
scripts/audit_r02e_l3_relcons.json (own re-implementation, own bootstrap) and audit_r02e_l3_motion.py output."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import csv, json
W = _WM_REPO
J = json.load(open(W + "/scripts/audit_r02e_l3_relcons.json"))
L, S, A, P, B = J["lwL_env6"], J["smolvla_lw_env6"], J["smS_env6"], J["pi05_full_env6"], J["c3B_env6"]
f1 = lambda x: f"{x:.1f}"
ci = lambda c: f"[{c[0]:.1f}, {c[1]:.1f}]"
SRC = "own: scripts/audit_r02e_l3_relcons.py on data/an/features/<tag>_env6 (no pipeline code); results/an/relcons.md"
R = []
def add(loc, q, cv, src, rv, st, note=""):
    R.append(dict(id=f"L3-{len(R)+1:03d}", location=loc, quoted_text=q, claimed_value=cv, source=src, rederived_value=rv, status=st, note=note))

for name, o, raw, r, d, dci in (("Light-WAM", L, "28.4", "43.2 [34.3, 52.4]", "+14.8", "[+3.4, +26.6]"),
                                ("SmolVLA (earlier run)", S, "70.2", "70.3", "+0.1", "[−1.6, +1.7]"),
                                ("SmolVLA, arm S", A, "72.9", "71.2", "−1.7", "[−4.5, +1.3]"),
                                ("π0.5", P, "57.7", "61.4", "+3.7", "[−1.1, +8.3]"),
                                ("Cosmos3-Edge, arm B", B, "71.9", "61.3 [50.1, 71.9]", "−10.6", "[−19.3, −2.0]")):
    add(f"REPORT §2.4(g) table, {name}", f"raw {raw}; r {r}; difference {d} {dci}", f"{raw} / {r} / {d} {dci}", SRC,
        f"raw {o['tce_runmean_q025_same']:.2f} (own CI {ci(o['t_ci'])}); r {o['r_runmean_q025_same']:.2f} (own CI {ci(o['r_ci'])}); diff {o['diff']:+.2f} own CI {ci(o['diff_ci'])} ({o['boot_draws']} draws, (task, init) groups within task)",
        "match", "point values identical; own bootstrap bounds within Monte-Carlo error (≤ 0.8) of the pipeline's 2,000-draw bounds")
add("predictions.tsv P18 result (a)", "cumulative 43.7 [34.7, 53.0]", "43.7", SRC, f"r_cumsum q025 same-task {L['r_cumsum_q025_same']:.2f}", "match", "interval read from relcons.md, not re-bootstrapped")
add("predictions.tsv P18 result (d)", "cumulative r: 43.7 on Light-WAM, 61.3-71.2 on the other four sets", "61.3–71.2", SRC,
    f"{S['r_cumsum_q025_same']:.1f} / {A['r_cumsum_q025_same']:.1f} / {P['r_cumsum_q025_same']:.1f} / {B['r_cumsum_q025_same']:.1f}", "match", "")
add("REPORT §2.4(g) / P18 result", "ratio 0.96 in the early window, 0.77 over the whole episode (0.955 / 0.774)", "0.955 / 0.774", SRC,
    f"{L['ratio_early']:.3f} / {L['ratio_whole']:.3f}", "match", "")
add("predictions.tsv P18 result", "floor … clamped, 1.1-3.6 % of queries", "1.1–3.6 %", SRC,
    "; ".join(f"{t.split('_env6')[0]} {o['clamped']}/{o['queries']} = {100*o['clamped']/o['queries']:.2f} %" for t, o in J.items()), "match", "")
add("predictions.tsv P18 result / relcons.md", "floor rule fixed before any AUROC (JOURNAL 2026-11-21 09:11)", "before any AUROC",
    "git: 17e837a 09:10:37 (P18 registered, no floor in its text); ebb6c83 09:13:49 (script + results; results written 09:13:34); the 09:11 journal line is first committed in 9715403 at 09:21:19",
    f"rule applied as written (own floor = 1st percentile of successes' ACM k>=1, clamp; identical floors and clamp counts). Sensitivity of Light-WAM's same-task r: no floor {L['r_runmean_q025_same_nofloor']:.1f}, 0.1 % {L['r_runmean_q025_same_p0.1']:.1f}, 1 % {L['r_runmean_q025_same']:.1f}, 5 % {L['r_runmean_q025_same_p5']:.1f}; arm B {B['r_runmean_q025_same_nofloor']:.1f} / {B['r_runmean_q025_same_p0.1']:.1f} / {B['r_runmean_q025_same']:.1f} / {B['r_runmean_q025_same_p5']:.1f}",
    "not-checkable", "the 'before any AUROC' timing rests on the journal timestamp only (the line was committed after the results); not registered in P18 itself. The conclusions do not depend on the floor: no floor or a 0.1 % floor gives the same 43.2 on Light-WAM, a 5 % floor 38.0")
add("REPORT §2.4(g), §0 item 4, §3 P18 bullet, predictions.tsv P18 verdict", "two thirds of the way back to chance (28.4 → 43.2)", "two thirds", SRC,
    f"(43.2 − 28.4) / (50 − 28.4) = {(L['r_runmean_q025_same']-L['tce_runmean_q025_same'])/(50-L['tce_runmean_q025_same']):.3f}", "match", "")
add("REPORT §2.4(g)", "and no further: r is still lower in its failures (ratio 0.96 in the early window …)", "below chance",
    SRC, f"43.2, 95 % interval [34.3, 52.4] (own [{L['r_ci'][0]:.1f}, {L['r_ci'][1]:.1f}]; {100*(1-L['r_share_le50']):.1f} % of draws above 50); early ratio 0.955", "imprecise",
    "says: r stays lower in failures / 'Light-WAM stays below chance' (§3 P18 row, P18 verdict). Get: the point estimate is below 50 but the interval includes 50, and the early-window ratio is 0.96. Wording: 'and no further: in the early window r no longer separates Light-WAM's failures in either direction (43.2 [34.3, 52.4]; ratio 0.96), and over the whole episode it is still lower in failures (ratio 0.77)'; in the §3 P18 row: 'Light-WAM stays below the predicted 45–65 (43.2, interval [34.3, 52.4])'")
add("REPORT §3 P18 row; predictions.tsv P18 verdict (a)", "Light-WAM stays below chance / the score stays below chance and below the predicted 45-65", "below chance", SRC,
    "43.2 [34.3, 52.4]: below 45 (so (a) fails as registered), chance not excluded", "imprecise", "same finding as the row above: write 'below the predicted 45–65 (43.2 [34.3, 52.4]; chance not excluded)'")
add("REPORT §2.4(g), §3 P18 row/bullet", "costs 10.6 points on Cosmos3-Edge", "−10.6", SRC, f"{B['diff']:+.2f}, own CI {ci(B['diff_ci'])}; pipeline [−19.3, −2.0]", "match", "interval excludes 0")
add("REPORT §2.4(g)", "it changes little on SmolVLA and π0.5", "little", SRC, f"SmolVLA {S['diff']:+.1f}, arm S {A['diff']:+.1f}, π0.5 {P['diff']:+.1f} {ci(P['diff_ci'])}", "match", "")
add("REPORT §2.4(g)", "There is no single training-free consistency score here that is above chance among same-task rollouts on all five policies; the trained probe is (68.1 on Light-WAM)", "none on all five; trained probe is",
    SRC + "; results/an/lwL_env7/bootstrap.csv; earlier audit rows (STAC / TCE same-task per set)",
    f"early window (q = 0.25): on Light-WAM every training-free consistency score is below or not above 50 (raw TCE env7 34.7, STAC 34.8/36.4, env6 TCE 28.4, r 43.2, cumulative r 43.7). BUT at q = 0.5 cumulative r is above chance on all five sets: Light-WAM {L['r_cumsum_q050_same']:.1f}, SmolVLA {S['r_cumsum_q050_same']:.1f}, arm S {A['r_cumsum_q050_same']:.1f}, π0.5 {P['r_cumsum_q050_same']:.1f}, arm B {B['r_cumsum_q050_same']:.1f} (relcons.md has these rows) — though a pure clock reaches {L['clock_cummax_q050_same']:.1f} / {S['clock_cummax_q050_same']:.1f} / {A['clock_cummax_q050_same']:.1f} / {P['clock_cummax_q050_same']:.1f} / {B['clock_cummax_q050_same']:.1f} same-task there, so that window rewards episode length. The five rows are four policies (SmolVLA twice; π0 has no gripper-free features). Trained probe same-task: Light-WAM 68.1 [56.6, 79.1], SmolVLA 69.4, arm S 72.9, π0.5 57.7 [50.8, 64.8], arm B 70.2 [56.0, 82.7] — all above 50",
    "imprecise", "says: no training-free score above chance on all five policies. Get: true in the early window; false at the half-episode window, where cumulative r is 70.8–86.7 on all five sets (length-driven, a clock does as well). Also 'five policies' are five sets of four policies. Wording: 'In the early window there is no single training-free consistency score that is above chance among same-task rollouts on all five sets (four policies; at later windows cumulative scores separate everywhere, but so does a pure clock); the trained probe is (68.1 [56.6, 79.1] on Light-WAM)'")
add("REPORT §0 item 4", "dividing the consistency error by the arm's motion moves the same-task AUROC two thirds of the way back to chance (28.4 → 43.2 without the gripper dimension), not beyond it", "28.4 → 43.2", SRC,
    f"{L['tce_runmean_q025_same']:.1f} → {L['r_runmean_q025_same']:.1f}", "match", "")
add("REPORT §2.4(b) changed sentence", "Cosmos3-Edge's (arm A −0.15 in 486 successes; arm B −0.15 / −0.22)", "−0.15 (486); −0.15 / −0.22",
    "own: scripts/audit_r02e_l3_motion.py on data/an/features/c3A_env7, c3B_env7 (pass-1 F3 definition)", "arm A: 486 successes, median ρ −0.1538 (failures −0.0957, 14); arm B −0.1498 / −0.2245", "match", "")
add("predictions.tsv P18 verdict", "MIXED, fails in its purpose: (a) FAILS narrowly; (b) HOLDS for the two SmolVLA sets and FAILS for arm B; (c) HOLDS; (d) FAILS", "mixed", SRC + "; P18 registered text",
    f"(a) 43.2 < 45: fails. (b) SmolVLA 70.3 ≥ 70.2−6 and ≥ 60 ✓; arm S 71.2 ≥ 66.9 and ≥ 60 ✓; arm B 61.3 < 71.9−6 = 65.9 ✗ (≥ 60 ✓). (c) π0.5 61.4 within 6 of 57.7 ✓. (d) cumulative r 43.7 on Light-WAM < 50 ✗ (others 61.3–71.2 ≥ 55 ✓)",
    "match", "verdict follows the registered wording; (d) was registered as a consequence 'if (a) and (b) hold', and is judged on its own numbers, which is the stricter reading")
add("REPORT §3 P18 row", "Light-WAM 43.2 (raw 28.4); SmolVLA 70.3 and 71.2; Cosmos3-Edge 61.3 (raw 71.9); π0.5 61.4 (raw 57.7)", "values", SRC, "identical to own values", "match", "")
add("REPORT §3 P18 bullet", "It brought Light-WAM two thirds of the way back to chance and no further, and it hurt on Cosmos3-Edge", "-", SRC, "+14.8 of the 21.6 points to 50; −10.6 [−19.3, −2.0] on arm B", "match", "")
add("predictions.tsv P18 experiment text", "The per-outcome medians of r (Table 6) have existed since each set was analysed; I saw the failure rows of arm B (0.59 against 0.28 env6) and pi0.5 (0.34 against 0.13)", "partly not blind (stated)", "predictions.tsv P18; results/an/summary.md Table 6",
    "the registration itself discloses what was seen; no AUROC of r existed before results/an/relcons.* (09:13:34)", "match", "the disclosure is in the registration; nothing to correct")
# related work
add("REPORT §2.6", "five of seven metrics 'exploit episode length as a trivial proxy' for the label until length is controlled (arXiv:2606.10229, from its abstract)", "abstract claim", "web (not accessible here)",
    "not re-checked; consistent with this repository's own window/length finding (§2.6)", "not-checkable", "cannot fetch the abstract here; the sentence attributes only an abstract-level claim and labels it 'from its abstract'")
add("REPORT §2.4(g)", "the researcher's reading digest … points to a consistency score of this kind in VLA-FAIL, arXiv:2606.21386", "pointer", "web / digest (not read: outside this run directory)",
    "not re-checked", "not-checkable", "attributed to the digest, no result of VLA-FAIL is claimed; P18 registration calls it 'velocity-normalised', the report 'of this kind' — consistent")
add("REPORT §5 item 4", "FARM (arXiv:2609.11445) reads failure scores from the internal predictive states of a frozen robot world model with a small readout", "abstract claim", "web", "not re-checked", "not-checkable", "abstract-level description, 'none reproduced here' stated")
add("REPORT §5 item 4", "Foresight (arXiv:2606.23085) from the latents of an action-conditioned world model", "abstract claim", "web", "not re-checked", "not-checkable", "abstract-level description")
add("REPORT §5 item 4", "CureWM (arXiv:2610.09134) reports that released robot world models give success-like predictions for actions that fail", "abstract claim", "web", "not re-checked", "not-checkable", "abstract-level claim; the following 'so the model's own imagined future is not a failure signal to trust unchecked' is the author's inference, worded as such")
add("REPORT §5 item 4", "neither needs overlapping chunks, which is what the released Cosmos3-Edge setting lacks", "inference", "REPORT §1.3 / §3 (16 of 16 executed)",
    "the Cosmos3-Edge part matches this repository (official setting executes 16 of 16, no overlap); 'neither needs overlapping chunks' is the author's inference from the abstracts", "not-checkable",
    "not a claim of the papers; fine as an inference but could be marked '(our reading)'")
add("REPORT related-work sentences (all five)", "claims nothing beyond 'from its abstract'", "-", "REPORT §2.4(g), §2.6, §5 item 4", "no numbers or results attributed to the papers beyond abstract-level statements; one quoted phrase and 'five of seven' in §2.6 (abstract-level)", "match", "")
with open(W + "/scripts/audit_r02e_l3_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "location", "quoted_text", "claimed_value", "source", "rederived_value", "status", "note"]); w.writeheader(); w.writerows(R)
from collections import Counter
print(len(R), Counter(r["status"] for r in R))
