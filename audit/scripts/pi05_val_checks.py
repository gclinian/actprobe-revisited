"""[exp-P5] Checks on the pi0.5 validation batch data/pi05_nominal/_validate (CPU only, read-only everywhere).

  python scripts/pi05_val_checks.py <out.json>        (rollout env or analysis env)

(a) scene identity with the SmolVLA campaign-1 seed-0 episode of the cell: sim state after reset (without the time
    entry), after set_init_state, after the 10 settle steps, fixture names / pos / quat, model body pos / quat, model
    XML (and without content_type attributes), first proprio state (call_state[0]); also vs the pi0 validation episode
    of the same key (data/pi0_nominal/_validate) and, for contrast, vs SmolVLA campaign-1 seed 1.
(b) success: failures / episodes, Wilson 95 % interval; per task; the same 20 cells for SmolVLA c1 seed 0 and pi0.
(c) sibling cross-check: first-call chunk row 0 (normalised, fp16) vs the sibling run's pi0.5 episode of the same
    key in data/main/long_nominal_s0 (if present), and outcome / T.
(d) timing / memory: per-call median, wall per episode, episodes per hour of one worker, torch peak, nvidia-smi peak of
    the worker process (from logs/rollout/pi05__validate_mem.log), file size.
Plus: row layout (2 rows), executed action == chunks_env row 0 (fp16), call schedule every 5 steps.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_SIBLING_ROOT = _os.environ.get("ACTPROBE_SIBLING_ROOT", _os.path.join(_os.path.dirname(_AUDIT_ROOT), "vla-language-failure-detection"))  # [release] the earlier (sibling) run's directory

import json
import math
import re
import sys
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
VAL = RUN / "data/pi05_nominal/_validate"
C1 = RUN / "data/smolvla_nominal/campaign1"
P0V = RUN / "data/pi0_nominal/_validate"
SIB = Path(_SIBLING_ROOT + "/data/main/long_nominal_s0")
MEMLOG = RUN / "logs/rollout/pi05__validate_mem.log"


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()]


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


def xml(z):
    return zlib.decompress(z["model_xml_zlib"].tobytes()).decode()


def xml_norm(s):
    return re.sub(r'\s*content_type="[^"]*"', "", s)


def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def scene(A, B):
    return dict(sim_after_reset_no_time=mad(A["sim_state_after_reset"][1:], B["sim_state_after_reset"][1:]),
                sim_after_init=mad(A["sim_state_after_init"], B["sim_state_after_init"]),
                sim_settled=mad(A["sim_state_settled"], B["sim_state_settled"]),
                fixture_names_equal=bool(np.array_equal(A["fixture_names"], B["fixture_names"])),
                n_fixtures=int(len(A["fixture_names"])),
                fixture_pos=mad(A["fixture_pos"], B["fixture_pos"]), fixture_quat=mad(A["fixture_quat"], B["fixture_quat"]),
                body_names_equal=bool(np.array_equal(A["body_names"], B["body_names"])),
                model_body_pos=mad(A["model_body_pos"], B["model_body_pos"]),
                model_body_quat=mad(A["model_body_quat"], B["model_body_quat"]),
                xml_equal=xml(A) == xml(B), xml_equal_wo_content_type=xml_norm(xml(A)) == xml_norm(xml(B)),
                call_state0=mad(A["call_state"][0], B["call_state"][0]))


def main():
    out = Path(sys.argv[1])
    V = [r for r in rj(VAL / "episodes.jsonl")]
    errs = [r for r in V if r.get("error")]
    V = sorted([r for r in V if not r.get("error")], key=lambda r: (r["task_id"], r["init"]))
    c1 = {(r["task"], r["seed"], r["init"]): r for r in rj(C1 / "episodes.jsonl") if r["bench"] == "libero_10"}
    p0 = {r["key"]: r for r in rj(P0V / "episodes.jsonl") if not r.get("error")}
    sib = {r["key"]: r for r in rj(SIB / "episodes.jsonl")} if (SIB / "episodes.jsonl").exists() else {}
    res = dict(n_records=len(V) + len(errs), n_crashed=len(errs), episodes=[])
    for r in V:
        A = load(VAL / r["file"])
        m = json.loads(str(A["meta_json"]))
        e = dict(key=r["key"], task_id=r["task_id"], init=r["init"], success=bool(r["success"]), T=r["T"],
                 n_calls=r["n_calls"], median_infer_ms=r["median_infer_ms"], wall_s=r["wall_s"], file_bytes=r["file_bytes"],
                 peak_reserved_mb=r.get("cuda_max_reserved_mb"), peak_alloc_mb=r.get("cuda_max_alloc_mb"),
                 n_dummy_resets=r.get("n_dummy_resets"), policy=m["policy"], replan=m["replan"])
        # (a)
        B0 = load(C1 / c1[(r["task"], 0, r["init"])]["file"])
        e["scene_vs_smolvla_c1_seed0"] = scene(A, B0)
        e["reset_seed_equal_c1_seed0"] = m["reset_seed"] == json.loads(str(B0["meta_json"]))["reset_seed"]
        B1 = load(C1 / c1[(r["task"], 1, r["init"])]["file"])
        e["scene_vs_smolvla_c1_seed1_contrast"] = dict(fixture_pos=mad(A["fixture_pos"], B1["fixture_pos"]),
                                                       sim_settled=mad(A["sim_state_settled"], B1["sim_state_settled"]))
        if r["key"] in p0:
            e["scene_vs_pi0_validate"] = scene(A, load(P0V / p0[r["key"]]["file"]))
            e["pi0_success"] = bool(p0[r["key"]]["success"])
        e["smolvla_c1_seed0_success"] = bool(c1[(r["task"], 0, r["init"])]["success"])
        # rows / schedule / executed action
        C, CE, act, ct = A["chunks"], A["chunks_env"].astype(np.float64), A["action"].astype(np.float64), A["call_t"]
        T = int(r["T"])
        t = np.arange(T)
        e["rows"] = dict(chunks_shape=list(C.shape), emb_shape=list(A["emb"].shape), tasks=[str(x) for x in A["tasks"]],
                         call_t_ok=bool(np.array_equal(ct, np.arange(0, T, 5))), n_calls_ok=len(ct) == math.ceil(T / 5),
                         action_vs_row0_sched_maxabs=float(np.abs(act - CE[t // 5, 0, t % 5]).max()),
                         post_row0_maxdiff=r["post_row0_maxdiff"], row1_vs_row0_rms_median=float(np.median(
                             np.sqrt(((C[:, 0].astype(np.float64) - C[:, 1].astype(np.float64)) ** 2).mean((1, 2))))),
                         emb_finite=bool(np.isfinite(A["emb"].astype(np.float32)).all()))
        # (c)
        if r["key"] in sib:
            S_ = sib[r["key"]]
            Z = load(SIB / S_["file"])
            e["sibling"] = dict(success=S_["end_reason"] == "requested_goal", T=S_["T"], n_rows=int(Z["chunks"].shape[1]),
                                tasks=[str(x) for x in Z["tasks"]],
                                chunk0_row0_maxabs=mad(C[0, 0], Z["chunks"][0, 0]),
                                chunk0_row1_maxabs=mad(C[0, 1], Z["chunks"][0, 1]),
                                chunk0_row0_rms=float(np.sqrt(((C[0, 0].astype(np.float64) - Z["chunks"][0, 0].astype(np.float64)) ** 2).mean())),
                                first5_actions_maxabs=mad(act[:5], Z["action"][:5]),
                                obj_pos_step0_maxabs_m=mad(A["obj_pos"][0], Z["obj_pos"][0]) if A["obj_pos"].shape[1:] == Z["obj_pos"].shape[1:] else "shape",
                                eef_step0_maxabs_m=mad(A["eef"][0], Z["eef"][0]))
            if e["sibling"]["n_rows"] > 2:  # noise-sample row (eps1) vs row 0 inside the sibling call: scale reference
                e["sibling"]["sib_row0_vs_noise_row_maxabs"] = mad(Z["chunks"][0, 0], Z["chunks"][0, 3])
        res["episodes"].append(e)
    E = res["episodes"]
    n, k = len(E), sum(not e["success"] for e in E)
    res["b"] = dict(episodes=n, failures=k, success=n - k, success_rate=(n - k) / n if n else None,
                    success_wilson95=wilson(n - k, n), failure_wilson95=wilson(k, n),
                    smolvla_same_cells_failures=sum(not e["smolvla_c1_seed0_success"] for e in E),
                    pi0_same_cells_failures=sum(not e["pi0_success"] for e in E if "pi0_success" in e),
                    pi0_same_cells_n=sum("pi0_success" in e for e in E))
    per = defaultdict(list)
    for e in E:
        per[e["task_id"]].append(e)
    res["b"]["per_task"] = {t: dict(success=sum(x["success"] for x in v), n=len(v), T=[x["T"] for x in v]) for t, v in sorted(per.items())}
    # (a) worst case
    keys = ["sim_after_reset_no_time", "sim_after_init", "sim_settled", "fixture_pos", "fixture_quat", "model_body_pos",
            "model_body_quat", "call_state0"]
    res["a"] = dict(max_over_episodes={k_: max(float(e["scene_vs_smolvla_c1_seed0"][k_]) for e in E) for k_ in keys},
                    fixture_names_equal=all(e["scene_vs_smolvla_c1_seed0"]["fixture_names_equal"] for e in E),
                    body_names_equal=all(e["scene_vs_smolvla_c1_seed0"]["body_names_equal"] for e in E),
                    xml_equal=sum(e["scene_vs_smolvla_c1_seed0"]["xml_equal"] for e in E),
                    xml_equal_wo_content_type=sum(e["scene_vs_smolvla_c1_seed0"]["xml_equal_wo_content_type"] for e in E),
                    reset_seed_equal=sum(e["reset_seed_equal_c1_seed0"] for e in E),
                    vs_pi0_max={k_: max(float(e["scene_vs_pi0_validate"][k_]) for e in E if "scene_vs_pi0_validate" in e)
                                for k_ in keys},
                    n_vs_pi0=sum("scene_vs_pi0_validate" in e for e in E),
                    contrast_seed1_fixture_pos_max=max(float(e["scene_vs_smolvla_c1_seed1_contrast"]["fixture_pos"]) for e in E
                                                       if not isinstance(e["scene_vs_smolvla_c1_seed1_contrast"]["fixture_pos"], str)))
    # (d)
    W = np.array([e["wall_s"] for e in E]); Ts = np.array([e["T"] for e in E])
    med = np.array([e["median_infer_ms"] for e in E]) / 1e3
    mem_peak = None
    if MEMLOG.exists():
        pids = {str(r.get("pid")) for r in V}
        vals = []
        for line in open(MEMLOG):
            for pid, mb in re.findall(r"(\d+), (\d+) MiB", line):
                if pid in pids:
                    vals.append(int(mb))
        mem_peak = max(vals) if vals else None
        frees = [int(x) for x in re.findall(r"free1 (\d+) MiB", open(MEMLOG).read())]
    res["d"] = dict(per_call_median_s=float(np.median(med)), per_call_range_s=(float(med.min()), float(med.max())),
                    wall_mean_s=float(W.mean()), wall_total_min=float(W.sum() / 60), wall_per_step_s=float(W.sum() / Ts.sum()),
                    episodes_per_hour_one_worker=float(3600 * len(W) / W.sum()), mean_T=float(Ts.mean()),
                    torch_peak_alloc_mb=max(e["peak_alloc_mb"] for e in E), torch_peak_reserved_mb=max(e["peak_reserved_mb"] for e in E),
                    nvidia_smi_process_peak_mb=mem_peak, gpu1_min_free_mb_during=min(frees) if MEMLOG.exists() and frees else None,
                    file_mb_mean=float(np.mean([e["file_bytes"] for e in E]) / 1e6),
                    file_mb_max=float(max(e["file_bytes"] for e in E) / 1e6))
    sibE = [e for e in E if "sibling" in e]
    res["c"] = dict(n=len(sibE), chunk0_row0_maxabs=[e["sibling"]["chunk0_row0_maxabs"] for e in sibE],
                    same_outcome=sum(e["sibling"]["success"] == e["success"] for e in sibE))
    rows = [e["rows"] for e in E]
    res["rows_summary"] = dict(all_two_rows=all(x["chunks_shape"][1] == 2 for x in rows),
                               call_t_ok=all(x["call_t_ok"] for x in rows), n_calls_ok=all(x["n_calls_ok"] for x in rows),
                               action_vs_row0_max=max(x["action_vs_row0_sched_maxabs"] for x in rows),
                               post_row0_maxdiff=max(x["post_row0_maxdiff"] for x in rows))
    out.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k_: v for k_, v in res.items() if k_ != "episodes"}, indent=1, default=str))
    for e in E:
        s_ = e.get("sibling", {})
        print(f"t{e['task_id']} i{e['init']} succ {e['success']} T {e['T']} | smolvla {e['smolvla_c1_seed0_success']} pi0 "
              f"{e.get('pi0_success')} | nfix {e['scene_vs_smolvla_c1_seed0']['n_fixtures']} settled "
              f"{e['scene_vs_smolvla_c1_seed0']['sim_settled']} fix {e['scene_vs_smolvla_c1_seed0']['fixture_pos']} "
              f"cs0 {e['scene_vs_smolvla_c1_seed0']['call_state0']} | sib succ {s_.get('success')} T {s_.get('T')} "
              f"rows {s_.get('n_rows')} chunk0 row0 {s_.get('chunk0_row0_maxabs')} rms {s_.get('chunk0_row0_rms')} "
              f"eef0 {s_.get('eef_step0_maxabs_m')} noise-row ref {s_.get('sib_row0_vs_noise_row_maxabs')}")


if __name__ == "__main__":
    main()
