"""[exp-R5] Validation of the re-plan-5 code path (src/aprollout/rollout_replan.py) before campaign 5.

  python scripts/replan_validate.py      (rollout env or analysis env; CPU only; read-only on campaigns 1 / 2)

Inputs: data/smolvla_nominal/_validate_replan_r10 (preset replan10_validate: 6 LIVING_ROOM episodes of campaign 2,
re-plan 10 through rollout_replan) and data/smolvla_nominal/_validate_replan_r5 (preset replan5_validate: 20 cells,
2 per task, noise seeds 0 / 2 / 3, re-plan 5).
Checks:
  (a) regression: every array of the re-plan-10 re-run vs the campaign-2 recording of the same key (exact equality;
      infer_ms (timing) and meta_json (text: sw / host / gpu fields) are listed separately), outcome and T.
  (b) scene identity: re-plan-5 episode vs the campaign-1 seed-0 episode of its cell: sim state after reset (incl.
      and excl. the time entry), after set_init_state, after the 10 settle steps (= state at the first policy call),
      fixture names / pos / quat, model body names / pos / quat, model XML text, first proprio state; for contrast
      the same against campaign-1 seed 1 (fixture-shifted in KITCHEN / STUDY tasks).
  (c) noise identity: first-call chunk (chunks[0], all 6 rows, normalised fp16; chunks_env[0]) and first-call
      embedding of the re-plan-5 episode vs the re-plan-10 episode with the same cell AND noise seed (seed 0:
      campaign 1; seeds 2, 3: campaign 2); second call for contrast (made at step 5 vs step 10, must differ).
  (d) call schedule: call_t = 0, 5, 10, ...; n_calls = ceil(T / 5); executed action at step t = row 0 of chunk
      floor(t / 5) at position t mod 5 (within fp16 rounding of chunks_env) -- and NOT the re-plan-10 schedule
      position (t mod 10 of chunk floor(t / 10)); meta replan = 5, max_steps = 500 (unchanged), T <= 500.
Out: data/smolvla_nominal/_validate_replan_r5/checks.json (all numbers) + a printed summary.
"""
from __future__ import annotations

import json
import math
import zlib
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C1 = RUN / "data/smolvla_nominal/campaign1"
C2 = RUN / "data/smolvla_nominal/campaign2"
V10 = RUN / "data/smolvla_nominal/_validate_replan_r10"
V5 = RUN / "data/smolvla_nominal/_validate_replan_r5"
KITCHEN_LIKE = ("KITCHEN", "STUDY")


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def mad(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return f"shape {a.shape} vs {b.shape}"
    if a.dtype.kind in "US":
        return 0.0 if np.array_equal(a, b) else "differs"
    if a.size == 0:
        return 0.0
    return float(np.nanmax(np.abs(a.astype(np.float64) - b.astype(np.float64))))


def load(p):
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def xml(z):
    return zlib.decompress(z["model_xml_zlib"].tobytes()).decode()


def xml_norm(s):
    import re
    return re.sub(r'\s*content_type="[^"]*"', "", s)


def check_a():
    out = []
    c2 = {r["key"]: r for r in rj(C2 / "episodes.jsonl")}
    for r in rj(V10 / "episodes.jsonl"):
        ref = c2[r["key"]]
        A, B = load(V10 / r["file"]), load(C2 / ref["file"])
        diff = {}
        for k in sorted(set(A) | set(B)):
            if k in ("infer_ms", "meta_json"):
                continue
            if k not in A or k not in B:
                diff[k] = "missing"
                continue
            if not (A[k].shape == B[k].shape and np.array_equal(A[k], B[k], equal_nan=A[k].dtype.kind == "f")):
                diff[k] = mad(A[k], B[k])
                if k == "model_xml_zlib":
                    diff[k] = f"text differs; equal after removing content_type attributes: {xml_norm(xml(A)) == xml_norm(xml(B))}"
        ma, mb = json.loads(str(A["meta_json"])), json.loads(str(B["meta_json"]))
        meta_diff = sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k))
        out.append(dict(key=r["key"], seed=r["seed"], init=r["init"], success_new=r["success"],
                        success_c2=ref["success"], T_new=r["T"], T_c2=ref["T"], n_calls_new=r["n_calls"],
                        n_calls_c2=ref["n_calls"], replan_meta=ma["replan"], n_arrays=len(set(A) - {"infer_ms", "meta_json"}),
                        arrays_differing=diff, meta_json_fields_differing=meta_diff, gpu_c2=ref["gpu"], gpu_new=r["gpu"],
                        bit_identical=not diff and r["success"] == ref["success"] and r["T"] == ref["T"],
                        identical_except_xml_content_type=(set(diff) <= {"model_xml_zlib"} and
                                                           (not diff or diff["model_xml_zlib"].endswith("True")) and
                                                           r["success"] == ref["success"] and r["T"] == ref["T"])))
    return out


def same_noise_ref(task, seed, init):
    if seed == 0:
        recs = {(r["task"], r["seed"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10"}
        return C1, recs[(task, 0, init)]
    recs = {(r["task"], r["seed"], r["init"]): r for r in rj(C2 / "episodes.jsonl")}
    return C2, recs[(task, seed, init)]


def check_bcd():
    c1 = {(r["task"], r["seed"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10"}
    meta = json.load(open(V5 / "meta.json"))
    out = []
    for r in rj(V5 / "episodes.jsonl"):
        assert not r.get("error"), r["error"]
        A = load(V5 / r["file"])
        mA = json.loads(str(A["meta_json"]))
        rec = dict(key=r["key"], task=r["task"], task_id=r["task_id"], seed=r["seed"], init=r["init"],
                   reset_index=r["reset_index"], n_dummy_resets=r.get("n_dummy_resets"),
                   env_recreated=r.get("env_recreated_for_reset_index"), T=r["T"], success=r["success"],
                   n_calls=r["n_calls"], gpu=r["gpu"])
        # ---------------- (b)
        for ref_seed in (0, 1):
            B = load(C1 / c1[(r["task"], ref_seed, r["init"])]["file"])
            d = dict(sim_after_reset=mad(A["sim_state_after_reset"], B["sim_state_after_reset"]),
                     sim_after_reset_no_time=mad(A["sim_state_after_reset"][1:], B["sim_state_after_reset"][1:]),
                     sim_after_init=mad(A["sim_state_after_init"], B["sim_state_after_init"]),
                     sim_settled=mad(A["sim_state_settled"], B["sim_state_settled"]),
                     fixture_names_equal=bool(np.array_equal(A["fixture_names"], B["fixture_names"])),
                     n_fixtures=int(len(A["fixture_names"])),
                     fixture_pos=mad(A["fixture_pos"], B["fixture_pos"]),
                     fixture_quat=mad(A["fixture_quat"], B["fixture_quat"]),
                     body_names_equal=bool(np.array_equal(A["body_names"], B["body_names"])),
                     model_body_pos=mad(A["model_body_pos"], B["model_body_pos"]),
                     model_body_quat=mad(A["model_body_quat"], B["model_body_quat"]),
                     xml_equal=xml(A) == xml(B), xml_equal_wo_content_type=xml_norm(xml(A)) == xml_norm(xml(B)),
                     call_state0=mad(A["call_state"][0], B["call_state"][0]),
                     reset_seed_equal=mA["reset_seed"] == json.loads(str(B["meta_json"]))["reset_seed"])
            rec[f"scene_vs_c1_seed{ref_seed}"] = d
        # ---------------- (c)
        camp, ref = same_noise_ref(r["task"], r["seed"], r["init"])
        B = load(camp / ref["file"])
        mB = json.loads(str(B["meta_json"]))
        rec["noise"] = dict(
            ref=f"{camp.name}:{ref['key'].split('|', 1)[1]}", ref_replan=mB["replan"],
            noise_seed_equal=mA["noise_seed"] == mB["noise_seed"],
            chunk0_all_rows_norm=mad(A["chunks"][0], B["chunks"][0]),
            chunk0_bit_identical=bool(np.array_equal(A["chunks"][0], B["chunks"][0])),
            chunk0_env_all_rows=mad(A["chunks_env"][0], B["chunks_env"][0]),
            chunk0_per_row_norm=[mad(A["chunks"][0, i], B["chunks"][0, i]) for i in range(A["chunks"].shape[1])],
            emb0=mad(A["emb"][0], B["emb"][0]), emb0_bit_identical=bool(np.array_equal(A["emb"][0], B["emb"][0])),
            call_state0=mad(A["call_state"][0], B["call_state"][0]),
            first5_actions=mad(A["action"][:5], B["action"][:5]),
            chunk1_norm_contrast=mad(A["chunks"][1], B["chunks"][1]) if len(B["chunks"]) > 1 else None,
            # scale reference: typical size of a chunk value and difference between noise seeds at call 0
            chunk0_row0_norm_absmean=float(np.abs(A["chunks"][0, 0].astype(np.float64)).mean()))
        # ---------------- (d)
        T, r_ = int(r["T"]), 5
        act, ce = A["action"].astype(np.float64), A["chunks_env"].astype(np.float64)
        t = np.arange(T)
        sched5 = ce[t // r_, 0, t % r_]
        ok10 = (t // 10) < len(ce)
        sched10 = ce[(t // 10)[ok10], 0, (t % 10)[ok10]]
        rec["schedule"] = dict(
            meta_replan=mA["replan"], camp_meta_replan=meta["replan"], record_replan=r.get("replan"),
            max_steps=mA["max_steps"], T=T, T_le_max=T <= mA["max_steps"],
            fail_ends_at_limit=(r["success"] or T == mA["max_steps"]),
            n_calls=int(len(A["call_t"])), ceil_T_5=math.ceil(T / 5), call_t_ok=bool(np.array_equal(A["call_t"], np.arange(0, T, 5))),
            n_chunks=int(len(ce)), action_vs_5sched_maxabs=float(np.abs(act - sched5).max()),
            action_vs_5sched_maxrel=float((np.abs(act - sched5) / np.maximum(np.abs(act), 1e-3)).max()),
            action_vs_10sched_maxabs=float(np.abs(act[ok10] - sched10).max()),
            share_steps_matching_10sched=float(np.mean(np.all(np.abs(act[ok10] - sched10) <= 2e-3 * np.maximum(np.abs(act[ok10]), 1), axis=1))))
        out.append(rec)
    return out


def main():
    A = check_a()
    BCD = check_bcd()
    res = dict(a=A, bcd=BCD)
    (V5 / "checks.json").write_text(json.dumps(res, indent=1, default=str))
    print("(a) regression, re-plan 10 through rollout_replan vs campaign 2:")
    for x in A:
        print(f"  {x['key'].split('/')[1][:40]}|s{x['seed']}|i{x['init']}: succ {x['success_c2']}->{x['success_new']} "
              f"T {x['T_c2']}->{x['T_new']} calls {x['n_calls_c2']}->{x['n_calls_new']} replan {x['replan_meta']} "
              f"arrays differing {x['arrays_differing'] or 'none'} (of {x['n_arrays']}); meta fields differing "
              f"{x['meta_json_fields_differing']}; gpu c2 {x['gpu_c2']} new {x['gpu_new']}")
    print(f"  bit-identical: {sum(x['bit_identical'] for x in A)}/{len(A)}; identical except the model-XML "
          f"content_type attribute: {sum(x['identical_except_xml_content_type'] for x in A)}/{len(A)}")
    print("\n(b) scene vs campaign-1 seed 0 [contrast seed 1] | (c) first chunk vs same-noise re-plan-10 | (d) schedule")
    keys_b = ["sim_after_reset_no_time", "sim_after_init", "sim_settled", "fixture_pos", "fixture_quat", "model_body_pos",
              "model_body_quat", "call_state0"]
    worst = {k: 0.0 for k in keys_b}
    for x in BCD:
        s0, s1, n, s = x["scene_vs_c1_seed0"], x["scene_vs_c1_seed1"], x["noise"], x["schedule"]
        for k in keys_b:
            worst[k] = max(worst[k], s0[k] if isinstance(s0[k], float) else np.inf)
        print(f"  t{x['task_id']} {x['task'].split('/')[1][:22]:22s} s{x['seed']} i{x['init']:2d} ri{x['reset_index']:2d} "
              f"dummy {x['n_dummy_resets']} recreate {x['env_recreated']}: nfix {s0['n_fixtures']} "
              f"settled {s0['sim_settled']:.3g} fixpos {s0['fixture_pos']:.3g} xml {s0['xml_equal']}/{s0['xml_equal_wo_content_type']} "
              f"[seed1: settled {s1['sim_settled']:.3g} fixpos {s1['fixture_pos'] if isinstance(s1['fixture_pos'], str) else round(s1['fixture_pos'], 4)}] | "
              f"chunk0 {n['chunk0_all_rows_norm']:.3g} (bit {n['chunk0_bit_identical']}) emb0 {n['emb0']:.3g} chunk1 {n['chunk1_norm_contrast']} "
              f"ref {n['ref']} r{n['ref_replan']} | T {s['T']} calls {s['n_calls']}={s['ceil_T_5']} call_t {s['call_t_ok']} "
              f"act-5sched {s['action_vs_5sched_maxabs']:.2g} act-10sched {s['action_vs_10sched_maxabs']:.2g}")
    print("  worst |diff| vs campaign-1 seed 0 over all episodes:", {k: f"{v:.3g}" for k, v in worst.items()})


if __name__ == "__main__":
    main()
