"""Round-2 audit F1: cross-process comparison of Cosmos3-Edge rollouts and scene identity across arms (read-only)."""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import json, itertools
import numpy as np

RUN = _WM_RUN
D = RUN + "/data"
DIRS = ["c3_smoke_A_nas16", "c3_smoke_B_nas8", "c3_verify_plain_nas16", "c3_verify_mon8_nas16", "c3_verify2_mon8_nas16",
        "c3_cudnn0_r1", "c3_cudnn0_r2", "c3_campA_nas16_mon8", "c3_campB_nas8"]


def recs(d):
    return {r["key"]: r for r in (json.loads(l) for l in open(f"{D}/{d}/episodes.jsonl"))}


def npz(d, key):
    task, seed, init = key.split("/")[1].split("|")
    return np.load(f"{D}/{d}/episodes/libero_10__{task}__{seed}__{init}.npz", allow_pickle=True)


R = {d: recs(d) for d in DIRS}
for d in DIRS:
    r0 = next(iter(R[d].values()))
    print(f"{d}: n={len(R[d])} pid={r0.get('pid')} nas={r0.get('n_action_steps')} mon={r0.get('monitor_stride')} cudnn_bench={r0.get('cudnn_benchmark')} "
          f"time={min(r['time'] for r in R[d].values())}..{max(r['time'] for r in R[d].values())} keys={sorted(R[d])[:4]}... succ={sum(r['success'] for r in R[d].values())}")


def first_exec_chunk(z):
    if "call_executed" in z.files:
        return z["chunk_env"][np.argmax(z["call_executed"])]
    return z["chunk_env"][0]


print("\npairwise: shared keys, actions_md5 equal, first executed chunk max|diff|, success equal")
for a, b in itertools.combinations(DIRS, 2):
    sh = sorted(set(R[a]) & set(R[b]))
    if not sh:
        continue
    md5 = 0
    diffs = []
    for k in sh:
        za, zb = npz(a, k), npz(b, k)
        md5 += za["action"].shape == zb["action"].shape and np.array_equal(za["action"], zb["action"])
        diffs.append(float(np.max(np.abs(first_exec_chunk(za) - first_exec_chunk(zb)))))
    se = sum(R[a][k]["success"] == R[b][k]["success"] for k in sh)
    nz = [x for x in diffs if x > 0]
    print(f"{a} vs {b}: shared={len(sh)} whole_episode_actions_equal={md5} first_chunk_identical={sum(x == 0 for x in diffs)} "
          f"nonzero range={min(nz) if nz else 0:.4g}-{max(nz) if nz else 0:.4g} succ_equal={se} "
          f"succ a/b={[int(R[a][k]['success']) for k in sh] if len(sh) <= 4 else ''}{[int(R[b][k]['success']) for k in sh] if len(sh) <= 4 else ''} keys={sh if len(sh) <= 4 else ''}")
# magnitude of values
z = npz("c3_campA_nas16_mon8", "libero_10/0|seed0|init0")
c = first_exec_chunk(z)
print("\nfirst chunk |value| median / max per dim:", np.round(np.median(np.abs(c), 0), 3), np.round(np.max(np.abs(c), 0), 3))
# scene identity across arms on shared keys
ARMS = ["c3_smoke_A_nas16", "c3_campA_nas16_mon8", "c3_campB_nas8", "smolvla_campS_nas10", "lw_campL_nas10", "lw_smoke"]
RA = {d: recs(d) for d in ARMS}
print("\nscene identity vs c3_smoke_A_nas16 on its 20 keys (body_pos_md5 / own body_pos+quat arrays / sim_state_reset / first_frame_md5 / noise_seed)")
ref = "c3_smoke_A_nas16"
for d in ARMS[1:]:
    sh = sorted(set(RA[ref]) & set(RA[d]))
    bp = sum(RA[ref][k]["body_pos_md5"] == RA[d][k]["body_pos_md5"] for k in sh)
    arr = sum(np.array_equal(npz(ref, k)["model_body_pos"], npz(d, k)["model_body_pos"]) and
              np.array_equal(npz(ref, k)["model_body_quat"], npz(d, k)["model_body_quat"]) for k in sh)
    ss = sum(np.array_equal(npz(ref, k)["sim_state_reset"], npz(d, k)["sim_state_reset"]) for k in sh)
    ssmax = max(float(np.max(np.abs(npz(ref, k)["sim_state_reset"] - npz(d, k)["sim_state_reset"]))) for k in sh)
    ff = sum(RA[ref][k]["first_frame_md5"] == RA[d][k]["first_frame_md5"] for k in sh)
    ns = sum(RA[ref][k]["noise_seed"] == RA[d][k]["noise_seed"] for k in sh)
    print(f"{d}: shared={len(sh)} body_pos_md5_eq={bp} body_pos+quat arrays eq={arr} sim_state_reset eq={ss} (max|d|={ssmax:.3g}) first_frame_md5 eq={ff} noise_seed eq={ns}")
# all 500 keys S vs L
sh = sorted(set(RA["smolvla_campS_nas10"]) & set(RA["lw_campL_nas10"]))
bp = sum(RA["smolvla_campS_nas10"][k]["body_pos_md5"] == RA["lw_campL_nas10"][k]["body_pos_md5"] for k in sh)
print(f"S vs L all keys: shared={len(sh)} body_pos_md5_eq={bp}")
sh = sorted(set(RA["smolvla_campS_nas10"]) & set(RA["c3_campA_nas16_mon8"]))
print("S vs A shared", len(sh), "body_pos eq", sum(RA["smolvla_campS_nas10"][k]["body_pos_md5"] == RA["c3_campA_nas16_mon8"][k]["body_pos_md5"] for k in sh),
      "sim_state eq", sum(RA["smolvla_campS_nas10"][k]["sim_state_md5"] == RA["c3_campA_nas16_mon8"][k]["sim_state_md5"] for k in sh))
# Light-WAM seed independence
L = recs("lw_smoke")
print("\nlw_smoke seed_independence_maxabs:", {r.get("seed_independence_maxabs") for r in L.values()})
