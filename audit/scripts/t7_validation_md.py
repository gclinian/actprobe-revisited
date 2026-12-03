"""[exp-T7] Write results/sensor/validation.md and results/perturb_rep/validation.md from the checks.json files of
scripts/sensor_validate.py and scripts/perturb_rep_validate.py, with an explicit PASS / FAIL per check, and the gate
files results/sensor/validation_gate.json / results/perturb_rep/validation_gate.json read by the waiters
(a campaign is launched by its waiter only if its gate says complete and pass).

  python scripts/t7_validation_md.py

Pass criteria (fixed before any validation episode finished; (c) revised once, 10:58, after a CPU smoke test of the code
path -- not a validation episode -- showed the clipping bias of the mean, +0.019 in a dark agent view: the original
'|mean| < 0.02' would have failed on the specified rule itself):
 C7 (a) all 6 episodes finished; every common array bit-identical to campaign 2 (model_xml_zlib may differ only in the
        content_type attributes, as in results/replan/validation.md); same outcome and T; image difference 0 at every call.
    (b) all 20 finished; sim state after reset / init / settling, fixtures, model bodies, first proprio: max |diff| = 0;
        names equal; normalised XML equal.
    (c) call 0 of every noisy episode: realised mean and sd of the difference within 4 standard errors of the EXACT
        expectation under the specified rule given the clean image (clipping at 0 / 255 shifts the mean, e.g. +0.02
        for a dark agent view); pooled realised mean |m| < 0.05 per camera; realised sd in [1.90, 2.10]; max |corr| between consecutive
        calls' noise fields and between cameras < 0.02 (every call of every episode); first-call chunk differs from
        the clean recording in every noisy episode; for every sd-0 episode: image difference 0, flow-noise md5 equal to
        the sd-2 episode of the cell at every common call, first chunk and embedding bit-identical to the clean
        recording.
    (d) both re-runs finished with the same outcome (bit-identity reported, not required).
    (e) reported only.
 C8 (1) all 20 finished; simulator states after reset / displacement / settling, fixtures, model bodies, dx / dy /
        theta / redraws / object poses, first proprio: max |diff| = 0 vs campaign 4 (first-call images reported only);
        displacement in the record == campaign 4's record.
    (2) plan-time reproduction from the seed exact for all 2,000 objects of the 500 scenes.
    (3) first-call chunk differs from every comparison chunk; noise seed == campaign 2's for the same cell and seed.
    (4) no npz array / record field of campaign 4 missing.
    (5) regression episodes: same outcome as campaign 4 (bit-identity reported).
 Both (added 11:15 on the lead's request, before any validation episode finished): (f) / (6) every recorded float
    array of every validation episode finite; executed actions and recorded chunks (env units and normalised) inside the
    per-dimension min / max over campaign 2 (results/sensor/c2_ranges.json).
    AMENDED by the lead after the first evaluation (~17:25): range = campaign 2's 0.01-99.99 percentile span per
    dimension widened to 1.5 x (results/gpu_check/scan.md rule); both rules reported, verdict on the amended one.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
import os
VS = Path(os.environ.get("T7_VS", RUN / "data/smolvla_nominal/_validate_sensor/checks.json"))
VP = Path(os.environ.get("T7_VP", RUN / "data/smolvla_nominal/_validate_perturb_rep/checks.json"))
OUTB = Path(os.environ.get("T7_MD_OUT", RUN / "results"))  # code-path tests only


def g(x, d=3):
    return "-" if x is None else (f"{x:.{d}g}" if isinstance(x, float) else str(x))


def pf(b):
    return "PASS" if b else "FAIL"


AMEND = ("**Criterion (f) amended by the lead after the first evaluation (gates of 2026-11-19 16:37)**: the original rule "
         "(every value inside the per-dimension min / max over campaign 2) was replaced by: no non-finite recorded value "
         "and no value outside campaign 2's 0.01-99.99 percentile span per action dimension widened to 1.5 x (the rule of "
         "results/gpu_check/scan.md; bounds from all values of all 2,000 campaign-2 episodes, results/sensor/c2_ranges.json "
         "key 'pct', scripts/t7_c2_pct.py). Reason (lead): 'A bit-identical reproduction of an existing, valid episode "
         "cannot be evidence of a fault; a strict min / max over 2,000 other episodes is simply exceeded now and then by a "
         "healthy episode (campaign 2 has no seed-0 episodes and no displaced scenes).' Results under both rules below; "
         "the verdict uses the amended rule. First version of this file: validation_v1_20261119-1637.md.")


def finite_md(Fz, label):
    ok = bool(Fz) and Fz["all_ok"]
    K = ("action", "chunks_env", "chunks")
    out = [f"\n## {label} recorded values finite and inside campaign 2's range: {pf(ok)} (amended rule; original rule: "
           f"{pf(bool(Fz) and Fz.get('all_ok_minmax', Fz['all_ok']))})\n", AMEND + "\n",
           f"{Fz.get('n_episodes')} validation episodes; episodes with any non-finite recorded float array: {Fz.get('n_nonfinite')}.\n",
           "| rule | array | episodes out of range | values out of range | largest exceedance |\n|---|---|---|---|---|"]
    for rule, sfx in (("original: campaign-2 min / max", ""), ("amended: 0.01-99.99 % span x 1.5", "_pct")):
        for k in K:
            out.append(f"| {rule} | {k} | {Fz['n_out_of_range' + sfx][k]} | {Fz['n_values_out_of_range' + sfx][k]} | "
                       f"{Fz['max_exceed' + sfx][k]:.4g} |")
    bad = [e for e in Fz.get("episodes", []) if not e["ok"] or not e.get("ok_minmax", e["ok"])]
    if bad:
        out.append("\nEpisodes outside either rule:\n")
    for e in bad[:10]:
        out.append(f"- {e['vdir']} {e['key'].split('/')[-1][:70]}: non-finite {e['nonfinite_arrays']}; original rule "
                   + ", ".join(f"{k} {e[k]['n_out_of_range']} values dims {e[k]['dims_minmax']} (max {e[k]['max_exceed']:.3g})" for k in K)
                   + "; amended rule " + ", ".join(f"{k} {e[k]['n_out_of_range_pct']}" for k in K))
    return out, ok


def sensor_md(C):
    out, res = [], {}
    A = C["a"]
    okA = len(A) == 6 and all(not x.get("error") and x["identical_except_xml_content_type"]
                              and x["image_diff_max_abs_all_calls"] == 0 for x in A)
    res["a"] = okA
    out.append(f"## (a) sd = 0 through the new code path vs the campaign-2 recording: {pf(okA)} "
               f"({sum(1 for x in A if not x.get('error') and x['identical_except_xml_content_type'])} of {len(A)} identical)\n")
    out.append("| episode | outcome c2 / new | T c2 / new | arrays compared | arrays differing | arrays added | image diff (max over calls) |\n|---|---|---|---|---|---|---|")
    for x in A:
        if x.get("error"):
            out.append(f"| {x['key'][-60:]} | ERROR {x['error'][:80]} | | | | | |"); continue
        out.append(f"| {x['key'].split('/')[-1][:60]} | {x['success_c2']} / {x['success_new']} | {x['T_c2']} / {x['T_new']} | "
                   f"{x['n_arrays_compared']} | {', '.join(f'{k}: {v}' for k, v in x['arrays_differing'].items()) or 'none'} | "
                   f"{', '.join(x['arrays_added'])} | {g(x['image_diff_max_abs_all_calls'])} |")
    B = C["b"]
    okB = len(B) == 20 and all(not x.get("error") and x["scene_identical"] and x["xml_equal_normalised"] for x in B)
    res["b"] = okB
    worst = {}
    for x in B:
        for k, v in x.get("scene_maxabs", {}).items():
            worst[k] = max(worst.get(k, 0.0), v)
    img = [x["clean_img0_vs_c4_level0_first_img"] for x in B if "clean_img0_vs_c4_level0_first_img" in x]
    out.append(f"\n## (b) scene identity vs the campaign-1 seed-0 episode of the cell: {pf(okB)} "
               f"({sum(1 for x in B if x.get('scene_identical'))} of {len(B)}; "
               f"{sum(1 for x in B if x.get('n_fixtures'))} cells with fixtures, task ids {sorted({x.get('task_id') for x in B})})\n")
    out.append("Largest |difference| over the episodes: " + ", ".join(f"{k} {g(v)}" for k, v in worst.items()) +
               f". Reset index reached by dummy resets in {sum(1 for x in B if x.get('env_recreated') is False)}, by env "
               f"re-creation in {sum(1 for x in B if x.get('env_recreated'))}. Clean call-0 images vs campaign 4's level-0 "
               f"first-call images of the same scene (reported only): agent view max |diff| "
               f"{g(max((i['agentview'] for i in img), default=None))}, wrist {g(max((i['wrist'] for i in img), default=None))}"
               f" ({sum(1 for i in img if i['agentview'] == 0 and i['wrist'] == 0)} of {len(img)} identical).\n")
    P = C["c"]["pooled"]
    E = C["c"]["episodes"]
    Fl = C["c"]["flow"]
    okC = bool(P) and all(abs(m) < 0.05 for m in P["realised_mean"]) and P["call0_max_abs_z_mean"] < 4 \
        and P["call0_max_abs_z_sd"] < 4 and all(1.9 <= s <= 2.1 for s in P["realised_sd"]) \
        and max(P["corr_consecutive_max_abs"]) < 0.02 and P["corr_agent_wrist_max_abs"] < 0.02 \
        and P["first_chunk_bit_identical"] == 0 and len(Fl) == 3 and all(
            not f.get("error") and f["sd0_image_diff_max_abs"] == 0 and f.get("flow_eps_identical_common_calls") == f.get("flow_calls_common")
            and f["sd0_first_chunk_bit_identical_to_clean"] and f["sd0_first_emb_bit_identical_to_clean"] for f in Fl)
    res["c"] = okC
    out.append(f"\n## (c) the noise: {pf(okC)}\n")
    if P:
        fe = E[0]["from_fields_first_calls"] if E else {}
        out.append(f"Realised difference noisy - clean (int, after rounding and clipping), every call of the {P['n_episodes']} "
                   f"noisy validation episodes ({P['n_calls']} calls): mean agent view {P['realised_mean'][0]:+.4f}, wrist "
                   f"{P['realised_mean'][1]:+.4f}; sd {P['realised_sd'][0]:.4f} / {P['realised_sd'][1]:.4f} (range over calls "
                   f"{P['realised_sd_range'][0][0]:.3f}-{P['realised_sd_range'][0][1]:.3f} / {P['realised_sd_range'][1][0]:.3f}-"
                   f"{P['realised_sd_range'][1][1]:.3f}); fraction of values clipped {P['frac_clipped'][0]:.4f} / "
                   f"{P['frac_clipped'][1]:.4f}. Expected without clipping: rounding N(0, 4) to integers gives sd "
                   f"sqrt(4 + 1/12) = 2.021 (rounding adds variance); clipping at 0 / 255 removes some. Max |corr| of the "
                   f"noise fields of consecutive calls: agent view {P['corr_consecutive_max_abs'][0]:.4f}, wrist "
                   f"{P['corr_consecutive_max_abs'][1]:.4f}; between the two cameras of a call {P['corr_agent_wrist_max_abs']:.4f} "
                   f"(196,608 values per field: sampling sd of r about 0.0023). Call 0 against the exact expectation under the "
                   f"specified rule given the clean call-0 image: expected mean {P['call0_expected_mean_range'][0]:+.4f} to "
                   f"{P['call0_expected_mean_range'][1]:+.4f}, expected sd {P['call0_expected_sd_range'][0]:.4f} to "
                   f"{P['call0_expected_sd_range'][1]:.4f}; largest |z| of the realised mean {P['call0_max_abs_z_mean']:.2f}, "
                   f"of the realised sd {P['call0_max_abs_z_sd']:.2f}.\n")
        if fe:
            out.append(f"Independent recomputation from the stored fields of the first 3 calls (episode {E[0]['key'].split('/')[-1][:50]}): "
                       f"sd {fe['sd']}, corr call0-call1 {np.round(fe['corr_call0_call1'], 4).tolist()}, call1-call2 "
                       f"{np.round(fe['corr_call1_call2'], 4).tolist() if fe['corr_call1_call2'] else '-'}, agent-wrist "
                       f"{fe['corr_agent_wrist_call0']:.4f}, between colour channels {np.round(fe['corr_channels_call0_agent'], 4).tolist()}, "
                       f"neighbouring pixels {fe['corr_neighbour_pixels_call0_agent']:.4f}; stored vs recomputed sd "
                       f"{np.round(fe['stored_vs_recomputed_sd_call0'], 6).tolist()}.\n")
        out.append(f"First-call action chunk of the noisy episode vs the clean recording with the same cell and noise seed "
                   f"(normalised policy units, stored fp16 `chunks`, executed row 0, 50 x 7): max |diff| min / median / max "
                   f"{P['first_chunk_row0_maxabs'][0]:.3f} / {P['first_chunk_row0_maxabs'][1]:.3f} / {P['first_chunk_row0_maxabs'][2]:.3f}; "
                   f"mean |diff| {P['first_chunk_row0_meanabs'][0]:.4f} / {P['first_chunk_row0_meanabs'][1]:.4f} / "
                   f"{P['first_chunk_row0_meanabs'][2]:.4f}; bit-identical in {P['first_chunk_bit_identical']} of {P['n_episodes']}. "
                   f"For scale: in the clean episode the 4 noise-sample rows differ from the executed row by mean |diff| "
                   f"{P['flow_spread_meanabs_median']:.4f} (median over episodes). First 10 executed actions, env units, max "
                   f"|diff| {P['exec10_env_maxabs'][0]:.4f} / {P['exec10_env_maxabs'][1]:.4f} / {P['exec10_env_maxabs'][2]:.4f}. "
                   f"Outcome equal to the clean episode in {P['same_outcome_as_clean']} of {P['n_episodes']} (not an analysis).\n")
        out.append("\n| episode | seed | first chunk row 0 max / mean abs diff vs clean | realised sd agent / wrist | outcome clean / noisy |\n|---|---|---|---|---|")
        for e in E:
            f = e["first_chunk_vs_clean"]
            out.append(f"| {e['key'].split('/')[-1][:55]} | {e['seed']} | {f['row0_maxabs']:.3f} / {f['row0_meanabs']:.4f} | "
                       f"{e['realised_sd_mean'][0]:.3f} / {e['realised_sd_mean'][1]:.3f} | {e['outcome_clean']} / {e['outcome_noisy']} |")
    out.append("\nFlow-noise identity (sd-0 run of the same cell and seed, separate process):\n\n| episode | sd-0 image diff | flow md5 equal (common calls) | call-0 md5 sd 0 / sd 2 | sd-0 first chunk == clean | sd-0 first emb == clean | sd-0 whole episode == clean | sd-2 vs sd-0 first chunk max diff |\n|---|---|---|---|---|---|---|---|")
    for f in Fl:
        if f.get("error"):
            out.append(f"| {f['key'][-50:]} | ERROR {f['error'][:60]} | | | | | | |"); continue
        out.append(f"| {f['key'].split('/')[-1][:55]} | {g(f['sd0_image_diff_max_abs'])} | {f.get('flow_eps_identical_common_calls')} / "
                   f"{f.get('flow_calls_common')} | {str(f.get('flow_eps_md5_call0_sd0'))[:8]} / {str(f.get('flow_eps_md5_call0_sd2'))[:8]} | "
                   f"{f['sd0_first_chunk_bit_identical_to_clean']} | {f['sd0_first_emb_bit_identical_to_clean']} | "
                   f"{f['sd0_whole_episode_actions_identical_to_clean']} | {g(f.get('sd2_first_chunk_row0_maxabs_vs_sd0'))} |")
    Dd = C["d"]
    okD = len(Dd) == 2 and all(not x.get("error") and x["same_outcome"] for x in Dd)
    res["d"] = okD
    out.append(f"\n## (d) re-run of 2 noisy episodes (separate process): {pf(okD)}\n")
    out.append("| episode | outcome first / re-run | T | bit-identical (all arrays) | arrays differing | first differing action step |\n|---|---|---|---|---|---|")
    for x in Dd:
        if x.get("error"):
            out.append(f"| {x['key'][-50:]} | ERROR | | | | |"); continue
        out.append(f"| {x['key'].split('/')[-1][:55]} | {x['success'][1]} / {x['success'][0]} | {x['T'][1]} / {x['T'][0]} | "
                   f"{x['bit_identical']} (except XML text: {x['identical_except_xml']}) | "
                   f"{', '.join(x['arrays_differing']) or 'none'} | {x['first_differing_action_step']} |")
    fo, res["f"] = finite_md(C.get("f", {}), "(f)")
    out += fo
    e = C["e"]
    out.append(f"\n## (e) memory and speed per worker (reported only)\n\n{e['n_episodes']} validation episodes, one worker "
               f"process at a time: GPU memory per worker median {g(e['worker_gpu_mem_mib']['median'])} MiB, max "
               f"{g(e['worker_gpu_mem_mib']['max'])} MiB ({e['worker_gpu_mem_mib']['n_samples']} samples of "
               f"logs/sensor/gpu_log.csv); wall per episode mean {e['wall_s']['mean']:.1f} s, median {e['wall_s']['median']:.1f} s "
               f"(= {e['episodes_per_h_one_worker']:.0f} episodes / h for one worker); median inference {e['median_infer_ms']:.0f} ms "
               f"per call; {e['steps_per_s']:.2f} env steps / s; crashed records {e['crashed_records']}.\n")
    for r in e.get("pi05_rate", []):
        out.append(f"- pi0.5 campaign 6, GPU {r['gpu']}, {r['window'][0]}-{r['window'][1]}: {r['episodes']} episodes "
                   f"({r['episodes_per_h']:.0f} / h), {g(r['steps_per_s'])} steps / s")
    return out, res


def perturb_md(C):
    out, res = [], {}
    S = C["scenes"]
    ok1 = len(S) == 20 and all(not s.get("error") and all(v == 0.0 for k, v in s["maxabs"].items() if not k.startswith("first_img"))
                               and s["dxdy_record_equal_c4_record"] for s in S)
    res["1"] = ok1
    worst = {}
    for s in S:
        for k, v in s.get("maxabs", {}).items():
            worst[k] = max(worst.get(k, 0.0), v) if isinstance(v, float) else v
    out.append(f"## (1) scene after displacement and settling vs the campaign-4 3 mm episode of the cell: {pf(ok1)} "
               f"({sum(1 for s in S if not s.get('error') and all(v == 0.0 for k, v in s['maxabs'].items() if not k.startswith('first_img')))} of {len(S)})\n")
    out.append("Largest |difference| over the episodes (first-call images reported only): " + ", ".join(f"{k} {g(v)}" for k, v in worst.items()) +
               f". Objects per scene {sorted({s.get('n_objects') for s in S})}; redraws {sum(s.get('redraws', 0) for s in S)}; "
               f"cells with fixtures {sum(1 for s in S if s.get('n_fixtures'))}; env re-created for the reset index in "
               f"{sum(1 for s in S if s.get('env_recreated'))}; normalised XML equal in {sum(1 for s in S if s.get('xml_equal_normalised'))} of {len(S)}.\n")
    sr = C["seed_reproduction"]
    ok2 = sr["exact_equal"] == sr["objects"] and sr["scenes"] == 500
    res["2"] = ok2
    out.append(f"\n## (2) displacement reproduced from the seed (plan time, all scenes): {pf(ok2)}\n\n{sr['scenes']} scenes, "
               f"{sr['objects']} objects, exactly equal (float64) {sr['exact_equal']}, max |diff| {sr['max_abs_diff_m']} m "
               f"(redraws in campaign 4: {sr['redraws_total']}). At run time the hook's dx, dy, redraws and object names are "
               f"asserted equal to campaign 4's record before the first policy call (an inequality aborts the episode).\n")
    Ch = C["chunks"]
    ok3 = len(Ch) == 20 and all(c["differs_from_all"] and c["noise_seed_equal_c2"] for c in Ch)
    res["3"] = ok3
    mins = {}
    for c in Ch:
        for k, v in c["first_chunk_maxabs_vs"].items():
            mins[k] = min(mins.get(k, 1e9), v)
    out.append(f"\n## (3) first-call chunk: {pf(ok3)}\n\nMinimum over the 20 episodes of the max |difference| (normalised, "
               "6 rows) of the first-call chunk vs: " + ", ".join(f"{k} {v:.3f}" for k, v in mins.items()) +
               f", other campaign-8 validation episodes {min((c['first_chunk_min_maxabs_vs_other_c8_validation_episodes'] or 0) for c in Ch):.3f}. "
               f"Differs from all in {sum(c['differs_from_all'] for c in Ch)} of {len(Ch)}; noise seed equal to campaign 2's in "
               f"{sum(c['noise_seed_equal_c2'] for c in Ch)}; differs from campaign 4's (seed 0) in {sum(c['noise_seed_differs_c4'] for c in Ch)}. "
               f"Executed row vs campaign 4 3 mm, mean |diff| median {np.median([c['row0_meanabs_vs_c4_3mm'] for c in Ch]):.4f}.\n")
    F = C["format"]
    ok4 = bool(F) and not F["npz_only_c4"] and not F["rec_only_c4"]
    res["4"] = ok4
    out.append(f"\n## (4) recording format vs campaign 4: {pf(ok4)}\n\nnpz arrays only in campaign 4: {F.get('npz_only_c4')}; "
               f"only in campaign 8: {F.get('npz_only_c8')}; record fields only in campaign 4: {F.get('rec_only_c4')}; only "
               f"in campaign 8: {F.get('rec_only_c8')}; meta_json fields only in campaign 8: {F.get('meta_json_only_c8')}.\n")
    R = C["reg0"]
    ok5 = len(R) == 2 and all(not r.get("error") and r["success"][0] == r["success"][1] for r in R)
    res["5"] = ok5
    out.append(f"\n## (5) regression: noise seed 0 through the new module vs the campaign-4 3 mm episode: {pf(ok5)}\n")
    for r in R:
        if r.get("error"):
            out.append(f"- {r['key'][-60:]}: ERROR {r['error'][:100]}"); continue
        out.append(f"- {r['key'].split('/')[-1][:70]}: outcome {r['success'][1]} / {r['success'][0]}, T {r['T'][1]} / {r['T'][0]}, "
                   f"{r['arrays_compared']} arrays compared, differing: {', '.join(f'{k}: {v}' for k, v in r['arrays_differing'].items()) or 'none'}"
                   f" -> bit-identical {r['bit_identical']}")
    fo, res["6"] = finite_md(C.get("finite", {}), "(6) = (f)")
    out += fo
    return out, res


def main():
    t = time.strftime("%Y-%m-%d %H:%M")
    for src, dst, fn, title, prelude in (
            (VS, OUTB / "sensor", sensor_md, "Campaign 7 (Gaussian image noise, sd 2): validation before launch",
             "Code: src/aprollout/rollout_sensor.py (+ src/aprollout/retry_queue.py). Raw outputs: "
             "data/smolvla_nominal/_validate_sensor/{a_sd0, bcd_sd2, c_sd0, d_rerun}; numbers: "
             "data/smolvla_nominal/_validate_sensor/checks.json (scripts/sensor_validate.py)."),
            (VP, OUTB / "perturb_rep", perturb_md, "Campaign 8 (replicates of the 3 mm displaced scenes): validation before launch",
             "Code: src/aprollout/rollout_perturb_rep.py (+ retry_queue.py). Raw outputs: "
             "data/smolvla_nominal/_validate_perturb_rep/{rep, reg0}; numbers: data/smolvla_nominal/_validate_perturb_rep/checks.json "
             "(scripts/perturb_rep_validate.py).")):
        dst.mkdir(parents=True, exist_ok=True)
        if not src.exists():
            (dst / "validation_gate.json").write_text(json.dumps(dict(complete=False, pass_=False, written=t)))
            continue
        C = json.loads(src.read_text())
        body, res = fn(C)
        ok = all(res.values())
        md = [f"# {title} ([exp-T7], written {t} by scripts/t7_validation_md.py)\n", prelude + "\n",
              f"**Verdict: {'ALL CHECKS PASS' if ok else 'FAIL: ' + ', '.join(k for k, v in res.items() if not v)}** "
              f"(criteria in the docstring of scripts/t7_validation_md.py, fixed before any validation episode finished except the "
              f"amendment of (f) by the lead after the first evaluation, see (f)).\n"] + body
        (dst / "validation.md").write_text("\n".join(md) + "\n")
        (dst / "validation_gate.json").write_text(json.dumps(dict(complete=True, pass_=ok, checks=res, written=t, f_rule="amended by the lead after the first evaluation: campaign-2 0.01-99.99 percentile span x 1.5 per dimension; first gate kept as validation_gate_v1_20261119-1637.json")))
        print(dst / "validation.md", "PASS" if ok else "FAIL", res)


if __name__ == "__main__":
    main()
