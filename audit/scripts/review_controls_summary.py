"""[exp-V3] Assemble results/review_controls/summary.md from the section fragments in scratch/v3/ (written by
review_controls_gate.py (C1), _decision.py (C2), _tables.py (C3, C7, C8), _settle.py (C4, C5), _diverge.py (C6)) and
the short plain readings below (numbers copied from the fragments / csv files; no interpretation beyond them).

  python -B scripts/review_controls_summary.py
Driver for everything: bash-free order
  python -B scripts/review_controls_settle_extract.py --workers 3   (C4 step 1)
  python -B scripts/review_controls_gate.py                          (C1)
  python -B scripts/review_controls_decision.py                      (C2)
  python -B scripts/review_controls_tables.py                        (C3, C7, C8)
  python -B scripts/review_controls_settle.py                        (C4, C5)
  python -B scripts/review_controls_diverge.py --workers 3           (C6)
  python -B scripts/review_controls_summary.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_controls_common as CC  # noqa: E402
import rep_common as RC  # noqa: E402

READING_CAUTION = ('> **Caution (lead, 2026-11-21): the paragraph below is fixed text of 2026-11-19, from before the GPU-0 re-run; the script does not recompute its numbers. Read the table above.**')
READING = {
    "C1": "**Reading.** With the two-attempt history (seeds 2, 3) and the rule 'both failed', the gate refuses 7.6 % of the "
          "successes and avoids 58.2 % of the failures at delta = 0; 8.1 / 57.6 at 0.1 mm, 8.5 / 56.2 at 1 mm, 12.9 / "
          "46.2 at 3 mm, 12.1 / 43.8 at 10 mm. The same-task AUROC of the history count falls from 78.9 (delta = 0) to "
          "64.3 (3 mm) and 62.0 (10 mm); the task-only reference stays at 49.4-49.8 (slightly below 50 because the own "
          "scene is excluded from the draw) and refuses about 18 % of successes for about 32 % of failures avoided at "
          "every delta (17.7-18.6 % / 31.6-34.0 %). With four attempts (seeds 2-5) and '>= 3 of 4', 10.2 / 67.1 at delta = 0 and 15.4 / 50.6 at "
          "10 mm. Charged (history attempts counted as executed), the same rules give 2.6 / 18.3 (H2, both failed, "
          "delta = 0) and 2.1 / 12.4 (H4, >= 3 of 4, delta = 0). Every campaign-4 failure runs 500 env steps, so count "
          "and failing-time weighting give identical numbers. The reviewer's three quick numbers are reproduced "
          "exactly; the intervals are new.\n",
    "C2": "**Reading.** At the 10 % budget, the monitor R1b on all five attempts saves 51.1 % of the failing time at 12.7 % "
          "lost successes; R1b on attempts 1-2 and R3 on 3-5 saves 61.6 % at 10.6 % with the true history (ii-a) and "
          "65.2 % at 14.6 % with the observed history (ii-b). Differences (ii) - (i): +10.6 [+7.5, +13.6] saved and "
          "-2.0 [-3.5, -0.5] lost (ii-a); +14.2 [+11.3, +16.9] saved and +1.9 [+0.7, +3.2] lost (ii-b). At 5 %: +6.2 / "
          "+1.0 (ii-a) and +7.0 / +1.7 (ii-b). The ii-a differences equal rep_decision's charged differences R3 - R1b "
          "(+10.6 / -2.0 at 10 %, +6.2 / +1.0 at 5 %) to the decimal: the history attempts are treated identically in "
          "both arms, so they cancel in the numerators, and the denominators (all five attempts) are the same as in "
          "the charged accounting. The levels differ from the charged rows (charged R3 41.7 / 5.5 vs 61.6 / 10.6 here) "
          "because here the monitor also acts on the history attempts. With the observed history (ii-b) more scenes "
          "are gated (68 / 67 scenes at 10 % with R1b / R1 and 21 at 5 % have a different count), which raises both the saving and the loss.\n",
    "C3": "**Reading.** The evaluated values quoted in the paper (66.6 % at 11.7 %; 52.5 % at 4.9 %; 63.9 % at 5.1 %) "
          "become 54.2 % at 9.3 %, 32.4 % at 2.9 % and 13.4 % at 1.0 % when the history attempts are charged. The "
          "charged failing-time saving falls with the history length h because the h history failures, never stopped, "
          "enter the denominator.\n",
    "C4": "**Reading.** The reviewer's observation is confirmed with these numbers: in the three basket tasks "
          "(LIVING_ROOM_SCENE1 and both LIVING_ROOM_SCENE2 tasks) ketchup_1 is 0.542 m above its rest height at the "
          "first policy observation in all 150 scenes, and milk_1 / orange_juice_1 are 0.380-0.414 m above rest in all "
          "100 scenes of the two LIVING_ROOM_SCENE2 tasks (the reviewer's 0.39-0.55 m; small differences come from the "
          "position used). In LIBERO's init file these three objects sit 2.7-2.9 cm below their rest height (one exception: "
          "milk_1 in one scene where the robot touched it before env step 50); the "
          "simulator state after set_init_state equals the init-file row, and campaign 1 and campaign 4 agree exactly. "
          "Every object is within 1 cm of rest 5 env steps after the first observation (median 5, max 7, basket tasks; "
          "0 in the other seven tasks, where no object is more than 1 cm above rest). Abnormal resets (an untouched "
          "object ends > 2 cm from its initial x, y): 7 of 500 scenes; 5 of the 68 always-fail scenes (7.4 %), 1 of 188 "
          "mixed, 1 of 244 never-fail. Three of the seven are the cream cheese of the alphabet-soup / tomato-sauce "
          "basket task displaced by 21.6-48.8 cm (all always-fail); two are the plate of LIVING_ROOM_SCENE6 (6.5 and "
          "9.8 cm, always-fail).\n",
    "C5": "**Reading.** Removing the 7 abnormal-reset scenes changes the pooled ICC from 0.479 to 0.474 and the reference "
          "AUROC from 74.0 / 84.6 to 73.7 / 84.4 (m = 1 / 4). Removing the three basket tasks gives 0.434 and 71.8 / "
          "82.2; removing both 0.429 and 71.6 / 81.9. All intervals overlap with those of the full set.\n",
    "C6": "**Reading.** The first call whose executed actions differ by more than 0.05 has median 7 at 0.1 mm, 2 at 1 mm and "
          "0 (the first call) at 3 and 10 mm; end-effector paths separate by 1 cm after a median of 113, 54, 22 and 14 "
          "env steps. Outcome-flip rates against the delta = 0 episode: 15.2, 20.4, 25.0, 27.2 %. Within a delta the "
          "flip rate does not rise monotonically with the first-chunk difference (e.g. 17.4 / 15.1 / 13.2 % at 0.1 mm; "
          "24.0 / 25.9 / 31.7 % at 10 mm); the pooled tertiles (17.5 / 21.8 / 26.5 %) mix deltas (T1 is 482 of 667 "
          "pairs at 0.1 mm). By scene type, never-fail scenes flip in 4.3 % (0.1 mm) to 16.3 % (10 mm) of cases against "
          "3.1 % with fresh noise, always-fail scenes in 14.3 % (0.1 mm) to 35.7 % (3 mm) against 14.3 %; mixed scenes "
          "flip at rates up to about their fresh-noise rate (k4 = 1: 23.3-40.0 % vs 39.2 %; k4 = 2: 32.7-42.9 % vs 50.0 %; "
          "k4 = 3: 38.0-46.0 % vs 49.0 %). The re-run vs the campaign-1 recording: "
          "of the 23 non-identical pairs, 14 exceed 0.05 (first at calls 7-48), 9 never do; one outcome flip.\n",
    "C7": "**Reading.** The replicate reference with one other rollout is 73.7 (delta = 0), 74.4 (0.1 mm), 68.7 (1 mm), "
          "61.5 (3 mm), 59.0 (10 mm); with four rollouts 84.1, 84.2, 76.9, 65.7, 63.1. The best pre-execution model "
          "chosen post hoc reaches 60.7 [56.2, 64.1] and the inner-CV choices 54.3-55.3 (M6) or 55.3-58.8 (M6t); the "
          "inner-CV choice among the four learning-curve models goes from 52.6 (5 scenes per task) to 58.5 (40). The "
          "predictor numbers use pairs inside task x test fold; on that pairing the m = 1 reference is 72.7.\n",
    "C8": "**Reading.** As stored: excess disagreement +6.7 [+1.0, +13.0] (1.2-8.1 mm), +8.7 [+2.7, +15.4] (8.2-12.9 mm), "
          "+1.9 [-2.6, +7.6] (12.9-19.7 mm) points, +5.8 [+2.6, +9.2] over all 250 shifted scenes, -0.1 [-2.7, +3.0] in "
          "the control tasks. The tertile intervals overlap.\n",
}


def main():
    head = [f"# Review controls C1-C8 (SmolVLA, LIBERO-10) -- built {time.strftime('%Y-%m-%d %H:%M')}\n",
            "Official versions of the outside reviewer's quick controls (scratch/review_r5/) plus the additional controls "
            "requested by the lead. Built by [exp-V3] with scripts/review_controls_*.py (CPU only, read-only on results/, "
            "data/, scripts/; temporary files in scratch/v3/). Run order: review_controls_settle_extract.py, "
            "review_controls_gate.py (C1), review_controls_decision.py (C2), review_controls_tables.py (C3, C7, C8), "
            "review_controls_settle.py (C4, C5), review_controls_diverge.py (C6), review_controls_summary.py.\n",
            "Common conventions. Scenes = the 500 LIBERO-10 (task, initial state) cells. E = exact replicates of a scene "
            "(seeds 0, 2-5; plus seed 1 in the five LIVING_ROOM tasks, results/rep/episodes.csv in_E). Campaign 4 = the "
            "seed-0 episode of every scene re-run with every movable object displaced by delta (0, 0.1, 1, 3, 10 mm). "
            "Bootstrap: 2,000 resamples of results/rep (rep_common.boot_weights, seed 20261118); [init] = scenes "
            "resampled within task, [task] = tasks resampled; 95 % percentile intervals; ratios of sums. Every section "
            "states the reproduced number it was checked against before the new table. No interpretation beyond the "
            "numbers; where a definition was ambiguous the choice is stated in the section.\n"]
    body = []
    for s in ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]:
        body.append((CC.SCR / f"{s}.md").read_text().rstrip() + "\n\n" + READING_CAUTION + "\n\n" + READING[s])
    files = sorted(p.name for p in CC.OUT.glob("*.csv"))
    tail = ["## Files\n", "results/review_controls/: summary.md, " + ", ".join(files) + ". Scripts: "
            "scripts/review_controls_common.py, _settle_extract.py, _gate.py, _decision.py, _tables.py, _settle.py, "
            "_diverge.py, _summary.py. Logs: logs/review_controls/.\n"]
    RC.atomic_write_text(CC.OUT / "summary.md", "\n".join(head) + "\n" + "\n\n".join(body) + "\n\n" + "\n".join(tail))
    print(f"wrote {CC.OUT / 'summary.md'}")


if __name__ == "__main__":
    main()
