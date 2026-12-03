"""[exp-S] Validation of the campaign-4 perturbation hook (aprollout.rollout_perturb).

  python scripts/perturb_validate.py     (rollout env: source env_rollout.sh)

Reads data/smolvla_nominal/_validate_perturb/{run1,rerun} and campaign1; writes
data/smolvla_nominal/_validate_perturb/checks.json and prints a summary.
 1. delta = 0 (dry level) vs the campaign-1 noise-seed-0 episode: every npz array bit for bit (except infer_ms
    and meta_json), outcome / length from episodes.jsonl, sim state after init and at the first policy observation.
 2. delta = 0.1 / 1 / 10 mm vs delta = 0 of the same scene: read-back displacement, which entries of the simulator
    state differ (must be only the object free-joint x, y), fixtures / model / reset state, settling drift at the first
    policy observation, first camera images.
 3. rerun vs run1: every npz array bit for bit (except infer_ms, meta_json) + outcome.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
V = RUN / "data/smolvla_nominal/_validate_perturb"
C1 = RUN / "data/smolvla_nominal/campaign1"
SKIP = {"infer_ms", "meta_json"}


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def load(camp, rec):
    with np.load(camp / rec["file"], allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or a.dtype != b.dtype:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def compare_all(a, b, keys=None):
    keys = sorted((set(a) & set(b)) - SKIP) if keys is None else keys
    bad = [k for k in keys if not same(a[k], b[k])]
    return dict(n_arrays_compared=len(keys), differing=bad, only_in_first=sorted(set(a) - set(b)),
                only_in_second=sorted(set(b) - set(a)))


def main():
    r1 = {(r["task_id"], r["init"], r["perturb_um"]): r for r in rj(V / "run1/episodes.jsonl")}
    rr = {(r["task_id"], r["init"], r["perturb_um"]): r for r in rj(V / "rerun/episodes.jsonl")} \
        if (V / "rerun/episodes.jsonl").exists() else {}
    c1 = {(r["task_id"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10" and r["seed"] == 0}
    errs = {k: r["error"] for k, r in {**r1, **rr}.items() if r.get("error")}
    out = dict(errors={str(k): v.strip().splitlines()[-1] for k, v in errs.items()})
    scenes = sorted({(t, i) for t, i, um in r1 if um == 0})
    # ---------------- check 1
    ch1 = []
    for t, i in scenes:
        a_rec, b_rec = r1[(t, i, 0)], c1[(t, i)]
        a, b = load(V / "run1", a_rec), load(C1, b_rec)
        cmp = compare_all(a, b)
        ma, mb = json.loads(str(a["meta_json"])), json.loads(str(b["meta_json"]))
        meta_diff = sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k)
                           and not k.startswith("perturb")
                           and k not in ("key", "sw", "sw_id", "scene_of", "gpu", "host",
                                         # campaign-1 records carry no reset fields (implicit: reset seed of its own
                                         # seed 0, reset index init % 10 + 1); compared by value below
                                         "reset_index", "reset_seed_from_seed"))
        assert ma["reset_seed"] == mb["reset_seed"] and ma["reset_index"] == i % 10 + 1, (ma["reset_seed"], mb["reset_seed"])
        ch1.append(dict(task_id=t, init=i, c1_key=b_rec["key"],
                        outcome=(a_rec["success"], b_rec["success"]), T=(a_rec["T"], b_rec["T"]),
                        n_calls=(a_rec["n_calls"], b_rec["n_calls"]),
                        end_reason=(a_rec["end_reason"], b_rec["end_reason"]),
                        sim_state_after_init_equal=same(a["sim_state_after_init"], b["sim_state_after_init"]),
                        sim_state_first_obs_equal=same(a["sim_state_settled"], b["sim_state_settled"]),
                        chunks_env_equal=same(a["chunks_env"], b["chunks_env"]), action_equal=same(a["action"], b["action"]),
                        call_state_equal=same(a["call_state"], b["call_state"]),
                        init_file_state_equals_displaced=same(a["sim_state_init_file"], a["sim_state_after_init"]),
                        redraws=a["perturb_redraws"].tolist(), flag=bool(a["perturb_flag"]),
                        meta_fields_differing=meta_diff, arrays=cmp,
                        PASS=bool(not cmp["differing"] and a_rec["success"] == b_rec["success"] and a_rec["T"] == b_rec["T"]
                                  and not meta_diff and not cmp["only_in_second"])))
    out["check1_delta0_vs_campaign1"] = ch1
    # ---------------- check 1b (diagnostic for the scene that differs from campaign 1): the same episode re-run
    # today with the hook (delta 0, twice more) and with the UNMODIFIED rollout_nominal worker
    diag = {}
    for name in ["diag_hook_a", "diag_hook_b", "diag_orig"]:
        if (V / name / "episodes.jsonl").exists():
            rec = rj(V / name / "episodes.jsonl")[0]
            diag[name] = (rec, load(V / name, rec))
    if diag:
        rec0 = r1[(8, 2, 0)]
        ref = load(V / "run1", rec0)
        c1z = load(C1, c1[(8, 2)])

        def first_call_diff(a, b):
            n = min(len(a["chunks_env"]), len(b["chunks_env"]))
            d = [k for k in range(n) if not (same(a["emb"][k], b["emb"][k]) and same(a["chunks_env"][k], b["chunks_env"][k]))]
            return d[0] if d else None
        out["check1b_task8_init2_reruns"] = {
            name: dict(outcome=rec["success"], T=rec["T"], vs_run1_delta0=compare_all(z, ref),
                       first_differing_call_vs_campaign1=first_call_diff(z, c1z))
            for name, (rec, z) in diag.items()}
        out["check1b_task8_init2_reruns"]["run1_delta0"] = dict(
            first_differing_call_vs_campaign1=first_call_diff(ref, c1z),
            emb_maxdiff_at_that_call=float(np.abs(ref["emb"][39].astype(np.float64) - c1z["emb"][39]).max()),
            chunks_maxdiff_at_that_call=float(np.abs(ref["chunks"][39].astype(np.float64) - c1z["chunks"][39]).max()),
            call_state_equal_at_that_call=same(ref["call_state"][39], c1z["call_state"][39]))
    # ---------------- check 2
    ch2 = []
    for (t, i, um), rec in sorted(r1.items()):
        if um == 0 or rec.get("error"):
            continue
        p, z = load(V / "run1", rec), load(V / "run1", r1[(t, i, 0)])
        d = um * 1e-6
        dxdy = p["perturb_dxdy"]
        rb = p["perturb_pos_after"] - p["perturb_pos_before"]
        want = np.c_[dxdy, np.zeros(len(dxdy))]
        # which state entries differ from the delta = 0 episode right after set_init_state
        s_p, s_z = p["sim_state_after_init"], z["sim_state_after_init"]
        diff_idx = np.flatnonzero(s_p != s_z)
        allowed = sorted({1 + int(a) for a in p["perturb_qpos_adr"]} | {2 + int(a) for a in p["perturb_qpos_adr"]})
        unexpected = sorted(set(diff_idx.tolist()) - set(allowed))
        fixed = {k: same(p[k], z[k]) for k in ["fixture_pos", "fixture_quat", "model_body_pos", "model_body_quat",
                                                 "model_xml_zlib", "sim_state_after_reset", "fixture_names", "body_names"]}
        exp_first = z["perturb_pos_first_obs"] + want  # unperturbed first-obs position + intended displacement
        sett = p["perturb_pos_first_obs"] - exp_first
        ch2.append(dict(
            task_id=t, init=i, delta_mm=um / 1000, objects=p["perturb_obj_names"].tolist(),
            displacement_norm_minus_delta_max=float(np.abs(np.hypot(dxdy[:, 0], dxdy[:, 1]) - d).max()),
            readback_err_max_m=float(np.abs(rb - want).max()),
            readback_xy_norm=np.hypot(rb[:, 0], rb[:, 1]).tolist(),
            quat_change_max=float(np.abs(p["perturb_quat_after"] - p["perturb_quat_before"]).max()),
            pos_before_equals_delta0_after=same(p["perturb_pos_before"], z["perturb_pos_after"]),
            state_entries_differing=len(diff_idx), state_entries_allowed=len(allowed),
            state_entries_unexpected=unexpected,
            max_abs_diff_allowed_entries=float(np.abs(s_p - s_z)[allowed].max()),
            fixtures_model_reset_identical=fixed,
            redraws=p["perturb_redraws"].tolist(), flag=bool(p["perturb_flag"]),
            excess_final_m=p["perturb_excess_final"].tolist(), env_excess_m=p["perturb_env_excess"].tolist(),
            settle_vs_intended_xy_norm_m=np.hypot(sett[:, 0], sett[:, 1]).tolist(),
            settle_vs_intended_z_m=sett[:, 2].tolist(),
            drift_after_to_first_obs_m=np.linalg.norm(p["perturb_pos_first_obs"] - p["perturb_pos_after"], axis=1).tolist(),
            drift_after_to_first_obs_delta0_m=np.linalg.norm(z["perturb_pos_first_obs"] - z["perturb_pos_after"],
                                                             axis=1).tolist(),
            outcome=(rec["success"], r1[(t, i, 0)]["success"]), T=(rec["T"], r1[(t, i, 0)]["T"]),
            first_call_state_maxdiff=float(np.abs(p["call_state"][0] - z["call_state"][0]).max()),
            first_chunk_env_maxdiff=float(np.abs(p["chunks_env"][0].astype(np.float64) - z["chunks_env"][0]).max())))
        # state = [time, qpos, qvel]: any differing entry outside the object x, y qpos (incl. time, robot / fixture
        # joints, all qvel) is listed in state_entries_unexpected
        ch2[-1]["time_equal"] = bool(s_p[0] == s_z[0])
        img = {}
        for cam in ["first_img_agentview", "first_img_wrist"]:
            a, b = p[cam].astype(np.int16), z[cam].astype(np.int16)
            dd = np.abs(a - b)
            img[cam] = dict(max_abs=int(dd.max()), n_pixels_differing=int((dd.max(axis=-1) > 0).sum()),
                            n_pixels=int(dd.shape[0] * dd.shape[1]), mean_abs=float(dd.mean()))
        ch2[-1]["first_images_vs_delta0"] = img
        ch2[-1]["PASS"] = bool(ch2[-1]["readback_err_max_m"] <= 1e-6 and not unexpected and all(fixed.values())
                               and ch2[-1]["quat_change_max"] == 0 and ch2[-1]["pos_before_equals_delta0_after"]
                               and ch2[-1]["time_equal"])
    out["check2_perturbed_vs_delta0"] = ch2
    # ---------------- check 3
    ch3 = []
    for k, rec in sorted(rr.items()):
        a, b = load(V / "rerun", rec), load(V / "run1", r1[k])
        cmp = compare_all(a, b)
        ch3.append(dict(task_id=k[0], init=k[1], delta_mm=k[2] / 1000, outcome=(rec["success"], r1[k]["success"]),
                        T=(rec["T"], r1[k]["T"]), arrays=cmp,
                        jsonl_perturb_objects_equal=rec.get("perturb_objects") == r1[k].get("perturb_objects"),
                        PASS=bool(not cmp["differing"] and rec["success"] == r1[k]["success"] and rec["T"] == r1[k]["T"]
                                  and rec.get("perturb_objects") == r1[k].get("perturb_objects"))))
    out["check3_rerun"] = ch3
    out["ALL_PASS"] = dict(check1=all(x["PASS"] for x in ch1) and len(ch1) == 4,
                           check2=all(x["PASS"] for x in ch2) and len(ch2) == 9,
                           check3=all(x["PASS"] for x in ch3) and len(ch3) == 2, no_errors=not errs)
    json.dump(out, open(V / "checks.json", "w"), indent=1, default=str)
    json.dump(out, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main()
