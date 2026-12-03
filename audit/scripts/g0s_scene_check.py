"""[exp-G0S] Scene / noise / first-chunk check of GPU-1 re-runs against their GPU-0 originals (CPU only, read-only).

Usage: python scripts/g0s_scene_check.py <rerun campaign dir> [--out DIR] [--quiet]
  default out: results/gpu0_rerun/smolvla_<dir name without _gpu1>/   (validation dirs: their own name)
Writes
  scene_check.csv  key, max_abs_diff (initial simulator state, fixture and body poses), identical (yes/no), ...
  compare.csv      per key: scene columns + noise seed / reset seed equality, first-chunk differences, first call at
                   which the chunks differ, whether all actions are identical, outcome and length original vs re-run
  summary.json     counts; exit code 2 if any checked scene is not identical or any noise seed differs, else 0.
Scene arrays compared (exact equality, float64 as recorded): sim_state_after_reset, sim_state_after_init,
sim_state_settled, fixture_pos, fixture_quat, model_body_pos, model_body_quat (+ body/fixture names equal), and for
campaign 4 also sim_state_init_file, perturb_dxdy, perturb_theta, perturb_pos_after. The compiled model XML is compared
after removing content_type attributes (known cosmetic, history-dependent difference; journal 2026-11-18 09:54).
Note: chunks / chunks_env are stored as float16, so a first-chunk difference below float16 resolution is invisible.
Only the LAST record of each key is used; crashed re-runs are counted as missing.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import argparse
import csv
import json
import os
import re
import sys
import zlib
from pathlib import Path

import numpy as np

RUN = Path(_AUDIT_ROOT)
SCENE = ["sim_state_after_reset", "sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
         "model_body_pos", "model_body_quat"]
SCENE_PERTURB = ["sim_state_init_file", "perturb_dxdy", "perturb_theta", "perturb_pos_after"]
NAMES = ["body_names", "fixture_names"]


def read_jsonl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def maxdiff(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return float("inf")
    if a.size == 0:
        return 0.0
    return float(np.abs(a.astype(np.float64) - b.astype(np.float64)).max())


def xml_norm(z):
    s = zlib.decompress(np.asarray(z["model_xml_zlib"]).tobytes()).decode()
    return re.sub(r'\s*content_type="[^"]*"', "", s)


def compare(fo, fr):
    zo, zr = np.load(fo, allow_pickle=False), np.load(fr, allow_pickle=False)
    row = {}
    arrs = SCENE + [k for k in SCENE_PERTURB if k in zo.files]
    diffs = {}
    for k in arrs:
        if k not in zr.files:
            diffs[k] = float("inf"); continue
        diffs[k] = maxdiff(zo[k], zr[k])
    names_eq = all((k in zr.files) and np.array_equal(zo[k], zr[k]) for k in NAMES if k in zo.files)
    exact = all(np.array_equal(zo[k], zr[k]) for k in arrs if k in zr.files) and all(k in zr.files for k in arrs)
    row["max_abs_diff"] = max(diffs.values())
    row["identical"] = "yes" if (exact and names_eq) else "no"
    row["names_equal"] = names_eq
    row["worst_array"] = max(diffs, key=diffs.get) if row["max_abs_diff"] > 0 else ""
    for k in ["sim_state_after_reset", "fixture_pos", "model_body_pos", "sim_state_after_init"]:
        row[f"d_{k}"] = diffs.get(k)
    try:
        row["xml_equal_mod_content_type"] = xml_norm(zo) == xml_norm(zr)
    except Exception as e:  # noqa
        row["xml_equal_mod_content_type"] = f"error {e}"
    mo, mr = json.loads(str(zo["meta_json"])), json.loads(str(zr["meta_json"]))
    row["noise_seed_orig"], row["noise_seed_rerun"] = mo.get("noise_seed"), mr.get("noise_seed")
    row["noise_seed_equal"] = mo.get("noise_seed") == mr.get("noise_seed") and mo.get("noise_seed") is not None
    row["reset_seed_equal"] = mo.get("reset_seed") == mr.get("reset_seed")
    row["meta_keys_equal"] = sorted(set(mo) - {"sw", "sw_id", "gpu", "provenance"}) == \
        sorted(set(mr) - {"sw", "sw_id", "gpu", "provenance"})
    row["npz_arrays_equal_set"] = sorted(zo.files) == sorted(zr.files)
    co, cr = zo["chunks_env"], zr["chunks_env"]
    row["first_chunk_exec_maxdiff"] = maxdiff(co[0, 0], cr[0, 0])     # executed row, first call, env space (fp16)
    row["first_chunk_allrows_maxdiff"] = maxdiff(co[0], cr[0])
    row["first_chunk_norm_maxdiff"] = maxdiff(zo["chunks"][0], zr["chunks"][0])
    row["first_call_state_maxdiff"] = maxdiff(zo["call_state"][0], zr["call_state"][0])
    row["first_emb_maxdiff"] = maxdiff(zo["emb"][0], zr["emb"][0]) if "emb" in zo.files and "emb" in zr.files else None
    n = min(len(co), len(cr))
    fd = -1
    for i in range(n):
        if not np.array_equal(zo["chunks"][i], zr["chunks"][i]):
            fd = i; break
    if fd == -1 and len(co) != len(cr):
        fd = n
    row["first_diff_call"] = fd
    row["n_calls_orig"], row["n_calls_rerun"] = len(co), len(cr)
    ao, ar = zo["action"], zr["action"]
    row["actions_identical"] = ao.shape == ar.shape and np.array_equal(ao, ar)
    row["all_chunks_identical"] = co.shape == cr.shape and np.array_equal(zo["chunks"], zr["chunks"])
    zo.close(); zr.close()
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rerun_dir")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    D = Path(a.rerun_dir).resolve()
    meta = json.load(open(D / "meta.json"))
    src = RUN / meta["rerun"]["src"]
    rel = str(D.relative_to(RUN / "data/smolvla_nominal"))
    name = (rel[:-5] if rel.endswith("_gpu1") else rel).replace("/", "__")  # campaign1_gpu1 -> campaign1
    out = Path(a.out) if a.out else RUN / "results/gpu0_rerun" / f"smolvla_{name}"
    out.mkdir(parents=True, exist_ok=True)
    plan = read_jsonl(D / "plan.jsonl")
    last_r = {}
    for r in read_jsonl(D / "episodes.jsonl"):
        last_r[r["key"]] = r
    last_o = {}
    for r in read_jsonl(src / "episodes.jsonl"):
        last_o[r["key"]] = r
    cache_p = out / "compare_cache.jsonl"
    cache = {}
    for c in read_jsonl(cache_p):
        cache[(c["key"], c["_sig"])] = c
    rows, n_missing, n_crashed = [], 0, 0
    newcache = []
    for it in plan:
        k = it["key"]
        rr, ro = last_r.get(k), last_o[k]
        if rr is None:
            n_missing += 1; continue
        if rr.get("error"):
            n_crashed += 1; continue
        fr, fo = D / rr["file"], src / ro["file"]
        st = fr.stat()
        sig = f"{st.st_size}:{int(st.st_mtime)}:{rr.get('launch')}:{rr.get('t_end')}"
        if (k, sig) in cache:
            row = cache[(k, sig)]
        else:
            row = dict(key=k, _sig=sig, **compare(fo, fr))
            newcache.append(row)
        row = dict(row)
        row.update(bench=it["bench"], task_id=it["task_id"], seed=it["seed"], init=it["init"],
                   perturb_um=it.get("perturb_um", ""), reset_index=it.get("reset_index"),
                   reset_index_reconstructed=bool(it.get("rr_reset_index_reconstructed")),
                   n_dummy_resets=rr.get("n_dummy_resets"), env_recreated=rr.get("env_recreated_for_reset_index"),
                   gpu_orig=ro.get("gpu"), gpu_rerun=rr.get("gpu"),
                   success_orig=ro.get("success"), success_rerun=rr.get("success"), T_orig=ro.get("T"),
                   T_rerun=rr.get("T"), end_reason_orig=ro.get("end_reason"), end_reason_rerun=rr.get("end_reason"),
                   rerun_launch=rr.get("launch"), rerun_worker=rr.get("worker"))
        rows.append(row)
    if newcache:
        with open(cache_p, "a") as f:
            for c in newcache:
                f.write(json.dumps(c, default=float) + "\n")
    cols = ["key", "bench", "task_id", "seed", "init", "perturb_um", "reset_index", "reset_index_reconstructed",
            "n_dummy_resets", "env_recreated", "max_abs_diff", "identical", "worst_array", "names_equal",
            "d_sim_state_after_reset", "d_fixture_pos", "d_model_body_pos", "d_sim_state_after_init",
            "xml_equal_mod_content_type", "noise_seed_orig", "noise_seed_rerun", "noise_seed_equal", "reset_seed_equal",
            "meta_keys_equal", "npz_arrays_equal_set", "first_chunk_exec_maxdiff", "first_chunk_allrows_maxdiff",
            "first_chunk_norm_maxdiff", "first_call_state_maxdiff", "first_emb_maxdiff", "first_diff_call",
            "n_calls_orig", "n_calls_rerun", "all_chunks_identical", "actions_identical", "gpu_orig", "gpu_rerun",
            "success_orig", "success_rerun", "T_orig", "T_rerun", "end_reason_orig", "end_reason_rerun",
            "rerun_launch", "rerun_worker"]
    with open(out / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(out / "scene_check.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["key", "max_abs_diff_initial_state", "identical", "noise_seed_equal"])
        for r in rows:
            w.writerow([r["key"], r["max_abs_diff"], r["identical"], r["noise_seed_equal"]])
    bad_scene = [r["key"] for r in rows if r["identical"] != "yes"]
    bad_noise = [r["key"] for r in rows if not r["noise_seed_equal"]]
    bad_gpu = [r["key"] for r in rows if str(r["gpu_rerun"]) != "1"]
    summ = dict(rerun_dir=str(D.relative_to(RUN)), src=meta["rerun"]["src"], planned=len(plan), checked=len(rows),
                missing=n_missing, crashed_last_record=n_crashed, scene_identical=len(rows) - len(bad_scene),
                scene_not_identical=len(bad_scene), not_identical_keys=bad_scene, noise_seed_mismatch=len(bad_noise),
                noise_mismatch_keys=bad_noise, rerun_not_on_gpu1=bad_gpu,
                xml_differs_mod_content_type=sum(1 for r in rows if r["xml_equal_mod_content_type"] is not True),
                first_chunk_exec_zero=sum(1 for r in rows if r["first_chunk_exec_maxdiff"] == 0),
                all_chunks_identical=sum(1 for r in rows if r["all_chunks_identical"]),
                outcome_differs=sum(1 for r in rows if r["success_orig"] != r["success_rerun"]),
                complete=(n_missing == 0 and n_crashed == 0 and not bad_scene and not bad_noise and not bad_gpu),
                time=__import__("time").strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(summ, open(out / "summary.json", "w"), indent=1)
    if not a.quiet:
        print(json.dumps({k: v for k, v in summ.items() if not k.endswith("keys")}, indent=None))
        if bad_scene:
            print("SCENE NOT IDENTICAL:", bad_scene[:20])
        if bad_noise:
            print("NOISE SEED MISMATCH:", bad_noise[:20])
    sys.exit(2 if (bad_scene or bad_noise or bad_gpu) else 0)


if __name__ == "__main__":
    main()
