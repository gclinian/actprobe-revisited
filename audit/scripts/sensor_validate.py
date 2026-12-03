"""[exp-T7] Validation of the campaign-7 code path (src/aprollout/rollout_sensor.py): checks (a)-(e) -> json + printout.

  python scripts/sensor_validate.py [--pi05-window "10:00,10:24,10:26,11:40"]   (rollout or analysis env; CPU only)

Inputs (data/smolvla_nominal/_validate_sensor/): a_sd0 (sensor0_validate: 6 LIVING_ROOM campaign-2 keys, sd 0),
bcd_sd2 (sensor_validate: 20 cells, 2 per task, seeds 0/2/3, sd 2, DIAG), c_sd0 (sensor0_validate_c: 3 of those cells,
sd 0, DIAG), d_rerun (sensor_validate_rerun: 2 of the bcd_sd2 episodes again, DIAG). Read-only on campaigns 1, 2, 4.
Checks:
  (a) a_sd0 vs the campaign-2 recording of the same key: every common npz array exactly (infer_ms timing and meta_json
      text listed separately; model_xml_zlib compared also with the content_type attributes removed), outcome, T; the
      arrays added by rollout_sensor listed; realised image difference must be 0 at every call.
  (b) bcd_sd2 episode vs the campaign-1 seed-0 episode of its cell: sim state after reset / set_init_state / settle
      steps, fixture names / pos / quat, model body names / pos / quat, model XML (normalised), first proprio state;
      the clean call-0 images (diag) vs campaign 4's level-0 first-call images of the same scene.
  (c) noise: per-call realised difference noisy - clean (img_noise_stats, img_noise_corr: every call of every
      bcd_sd2 episode; diag_noise_fields: first 3 calls, recomputed here independently); first-call chunk of the noisy
      episode vs the clean recording with the same cell and noise seed (campaign 1 seed 0 / campaign 2 seeds 2, 3),
      normalised units (stored fp16 `chunks`, the policy's output space) and env units; flow-noise identity: per-call
      flow_eps_md5 of the sd-0 run (c_sd0) == that of the sd-2 run (bcd_sd2) of the same cell on every common call, and
      the sd-0 run's first chunk / embedding == the clean recording.
  (d) d_rerun vs bcd_sd2: outcome, T, every array.
  (f) every recorded float array finite; executed actions and recorded chunks (env and normalised units) inside the
      per-dimension min / max of campaign 2 (scripts/t7_finite.py, results/sensor/c2_ranges.json).
  (e) memory (logs/sensor/gpu_log.csv, per-process) and speed (episode wall time, inference ms) per worker; pi0.5
      campaign-6 rate on GPU 0 in windows given by --pi05-window (before / during validation).
Out: data/smolvla_nominal/_validate_sensor/checks.json.
"""
from __future__ import annotations

import argparse
import json
import re
import zlib
from datetime import datetime
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C1, C2, C4 = (RUN / f"data/smolvla_nominal/campaign{i}" for i in (1, 2, 4))
import os
V = Path(os.environ.get("SENSOR_VDIR", RUN / "data/smolvla_nominal/_validate_sensor"))
ADDED = {"image_noise_sd", "image_noise_seed", "img_noise_stats", "img_noise_corr", "flow_eps_md5",
         "diag_clean_img0_agentview", "diag_clean_img0_wrist", "diag_noise_fields"}


def rj(p):
    out = []
    if Path(p).exists():
        for l in open(p):
            if l.strip():
                out.append(json.loads(l))
    return out


def last(p):
    return {r["key"]: r for r in rj(p)}


def load(p):
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def mad(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return f"shape {a.shape} vs {b.shape}"
    if a.dtype.kind in "US":
        return 0.0 if np.array_equal(a, b) else "differs"
    if a.size == 0:
        return 0.0
    return float(np.nanmax(np.abs(a.astype(np.float64) - b.astype(np.float64))))


def xml_norm(z):
    return re.sub(r'\s*content_type="[^"]*"', "", zlib.decompress(z["model_xml_zlib"].tobytes()).decode())


def compare_all(A, B, skip=("infer_ms", "meta_json")):
    diff, extra = {}, sorted(set(A) - set(B))
    for k in sorted(set(A) & set(B)):
        if k in skip:
            continue
        if not (A[k].shape == B[k].shape and np.array_equal(A[k], B[k], equal_nan=A[k].dtype.kind == "f")):
            diff[k] = mad(A[k], B[k])
            if k == "model_xml_zlib":
                diff[k] = f"text differs; equal after removing content_type attributes: {xml_norm(A) == xml_norm(B)}"
    missing = sorted(set(B) - set(A))
    return diff, extra, missing


def ref_clean(task, seed, init):
    if seed in (0, 1):
        recs = {(r["task"], r["seed"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10"}
        return C1, recs[(task, seed, init)]
    recs = {(r["task"], r["seed"], r["init"]): r for r in rj(C2 / "episodes.jsonl")}
    return C2, recs[(task, seed, init)]


def check_a():
    out = []
    c2 = last(C2 / "episodes.jsonl")
    for k, r in last(V / "a_sd0/episodes.jsonl").items():
        if r.get("error"):
            out.append(dict(key=k, error=r["error"].strip().splitlines()[-1])); continue
        ref = c2[k]
        A, B = load(V / "a_sd0" / r["file"]), load(C2 / ref["file"])
        diff, extra, missing = compare_all(A, B)
        ma, mb = json.loads(str(A["meta_json"])), json.loads(str(B["meta_json"]))
        st = A["img_noise_stats"]
        out.append(dict(key=k, seed=r["seed"], init=r["init"], task=r["task"], success_new=r["success"],
                        success_c2=ref["success"], T_new=r["T"], T_c2=ref["T"], n_calls=r["n_calls"],
                        n_arrays_compared=len((set(A) & set(B)) - {"infer_ms", "meta_json"}), arrays_differing=diff,
                        arrays_added=extra, arrays_missing=missing,
                        meta_json_fields_differing=sorted(x for x in set(ma) | set(mb) if ma.get(x) != mb.get(x)),
                        image_diff_max_abs_all_calls=float(st[..., 3].max()), gpu_c2=ref["gpu"], gpu_new=r["gpu"],
                        bit_identical=(not diff and r["success"] == ref["success"] and r["T"] == ref["T"]),
                        identical_except_xml_content_type=(set(diff) <= {"model_xml_zlib"} and
                                                           (not diff or diff["model_xml_zlib"].endswith("True")) and
                                                           r["success"] == ref["success"] and r["T"] == ref["T"])))
    return out


SCENE_KEYS = ["sim_state_after_reset", "sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
              "model_body_pos", "model_body_quat"]


def check_b():
    c1 = {(r["task"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10" and r["seed"] == 0}
    c4 = {(r["task"], r["init"]): r for r in rj(C4 / "episodes.jsonl") if r["perturb_um"] == 0}
    out = []
    for k, r in last(V / "bcd_sd2/episodes.jsonl").items():
        if r.get("error"):
            out.append(dict(key=k, error=r["error"].strip().splitlines()[-1])); continue
        A = load(V / "bcd_sd2" / r["file"])
        B = load(C1 / c1[(r["task"], r["init"])]["file"])
        d = {x: mad(A[x], B[x]) for x in SCENE_KEYS}
        d["sim_state_after_reset_excl_time"] = mad(A["sim_state_after_reset"][1:], B["sim_state_after_reset"][1:])
        d["call_state0"] = mad(A["call_state"][0], B["call_state"][0])
        names_eq = bool(np.array_equal(A["fixture_names"], B["fixture_names"]) and np.array_equal(A["body_names"], B["body_names"]))
        Z = load(C4 / c4[(r["task"], r["init"])]["file"])
        img_a = mad(A["diag_clean_img0_agentview"], Z["first_img_agentview"])
        img_w = mad(A["diag_clean_img0_wrist"], Z["first_img_wrist"])
        out.append(dict(key=k, task=r["task"], task_id=r["task_id"], seed=r["seed"], init=r["init"],
                        reset_index=r["reset_index"], n_dummy_resets=r.get("n_dummy_resets"),
                        env_recreated=r.get("env_recreated_for_reset_index"), reset_seed_equal=r["reset_seed"] == zlib.crc32(f"reset|0|{r['init']}|{r['task']}".encode()) % (2 ** 31),
                        n_fixtures=r["n_fixtures"], scene_maxabs=d, names_equal=names_eq,
                        xml_equal_normalised=xml_norm(A) == xml_norm(B),
                        clean_img0_vs_c4_level0_first_img=dict(agentview=img_a, wrist=img_w),
                        scene_identical=all(v == 0.0 for v in d.values()) and names_eq,
                        success=r["success"], T=r["T"], n_calls=r["n_calls"]))
    return out


def expected_noise(clean, sd):
    """Exact mean / sd (over pixels) of clip(rint(x + N(0, sd^2)), 0, 255) - x for the given clean uint8 image, and the
    standard error of the realised pixel mean (independent pixels)."""
    from scipy.stats import norm
    k = np.arange(-60, 61)
    pk = norm.cdf((k + 0.5) / sd) - norm.cdf((k - 0.5) / sd)
    x = np.arange(256)[:, None]
    v = np.clip(x + k[None, :], 0, 255) - x                      # (256, K) realised difference for each offset
    m = (pk * v).sum(1); m2 = (pk * v ** 2).sum(1)
    h = np.bincount(np.asarray(clean).ravel(), minlength=256).astype(np.float64)
    N = h.sum()
    mean = float((h * m).sum() / N)
    var_tot = float((h * m2).sum() / N - mean ** 2)
    se_mean = float(np.sqrt((h * (m2 - m ** 2)).sum() / N / N))
    return dict(mean=mean, sd=float(np.sqrt(var_tot)), se_mean=se_mean, se_sd=float(np.sqrt(var_tot) / np.sqrt(2 * N)))


def noise_stats_episode(A):
    st, cr = A["img_noise_stats"], A["img_noise_corr"]  # (n, 2, 4), (n, 3)
    F = A["diag_noise_fields"].astype(np.float64)        # (<=3, 2, H, W, 3)
    rec = dict(n_calls=int(len(st)),
               realised_mean=[float(st[:, c, 0].mean()) for c in (0, 1)],
               realised_sd_mean=[float(st[:, c, 1].mean()) for c in (0, 1)],
               realised_sd_min=[float(st[:, c, 1].min()) for c in (0, 1)],
               realised_sd_max=[float(st[:, c, 1].max()) for c in (0, 1)],
               frac_clipped_mean=[float(st[:, c, 2].mean()) for c in (0, 1)],
               max_abs_diff=[float(st[:, c, 3].max()) for c in (0, 1)],
               corr_consecutive_agent=dict(mean=float(np.nanmean(cr[1:, 0])), max_abs=float(np.nanmax(np.abs(cr[1:, 0])))),
               corr_consecutive_wrist=dict(mean=float(np.nanmean(cr[1:, 1])), max_abs=float(np.nanmax(np.abs(cr[1:, 1])))),
               corr_agent_wrist=dict(mean=float(np.nanmean(cr[:, 2])), max_abs=float(np.nanmax(np.abs(cr[:, 2])))))
    # independent recomputation from the stored fields of the first calls
    re_ = dict(mean=[[float(F[i, c].mean()) for c in (0, 1)] for i in range(len(F))],
               sd=[[float(F[i, c].std()) for c in (0, 1)] for i in range(len(F))],
               corr_call0_call1=[float(np.corrcoef(F[0, c].ravel(), F[1, c].ravel())[0, 1]) for c in (0, 1)] if len(F) > 1 else None,
               corr_call1_call2=[float(np.corrcoef(F[1, c].ravel(), F[2, c].ravel())[0, 1]) for c in (0, 1)] if len(F) > 2 else None,
               corr_agent_wrist_call0=float(np.corrcoef(F[0, 0].ravel(), F[0, 1].ravel())[0, 1]),
               corr_channels_call0_agent=[float(np.corrcoef(F[0, 0][..., a].ravel(), F[0, 0][..., b].ravel())[0, 1])
                                          for a, b in ((0, 1), (0, 2), (1, 2))],
               corr_neighbour_pixels_call0_agent=float(np.corrcoef(F[0, 0][:, :-1].ravel(), F[0, 0][:, 1:].ravel())[0, 1]),
               stored_vs_recomputed_sd_call0=[float(abs(F[0, c].std() - st[0, c, 1])) for c in (0, 1)])
    rec["from_fields_first_calls"] = re_
    # call 0: realised vs the exact expectation under the specified rule, given the clean call-0 images
    sd = float(A["image_noise_sd"])
    ex = []
    for c, clean in enumerate((A["diag_clean_img0_agentview"], A["diag_clean_img0_wrist"])):
        e = expected_noise(clean, sd)
        rm, rs = float(F[0, c].mean()), float(F[0, c].std())
        ex.append(dict(expected_mean=e["mean"], realised_mean=rm, z_mean=(rm - e["mean"]) / e["se_mean"],
                       expected_sd=e["sd"], realised_sd=rs, z_sd=(rs - e["sd"]) / e["se_sd"]))
    rec["call0_vs_expected"] = ex
    return rec


def check_c():
    out = dict(episodes=[], flow=[], pooled={})
    b = last(V / "bcd_sd2/episodes.jsonl")
    for k, r in b.items():
        if r.get("error"):
            continue
        A = load(V / "bcd_sd2" / r["file"])
        cd, ref = ref_clean(r["task"], r["seed"], r["init"])
        B = load(cd / ref["file"])
        mB = json.loads(str(B["meta_json"]))
        e = dict(key=k, task_id=r["task_id"], seed=r["seed"], init=r["init"], noise_seed_equal=mB["noise_seed"] == r["noise_seed"],
                 image_noise_seed=r["image_noise_seed"], **noise_stats_episode(A))
        c0 = A["chunks"][0].astype(np.float64); r0 = B["chunks"][0].astype(np.float64)
        e["first_chunk_vs_clean"] = dict(
            row0_maxabs=float(np.abs(c0[0] - r0[0]).max()), row0_meanabs=float(np.abs(c0[0] - r0[0]).mean()),
            row0_rms=float(np.sqrt(((c0[0] - r0[0]) ** 2).mean())),
            all_rows_maxabs=float(np.abs(c0 - r0).max()), bit_identical=bool(np.array_equal(A["chunks"][0], B["chunks"][0])),
            row0_first10_meanabs=float(np.abs(c0[0, :10] - r0[0, :10]).mean()),
            clean_row0_sd_over_chunk=float(r0[0].std()),
            exec10_env_maxabs=float(np.abs(A["action"][:10].astype(np.float64) - B["action"][:10]).max()),
            emb0_maxabs=float(np.abs(A["emb"][0].astype(np.float64) - B["emb"][0]).max()),
            # noise-sample rows vs the executed row of the CLEAN episode: the spread due to flow noise, for scale
            clean_row0_vs_noise_rows_maxabs=float(np.abs(r0[2:] - r0[0]).max()),
            clean_row0_vs_noise_rows_meanabs=float(np.abs(r0[2:] - r0[0]).mean()))
        e["outcome_noisy"], e["outcome_clean"], e["T_noisy"], e["T_clean"] = r["success"], ref["success"], r["T"], ref["T"]
        out["episodes"].append(e)
    c = last(V / "c_sd0/episodes.jsonl")
    for k, r in c.items():
        if r.get("error"):
            out["flow"].append(dict(key=k, error=r["error"].strip().splitlines()[-1])); continue
        A0 = load(V / "c_sd0" / r["file"])
        A2 = load(V / "bcd_sd2" / b[k]["file"]) if k in b and not b[k].get("error") else None
        cd, ref = ref_clean(r["task"], r["seed"], r["init"])
        B = load(cd / ref["file"])
        f = dict(key=k, task_id=r["task_id"], seed=r["seed"], init=r["init"],
                 sd0_image_diff_max_abs=float(A0["img_noise_stats"][..., 3].max()),
                 sd0_first_chunk_bit_identical_to_clean=bool(np.array_equal(A0["chunks"][0], B["chunks"][0])),
                 sd0_first_emb_bit_identical_to_clean=bool(np.array_equal(A0["emb"][0], B["emb"][0])),
                 sd0_whole_episode_actions_identical_to_clean=bool(A0["action"].shape == B["action"].shape and np.array_equal(A0["action"], B["action"])),
                 sd0_outcome=r["success"], clean_outcome=ref["success"], sd0_T=r["T"], clean_T=ref["T"])
        if A2 is not None:
            m0, m2 = list(A0["flow_eps_md5"]), list(A2["flow_eps_md5"])
            n = min(len(m0), len(m2))
            f.update(flow_eps_md5_call0_sd0=m0[0], flow_eps_md5_call0_sd2=m2[0], flow_calls_common=n,
                     flow_eps_identical_common_calls=int(sum(a == b_ for a, b_ in zip(m0[:n], m2[:n]))),
                     flow_eps_all_distinct_within_episode=len(set(m2)) == len(m2),
                     sd2_first_chunk_row0_maxabs_vs_sd0=float(np.abs(A2["chunks"][0, 0].astype(np.float64) - A0["chunks"][0, 0]).max()))
        out["flow"].append(f)
    E = out["episodes"]
    if E:
        out["pooled"] = dict(
            n_episodes=len(E), n_calls=sum(e["n_calls"] for e in E),
            realised_mean=[float(np.mean([e["realised_mean"][c] for e in E])) for c in (0, 1)],
            realised_sd=[float(np.mean([e["realised_sd_mean"][c] for e in E])) for c in (0, 1)],
            realised_sd_range=[[min(e["realised_sd_min"][c] for e in E), max(e["realised_sd_max"][c] for e in E)] for c in (0, 1)],
            frac_clipped=[float(np.mean([e["frac_clipped_mean"][c] for e in E])) for c in (0, 1)],
            corr_consecutive_max_abs=[max(e["corr_consecutive_agent"]["max_abs"] for e in E), max(e["corr_consecutive_wrist"]["max_abs"] for e in E)],
            corr_agent_wrist_max_abs=max(e["corr_agent_wrist"]["max_abs"] for e in E),
            first_chunk_row0_maxabs=[min(e["first_chunk_vs_clean"]["row0_maxabs"] for e in E), float(np.median([e["first_chunk_vs_clean"]["row0_maxabs"] for e in E])), max(e["first_chunk_vs_clean"]["row0_maxabs"] for e in E)],
            first_chunk_row0_meanabs=[min(e["first_chunk_vs_clean"]["row0_meanabs"] for e in E), float(np.median([e["first_chunk_vs_clean"]["row0_meanabs"] for e in E])), max(e["first_chunk_vs_clean"]["row0_meanabs"] for e in E)],
            first_chunk_bit_identical=sum(e["first_chunk_vs_clean"]["bit_identical"] for e in E),
            exec10_env_maxabs=[min(e["first_chunk_vs_clean"]["exec10_env_maxabs"] for e in E), float(np.median([e["first_chunk_vs_clean"]["exec10_env_maxabs"] for e in E])), max(e["first_chunk_vs_clean"]["exec10_env_maxabs"] for e in E)],
            flow_spread_meanabs_median=float(np.median([e["first_chunk_vs_clean"]["clean_row0_vs_noise_rows_meanabs"] for e in E])),
            same_outcome_as_clean=sum(e["outcome_noisy"] == e["outcome_clean"] for e in E),
            call0_max_abs_z_mean=max(abs(x["z_mean"]) for e in E for x in e["call0_vs_expected"]),
            call0_max_abs_z_sd=max(abs(x["z_sd"]) for e in E for x in e["call0_vs_expected"]),
            call0_expected_mean_range=[min(x["expected_mean"] for e in E for x in e["call0_vs_expected"]),
                                       max(x["expected_mean"] for e in E for x in e["call0_vs_expected"])],
            call0_expected_sd_range=[min(x["expected_sd"] for e in E for x in e["call0_vs_expected"]),
                                     max(x["expected_sd"] for e in E for x in e["call0_vs_expected"])])
    return out


def check_d():
    out = []
    b = last(V / "bcd_sd2/episodes.jsonl")
    for k, r in last(V / "d_rerun/episodes.jsonl").items():
        if r.get("error") or b[k].get("error"):
            out.append(dict(key=k, error=True)); continue
        A, B = load(V / "d_rerun" / r["file"]), load(V / "bcd_sd2" / b[k]["file"])
        diff, extra, missing = compare_all(A, B)
        n = min(len(A["action"]), len(B["action"]))
        dif = np.flatnonzero(np.any(A["action"][:n] != B["action"][:n], axis=1))
        out.append(dict(key=k, task_id=r["task_id"], seed=r["seed"], init=r["init"], success=[r["success"], b[k]["success"]],
                        T=[r["T"], b[k]["T"]], same_outcome=r["success"] == b[k]["success"], arrays_differing=diff,
                        first_differing_action_step=int(dif[0]) if len(dif) else None,
                        bit_identical=not diff and r["T"] == b[k]["T"],
                        identical_except_xml=(set(diff) <= {"model_xml_zlib"} and (not diff or diff["model_xml_zlib"].endswith("True"))),
                        image_noise_seed_equal=r["image_noise_seed"] == b[k]["image_noise_seed"],
                        gpu=[r["gpu"], b[k]["gpu"]]))
    return out


def check_e(pi05_window):
    recs = []
    for d in ("a_sd0", "bcd_sd2", "c_sd0", "d_rerun"):
        recs += [dict(r, vdir=d) for r in rj(V / d / "episodes.jsonl") if not r.get("error")]
    out = dict(n_episodes=len(recs), wall_s=dict(mean=float(np.mean([r["wall_s"] for r in recs])),
                                                 median=float(np.median([r["wall_s"] for r in recs]))),
               median_infer_ms=float(np.median([r["median_infer_ms"] for r in recs])),
               steps_per_s=float(sum(r["T"] for r in recs) / sum(r["wall_s"] for r in recs)),
               episodes_per_h_one_worker=float(3600 / np.mean([r["wall_s"] for r in recs])),
               crashed_records=sum(1 for d in ("a_sd0", "bcd_sd2", "c_sd0", "d_rerun")
                                   for r in rj(V / d / "episodes.jsonl") if r.get("error")))
    # per-process memory of our validation worker(s) from the gpu log
    pids = {r["pid"] for r in recs}
    mem = []
    gl = RUN / "logs/sensor/gpu_log.csv"
    if gl.exists():
        for l in open(gl):
            p = [x.strip() for x in l.split(",")]
            if len(p) == 5 and p[1] == "proc" and p[3].isdigit() and int(p[3]) in pids:
                mem.append(int(p[4]))
    out["worker_gpu_mem_mib"] = dict(n_samples=len(mem), median=float(np.median(mem)) if mem else None,
                                     max=max(mem) if mem else None)
    # pi0.5 rate on GPU 0 in the given windows
    if pi05_window:
        ts = [datetime.strptime("2026-11-19 " + t, "%Y-%m-%d %H:%M").timestamp() for t in pi05_window.split(",")]
        p5 = [r for r in rj(RUN / "data/pi05_nominal/campaign6/episodes.jsonl") if not r.get("error")]
        res = []
        for a, b_ in zip(ts[::2], ts[1::2]):
            for g in sorted({str(r.get("gpu")) for r in p5}):
                rr = [r for r in p5 if str(r.get("gpu")) == g and a <= r["t_end"] < b_]
                res.append(dict(window=[datetime.fromtimestamp(a).strftime("%H:%M"), datetime.fromtimestamp(b_).strftime("%H:%M")],
                                gpu=g, episodes=len(rr), episodes_per_h=len(rr) * 3600 / (b_ - a),
                                mean_wall_s=float(np.mean([r["wall_s"] for r in rr])) if rr else None,
                                steps_per_s=float(sum(r["T"] for r in rr) / sum(r["wall_s"] for r in rr)) if rr else None))
        out["pi05_rate"] = res
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pi05-window", default="")
    a = ap.parse_args()
    import t7_finite
    res = dict(a=check_a(), b=check_b(), c=check_c(), d=check_d(), e=check_e(a.pi05_window),
               f=t7_finite.check_dirs([V / d for d in ("a_sd0", "bcd_sd2", "c_sd0", "d_rerun")]))
    (V / "checks.json").write_text(json.dumps(res, indent=1, default=str))
    print("== (a)")
    for x in res["a"]:
        print({k: x.get(k) for k in ("key", "success_new", "success_c2", "T_new", "T_c2", "bit_identical",
                                     "identical_except_xml_content_type", "arrays_differing", "arrays_added",
                                     "image_diff_max_abs_all_calls", "error")})
    print("== (b)")
    for x in res["b"]:
        print(x.get("key", "")[-60:], x.get("scene_identical"), x.get("clean_img0_vs_c4_level0_first_img"), x.get("error", ""))
    print("== (c) pooled", json.dumps(res["c"]["pooled"], indent=0))
    for f in res["c"]["flow"]:
        print(f)
    print("== (d)")
    for x in res["d"]:
        print(x)
    print("== (e)", json.dumps(res["e"], indent=0))
    print("== (f)", {k: v for k, v in res["f"].items() if k != "episodes"})


if __name__ == "__main__":
    main()
