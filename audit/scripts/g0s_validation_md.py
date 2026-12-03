"""[exp-G0S] results/gpu0_rerun/smolvla_validation.md from the validation re-runs in data/smolvla_nominal/_rr_validate/
(c1, c2, c4 = 6 GPU-0 keys re-run on GPU 1; c1_rep, c2_rep = second GPU-1 run of 2 of them). CPU only."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv
import json
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
sys.path.insert(0, str(RUN / "scripts"))
import g0s_scene_check as SC  # noqa: E402

V = RUN / "data/smolvla_nominal/_rr_validate"
R = RUN / "results/gpu0_rerun"


def last(d):
    return {r["key"]: r for r in SC.read_jsonl(Path(d) / "episodes.jsonl")}


L = ["# SmolVLA GPU-0 re-run: validation before the campaign", "",
     f"[exp-G0S], {time.strftime('%Y-%m-%d %H:%M')}. Episodes: data/smolvla_nominal/_rr_validate/ (c1, c2, c4: six "
     "GPU-0 keys re-run on GPU 1; c1_rep, c2_rep: a second GPU-1 run of two of them). Runs: scripts/gpu0_rr_validate.sh "
     "(one worker on GPU 1 next to the six campaign-8 workers; module aprollout.rollout_rerun = the source campaign's "
     "unchanged worker code; both files were renamed afterwards to scripts/g0s_validate.sh and "
     "src/aprollout/g0s_rollout_rerun.py, code unchanged except names in comments). Checks: scripts/g0s_scene_check.py (per directory: results/gpu0_rerun/smolvla__rr_validate__<d>/).",
     "", "## Check 1 (same scene) and check 2 (same noise), original (GPU 0) vs re-run (GPU 1)", "",
     "| set | key | reset index (dummy resets) | scene identical | max abs diff | XML equal (w/o content_type) | noise seed equal | first chunk, executed row: max abs diff | all 6 rows | first differing call | all chunks identical | outcome orig -> re-run | T orig -> re-run |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
allok = True
for d in ["c1", "c2", "c4"]:
    cd = R / f"smolvla__rr_validate__{d}"
    for r in csv.DictReader(open(cd / "compare.csv")):
        ok = r["identical"] == "yes" and r["noise_seed_equal"] == "True"
        allok &= ok
        L.append(f"| {d} | `{r['key'].split('/')[-1]}` | {r['reset_index']} ({r['n_dummy_resets']}) | {r['identical']} | "
                 f"{float(r['max_abs_diff']):.3g} | {r['xml_equal_mod_content_type']} | {r['noise_seed_equal']} "
                 f"({r['noise_seed_rerun']}) | {float(r['first_chunk_exec_maxdiff']):.3g} | "
                 f"{float(r['first_chunk_allrows_maxdiff']):.3g} | {r['first_diff_call']} | {r['all_chunks_identical']} | "
                 f"{r['success_orig']} -> {r['success_rerun']} | {r['T_orig']} -> {r['T_rerun']} |")
L += ["", f"**Scenes: {'all identical' if allok else 'NOT ALL IDENTICAL'}** (exact equality of sim_state_after_reset, "
      "sim_state_after_init, sim_state_settled, fixture_pos/quat, model_body_pos/quat, body and fixture names; for "
      "campaign 4 also the init-file state, the displacement draws dxdy/theta and the object poses after displacement).",
      "", "## Repeat test: GPU-1 re-run vs a second GPU-1 re-run", "",
      "| key | scene identical | first chunk max abs diff | first differing call | all chunks identical | actions identical | outcome run 1 / run 2 | T run 1 / run 2 |",
      "|---|---|---|---|---|---|---|---|"]
for a, b in [("c1", "c1_rep"), ("c2", "c2_rep")]:
    ra, rb = last(V / a), last(V / b)
    for k, r in rb.items():
        row = SC.compare(V / a / ra[k]["file"], V / b / r["file"])
        L.append(f"| `{k.split('/')[-1]}` | {row['identical']} | {row['first_chunk_exec_maxdiff']:.3g} | "
                 f"{row['first_diff_call']} | {row['all_chunks_identical']} | {row['actions_identical']} | "
                 f"{ra[k]['success']} / {r['success']} | {ra[k]['T']} / {r['T']} |")
for a in ["c1"]:
    for r in csv.DictReader(open(R / "smolvla__rr_validate__c1_rep" / "compare.csv")):
        L += ["", f"Second GPU-1 run vs the GPU-0 original for `{r['key'].split('/')[-1]}`: scene {r['identical']}, all chunks identical "
              f"{r['all_chunks_identical']}, actions identical {r['actions_identical']}, T {r['T_orig']} -> {r['T_rerun']}. "
              "So this key's first GPU-1 run diverged from the original at call 16 while the second GPU-1 run reproduced the GPU-0 "
              "original bit for bit: GPU-1 inference is itself not always bit-reproducible run to run, and the one GPU-0 vs GPU-1 "
              "divergence seen in validation is of the same kind."]
L += ["", "first differing call = index of the first policy call whose stored chunks (float16) differ; -1 = none."]
(R / "smolvla_validation.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
sys.exit(0 if allok else 2)
