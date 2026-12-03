"""[exp-T7] Validation of the campaign-8 code path (src/aprollout/rollout_perturb_rep.py) -> json + printout.

  python scripts/perturb_rep_validate.py      (rollout or analysis env; CPU only; read-only on campaigns 2 and 4)

Inputs (data/smolvla_nominal/_validate_perturb_rep/): rep (perturb_rep_validate: 20 cells, 2 per task, noise seed 2 for
even / 3 for odd task ids, 3 mm) and reg0 (perturb_rep_validate0: 2 LIVING_ROOM cells with noise seed 0).
Checks:
  (1) scene after displacement and settling vs the campaign-4 3 mm episode of the cell: sim state after reset, the
      displaced state after LIBERO set_init_state, the state after the settle steps (= first policy observation),
      fixtures, model body poses, per-object dx / dy / theta / redraws / poses after displacement and at the first
      observation, first proprio state, first-call camera images; difference must be exactly 0.
  (2) dx, dy recorded in the episode == campaign 4's episodes.jsonl values (exact); plan-time reproduction from the seed
      (meta c4_seed_reproduction).
  (3) first-call chunk (all 6 rows, normalised fp16): differs from campaign 4's 3 mm episode (seed 0), and from every
      other recorded chunk of the cell that could be confused with it: campaign-4 levels 0 / 0.1 / 1 / 10 mm (seed 0),
      the clean campaign-2 episode with the same cell and noise seed (same flow noise, undisplaced scene), and the other
      campaign-8 validation episodes; noise seed == the campaign-2 noise seed of the same cell and seed.
  (4) format: npz array names and episodes.jsonl fields vs campaign 4.
  (6) = item (f): every recorded float array finite; actions / chunks inside campaign 2's per-dimension range.
  (5) reg0: every array vs the campaign-4 3 mm episode (same key except nothing: seed 0) -- regression of the hook path.
Out: data/smolvla_nominal/_validate_perturb_rep/checks.json.
"""
from __future__ import annotations

import json
import re
import sys
import zlib
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
C2, C4 = RUN / "data/smolvla_nominal/campaign2", RUN / "data/smolvla_nominal/campaign4"
V = RUN / "data/smolvla_nominal/_validate_perturb_rep"


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()] if Path(p).exists() else []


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


SCENE = ["sim_state_after_reset", "sim_state_after_init", "sim_state_settled", "sim_state_init_file", "fixture_pos",
         "fixture_quat", "fixture_names", "body_names", "model_body_pos", "model_body_quat", "perturb_dxdy",
         "perturb_theta", "perturb_redraws", "perturb_obj_names", "perturb_obj_index", "perturb_pos_before",
         "perturb_pos_after", "perturb_pos_first_obs", "perturb_quat_after", "perturb_quat_first_obs",
         "first_img_agentview", "first_img_wrist"]


def main():
    c4 = {}
    for r in rj(C4 / "episodes.jsonl"):
        c4[(r["task"], r["init"], r["perturb_um"])] = r
    c2 = {(r["task"], r["seed"], r["init"]): r for r in rj(C2 / "episodes.jsonl")}
    meta = json.load(open(V / "rep/meta.json"))
    rep = {k: r for k, r in last(V / "rep/episodes.jsonl").items()}
    out = dict(seed_reproduction=meta["c4_seed_reproduction"], scenes=[], chunks=[], format={}, reg0=[])
    first = {}
    for k, r in rep.items():
        if r.get("error"):
            out["scenes"].append(dict(key=k, error=r["error"].strip().splitlines()[-1])); continue
        A = load(V / "rep" / r["file"])
        R4 = c4[(r["task"], r["init"], 3000)]
        B = load(C4 / R4["file"])
        d = {x: mad(A[x], B[x]) for x in SCENE}
        d["call_state0"] = mad(A["call_state"][0], B["call_state"][0])
        dx_rec = [[o["dx"], o["dy"]] for o in r["perturb_objects"]]
        dx_c4 = [[o["dx"], o["dy"]] for o in R4["perturb_objects"]]
        out["scenes"].append(dict(key=k, task_id=r["task_id"], seed=r["seed"], init=r["init"], c4_key=R4["key"],
                                  n_objects=len(dx_rec), redraws=r["perturb_redraws_total"], maxabs=d,
                                  xml_equal_normalised=xml_norm(A) == xml_norm(B),
                                  dxdy_record_equal_c4_record=dx_rec == dx_c4,
                                  scene_identical=all(v == 0.0 for v in d.values()) and dx_rec == dx_c4,
                                  n_fixtures=r["n_fixtures"], reset_index=r["reset_index"],
                                  env_recreated=r.get("env_recreated_for_reset_index"), success=r["success"],
                                  c4_success=R4["success"], T=r["T"], c4_T=R4["T"]))
        first[k] = A["chunks"][0]
        # (3) chunk comparisons
        cmp = {}
        for um in (3000, 0, 100, 1000, 10000):
            Z = load(C4 / c4[(r["task"], r["init"], um)]["file"])
            cmp[f"c4_{um}um_seed0"] = mad(A["chunks"][0], Z["chunks"][0])
        R2 = c2[(r["task"], r["seed"], r["init"])]
        Z = load(C2 / R2["file"])
        cmp["c2_clean_same_seed"] = mad(A["chunks"][0], Z["chunks"][0])
        out["chunks"].append(dict(key=k, seed=r["seed"], noise_seed=r["noise_seed"], c2_noise_seed=R2["noise_seed"],
                                  noise_seed_equal_c2=r["noise_seed"] == R2["noise_seed"],
                                  noise_seed_differs_c4=r["noise_seed"] != c4[(r["task"], r["init"], 3000)]["noise_seed"],
                                  first_chunk_maxabs_vs=cmp,
                                  row0_meanabs_vs_c4_3mm=float(np.abs(A["chunks"][0][0].astype(np.float64) - load(C4 / R4["file"])["chunks"][0][0]).mean())))
    keys = list(first)
    other = {}
    for i, a in enumerate(keys):
        dm = [mad(first[a], first[b]) for b in keys if b != a]
        other[a] = min(dm) if dm else None
    for c in out["chunks"]:
        c["first_chunk_min_maxabs_vs_other_c8_validation_episodes"] = other.get(c["key"])
        vals = [v for v in c["first_chunk_maxabs_vs"].values()] + ([other[c["key"]]] if other.get(c["key"]) is not None else [])
        c["differs_from_all"] = all(isinstance(v, float) and v > 0 for v in vals)
    # (4) format
    if rep:
        r = next(x for x in rep.values() if not x.get("error"))
        A = load(V / "rep" / r["file"])
        R4 = c4[(r["task"], r["init"], 3000)]
        B = load(C4 / R4["file"])
        out["format"] = dict(npz_only_c8=sorted(set(A) - set(B)), npz_only_c4=sorted(set(B) - set(A)),
                             rec_only_c8=sorted(set(r) - set(R4)), rec_only_c4=sorted(set(R4) - set(r)),
                             meta_json_only_c8=sorted(set(json.loads(str(A["meta_json"]))) - set(json.loads(str(B["meta_json"])))),
                             meta_json_only_c4=sorted(set(json.loads(str(B["meta_json"]))) - set(json.loads(str(A["meta_json"])))))
    # (5) regression
    for k, r in last(V / "reg0/episodes.jsonl").items():
        if r.get("error"):
            out["reg0"].append(dict(key=k, error=r["error"].strip().splitlines()[-1])); continue
        A = load(V / "reg0" / r["file"])
        R4 = c4[(r["task"], r["init"], 3000)]
        B = load(C4 / R4["file"])
        diff = {}
        for x in sorted(set(A) & set(B)):
            if x in ("infer_ms", "meta_json"):
                continue
            if not (A[x].shape == B[x].shape and np.array_equal(A[x], B[x], equal_nan=A[x].dtype.kind == "f")):
                diff[x] = mad(A[x], B[x]) if x != "model_xml_zlib" else f"text differs; equal normalised: {xml_norm(A) == xml_norm(B)}"
        out["reg0"].append(dict(key=k, c4_key=R4["key"], success=[r["success"], R4["success"]], T=[r["T"], R4["T"]],
                                arrays_compared=len((set(A) & set(B)) - {"infer_ms", "meta_json"}), arrays_differing=diff,
                                arrays_only_new=sorted(set(A) - set(B)), bit_identical=not diff and r["T"] == R4["T"]))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import t7_finite
    out["finite"] = t7_finite.check_dirs([V / "rep", V / "reg0"])
    (V / "checks.json").write_text(json.dumps(out, indent=1, default=str))
    print("seed reproduction:", out["seed_reproduction"])
    for s in out["scenes"]:
        print(s.get("key", "")[-50:], s.get("scene_identical"), s.get("error", ""), {k: v for k, v in s.get("maxabs", {}).items() if v != 0.0})
    for c in out["chunks"]:
        print(c["key"][-50:], c["differs_from_all"], {k: round(v, 3) if isinstance(v, float) else v for k, v in c["first_chunk_maxabs_vs"].items()},
              c["first_chunk_min_maxabs_vs_other_c8_validation_episodes"], c["noise_seed_equal_c2"])
    print("format:", out["format"])
    for x in out["reg0"]:
        print(x)
    print("finite / range:", {k: v for k, v in out["finite"].items() if k != "episodes"})


if __name__ == "__main__":
    main()
