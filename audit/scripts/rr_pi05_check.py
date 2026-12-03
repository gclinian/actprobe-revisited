"""[exp-G0P] R4: GPU-1 re-runs of the GPU-0 keys of pi0.5 campaign 6 -- key list, verification, scene check. CPU only.

  python scripts/rr_pi05_check.py keys     -> data/pi05_nominal/campaign6_gpu1/{keys_to_run.txt, linked.jsonl, linked/}
  python scripts/rr_pi05_check.py check    -> data/pi05_nominal/campaign6_gpu1/scene_check.csv (+ .json summary),
                                              copied to results/gpu0_rerun/pi05_scene_check.{csv,json}

GPU-0 keys = keys of data/pi05_nominal/campaign6 whose LAST record has gpu == "0" (1,069 finished + 1 error record).
GPU-1 re-runs considered, in this order of precedence (first passing one is used):
  linked : data/pi05_nominal/campaign6_gpucheck (GPU-1 re-runs of 166 GPU-0 keys, 2026-11-19) and
           data/pi05_nominal/campaign6_rerun_b1 (GPU-1 re-run of the key whose campaign-6 record is an error)
  new    : data/pi05_nominal/campaign6_gpu1 and campaign6_gpu1_rerun_b* (this re-run)
A re-run PASSES if: its record has gpu == "1" and no error; the episode meta equals the original's in every setting
(SETTINGS below, incl. noise seed, reset seed, reset index, preset-defined row layout / mode / dtype / replan); the
scene is identical (simulator state after reset without the time entry, after set_init_state, after the settle
steps, fixture names / positions / orientations, model body names / positions / orientations, model XML without the
content_type attributes, first proprio state call_state[0]: difference exactly 0). Reference for the scene = the
original episode file; for the error key (no file) the campaign-6 episode of the same cell with noise seed 0 (the
three seeds of a cell share the scene by construction; reported). Recorded as well (not pass criteria): software id
equal or not (and which source files differ), first-call chunk difference to the original, bit-identical trajectory,
outcomes.
'keys' writes linked.jsonl (passing linked re-runs, with source_dir and the checks), symlinks of their episode files
under linked/episodes/libero_10/, and keys_to_run.txt (all other GPU-0 keys, in campaign-6 plan order).
"""
import json
import os
import re
import shutil
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
D5 = RUN / "data/pi05_nominal"
C6 = D5 / "campaign6"
OUTD = D5 / "campaign6_gpu1"
RES = RUN / "results/gpu0_rerun"
SETTINGS = ["policy", "hf_repo", "replan", "n_samples", "n_alt_max", "row_layout", "emb", "mode", "dtype", "camera",
            "chunk_size", "num_inference_steps", "max_steps", "settle_steps", "noise_seed", "reset_seed",
            "reset_seed_from_seed", "reset_index", "task", "task_id", "init", "seed", "instruction", "goal", "bddl",
            "init_file"]
SCENE_NUM = ["sim_state_after_reset", "sim_state_after_init", "sim_state_settled", "fixture_pos", "fixture_quat",
             "model_body_pos", "model_body_quat"]
CMP = ["action", "chunks", "chunks_env", "emb", "sim_state", "call_state"]


def records(camp):
    last = {}
    p = camp / "episodes.jsonl"
    if not p.exists():
        return {}
    for l in open(p):
        try:
            r = json.loads(l)
        except Exception:
            continue
        last[r["key"]] = r
    return last


def load(p):
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def xml_norm(z):
    return re.sub(r'\s*content_type="[^"]*"', "", zlib.decompress(z["model_xml_zlib"].tobytes()).decode())


def mad(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return np.inf
    return float(np.abs(a.astype(np.float64) - b.astype(np.float64)).max()) if a.size else 0.0


def gpu0_keys():
    c6 = records(C6)
    plan = [json.loads(l) for l in open(C6 / "plan.jsonl") if l.strip()]
    return [x["key"] for x in plan if c6[x["key"]]["gpu"] == "0"], c6, plan


def candidates():
    """[(kind, dir)] in precedence order."""
    out = [("linked", D5 / "campaign6_gpucheck"), ("linked", D5 / "campaign6_rerun_b1"), ("new", OUTD)]
    out += [("new", d) for d in sorted(D5.glob("campaign6_gpu1_rerun_b*"))]
    return [x for x in out if (x[1] / "episodes.jsonl").exists()]


def check_one(key, orig, ref_file, ref_kind, rr, rdir, kind):
    row = dict(key=key, task_id=orig.get("task_id"), seed=orig.get("seed"), init=orig.get("init"), kind=kind,
               source_dir=str(rdir.relative_to(RUN)), rerun_gpu=str(rr.get("gpu")), rerun_error=bool(rr.get("error")),
               orig_error=bool(orig.get("error")), scene_reference=ref_kind, orig_success=orig.get("success"),
               rerun_success=rr.get("success"), orig_T=orig.get("T"), rerun_T=rr.get("T"),
               orig_sw_id=orig.get("sw_id"), rerun_sw_id=rr.get("sw_id"))
    if rr.get("error") or str(rr.get("gpu")) != "1":
        row.update(passed=False, reason="re-run record is an error or not on GPU 1")
        return row
    B = load(rdir / rr["file"])
    A = load(ref_file)
    mA, mB = json.loads(str(A["meta_json"])), json.loads(str(B["meta_json"]))
    if ref_kind != "original":   # error key: the reference is another seed of the cell; compare only scene settings
        diff_set = [k for k in SETTINGS if k not in ("noise_seed", "seed") and mA.get(k) != mB.get(k)]
        ns = zlib.crc32(f"{mB['seed']}|{mB['init']}|{mB['task']}".encode()) % (2 ** 31)
        noise_ok = mB["noise_seed"] == ns and mB["seed"] == orig["seed"]
    else:
        diff_set = [k for k in SETTINGS if mA.get(k) != mB.get(k)]
        noise_ok = mA["noise_seed"] == mB["noise_seed"]
    sc = {k: mad(A[k], B[k]) for k in SCENE_NUM}
    sc["sim_state_after_reset"] = mad(A["sim_state_after_reset"][1:], B["sim_state_after_reset"][1:])
    sc["call_state0"] = mad(A["call_state"][0], B["call_state"][0])
    names_ok = bool(np.array_equal(A["fixture_names"], B["fixture_names"]) and np.array_equal(A["body_names"], B["body_names"]))
    xml_ok = xml_norm(A) == xml_norm(B)
    scene_ok = all(v == 0.0 for v in sc.values()) and names_ok and xml_ok
    swa, swb = mA.get("sw", {}).get("src_md5", {}), mB.get("sw", {}).get("src_md5", {})
    row.update({f"d_{k}": v for k, v in sc.items()})
    row.update(settings_differing=";".join(diff_set), noise_seed_ok=noise_ok, names_equal=names_ok, xml_equal=xml_ok,
               scene_identical=scene_ok, sw_same=mA.get("sw") == mB.get("sw"),
               sw_files_differing=";".join(sorted(k for k in set(swa) | set(swb) if swa.get(k) != swb.get(k))),
               sw_versions_same=mA.get("sw", {}).get("versions") == mB.get("sw", {}).get("versions"))
    if ref_kind == "original":
        row["first_chunk_maxabs"] = mad(A["chunks"][0], B["chunks"][0])
        row["first_chunk_row0_maxabs_env"] = mad(A["chunks_env"][0, 0], B["chunks_env"][0, 0])
        row["bit_identical"] = all(A[k].shape == B[k].shape and np.array_equal(A[k], B[k]) for k in CMP)
    row["passed"] = bool(scene_ok and noise_ok and not diff_set and row["sw_versions_same"])
    row["reason"] = "" if row["passed"] else ("scene differs" if not scene_ok else "settings differ: " + ";".join(diff_set)
                                              if diff_set else ("noise seed" if not noise_ok else "package versions differ"))
    return row


def run_checks():
    keys, c6, plan = gpu0_keys()
    seed0 = {(x["task"], x["init"]): c6[x["key"]] for x in plan if x["seed"] == 0}
    cands = [(k, d, records(d)) for k, d in candidates()]
    rows = []
    for key in keys:
        o = c6[key]
        if o.get("error"):
            ref, ref_kind = seed0[(o["task"], o["init"])], "campaign6 seed-0 episode of the cell (original is an error record)"
            assert not ref.get("error")
            ref_file = C6 / ref["file"]
        else:
            ref_file, ref_kind = C6 / o["file"], "original"
        found = False
        for kind, d, R in cands:
            if key in R:
                row = check_one(key, o, ref_file, ref_kind, R[key], d, kind)
                rows.append(row)
                found = True
                if row["passed"]:
                    break
        if not found:
            rows.append(dict(key=key, task_id=o.get("task_id"), seed=o.get("seed"), init=o.get("init"), kind="missing",
                             passed=False, reason="no GPU-1 re-run yet"))
    df = pd.DataFrame(rows)
    return keys, c6, plan, df


def cmd_keys():
    OUTD.mkdir(parents=True, exist_ok=True)
    keys, c6, plan, df = run_checks()
    lk = df[(df.kind == "linked") & df.passed]
    if (OUTD / "linked").exists():
        shutil.rmtree(OUTD / "linked")
    (OUTD / "linked/episodes/libero_10").mkdir(parents=True)
    recs = []
    for r in lk.itertuples():
        src = RUN / r.source_dir
        rec = records(src)[r.key]
        tgt = OUTD / "linked" / rec["file"]
        os.symlink(os.path.relpath(src / rec["file"], tgt.parent), tgt)
        rec = dict(rec, source_dir=r.source_dir, file_in_source=rec["file"], linked_file=str(tgt.relative_to(OUTD)),
                   rerun_of_gpu0=True, check=dict(scene_identical=bool(r.scene_identical), noise_seed_ok=bool(r.noise_seed_ok),
                                                  settings_differing=r.settings_differing, sw_same=bool(r.sw_same),
                                                  scene_reference=r.scene_reference))
        recs.append(rec)
    (OUTD / "linked.jsonl").write_text("".join(json.dumps(x) + "\n" for x in recs))
    done = set(lk.key)
    todo = [k for k in keys if k not in done]
    (OUTD / "keys_to_run.txt").write_text("".join(k + "\n" for k in todo))
    bad = df[(df.kind == "linked") & ~df.passed]
    print(f"GPU-0 keys {len(keys)}; linked re-runs checked {int((df.kind == 'linked').sum())}, passed {len(lk)}, failed {len(bad)}; "
          f"keys to run {len(todo)}")
    if len(bad):
        print(bad[["key", "source_dir", "reason"]].to_string())
    df.to_csv(OUTD / "linked_check.csv", index=False)


def cmd_check():
    keys, c6, plan, df = run_checks()
    OUTD.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTD / "scene_check.csv", index=False)
    used = df[df.passed].drop_duplicates("key")
    s = dict(gpu0_keys=len(keys), keys_with_passing_rerun=int(used.key.nunique()),
             by_kind=used.kind.value_counts().to_dict(), failed_rows=int((~df.passed & (df.kind != "missing")).sum()),
             keys_failed_without_passing_rerun=len(set(df[~df.passed & (df.kind != "missing")].key) - set(used.key)),
             missing=int((df.kind == "missing").sum()),
             scene_not_identical=int((df.get("scene_identical", pd.Series(dtype=bool)) == False).sum()),  # noqa: E712
             bit_identical_of_passing=int(used.get("bit_identical", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
             outcome_changed_of_passing=int((used.orig_success.notna() & (used.orig_success != used.rerun_success)).sum()),
             complete=bool(used.key.nunique() == len(keys)))
    (OUTD / "scene_check.json").write_text(json.dumps(s, indent=1, default=str))
    RES.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUTD / "scene_check.csv", RES / "pi05_scene_check.csv")
    shutil.copy(OUTD / "scene_check.json", RES / "pi05_scene_check.json")
    print(json.dumps(s, indent=1, default=str))
    fails = df[~df.passed & (df.kind != "missing")]
    if len(fails):
        print("FAILED rows:\n" + fails[["key", "source_dir", "reason"]].to_string())
    sys.exit(0 if s["complete"] else 3)


if __name__ == "__main__":
    {"keys": cmd_keys, "check": cmd_check}[sys.argv[1]]()
