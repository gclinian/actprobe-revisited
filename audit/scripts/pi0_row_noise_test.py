"""[exp-P0] Row-structure test of Pi0Scorer as used by aprollout.rollout_pi0 (GPU, one process, read-only on data).

On one real observation (libero_10 task 0, init 0, campaign seeding: reset seed of noise seed 0, settle 10 steps):
  A) normal call (generator = episode noise seed)                     -> must equal the logged first call of the
     validation episode (chunks row 0..5, emb) if the observation is reproduced exactly
  B) same call with all five noise draws forced equal to eps0          -> rows 0, 2, 3, 4, 5 must coincide (they differ
     only by noise); row 1 (empty instruction, same eps0) must still differ from row 0
  C) A repeated in the same process                                   -> within-process determinism
  python scripts/pi0_row_noise_test.py <validation campaign dir> [out.npz]
  env PI0_DET=1: torch.use_deterministic_algorithms(True, warn_only=True), cudnn.deterministic, no cudnn.benchmark,
  CUBLAS_WORKSPACE_CONFIG=:4096:8 (set before CUDA init) -> test whether cross-process differences disappear.
  out.npz: call-A chunks / emb / image embeddings, to compare two processes.
"""
import os
if os.environ.get("PI0_DET") == "1":
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
import json
import sys
from pathlib import Path

import numpy as np
import torch

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from vlafd import rollout as R  # noqa: E402
from vlafd import specs as S  # noqa: E402
from aprollout import nominal_specs as NS  # noqa: E402
from aprollout import rollout_nominal as RN  # noqa: E402


def main():
    camp = Path(sys.argv[1])
    R.write_libero_config()
    from libero.libero.envs import OffScreenRenderEnv
    from vlafd.policy_pi0 import Pi0Scorer
    sp = NS.nominal_specs("libero_10")[0]
    init = 0
    env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / sp["bddl"]), camera_heights=256, camera_widths=256)
    env.seed(0)
    init_states = torch.load(S.INIT_ROOT / sp["init_file"], weights_only=False)
    env.reset()
    np.random.seed(RN.reset_seed(sp["task"], 0, init))
    env.reset()  # reset index 1
    obs = env.set_init_state(init_states[init])
    for _ in range(10):
        obs, _, _, _ = env.step(R.DUMMY)
    img = np.ascontiguousarray(obs["agentview_image"][::-1, ::-1])
    wrist = np.ascontiguousarray(obs["robot0_eye_in_hand_image"][::-1, ::-1])
    state = np.concatenate([obs["robot0_eef_pos"], R.quat2axisangle(obs["robot0_eef_quat"]), obs["robot0_gripper_qpos"]])
    if os.environ.get("PI0_DET") == "1":
        torch.use_deterministic_algorithms(True, warn_only=True)
        torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False
    print("deterministic mode", os.environ.get("PI0_DET") == "1", "cudnn.benchmark", torch.backends.cudnn.benchmark,
          "cudnn.deterministic", torch.backends.cudnn.deterministic)
    torch.manual_seed(0); np.random.seed(0)
    sc = Pi0Scorer(n_alt_max=0, n_samples=4, record_attn=False)
    req = sp["candidates"][0]["instruction"]
    ns = RN.noise_seed(sp["task"], 0, init)
    outA = sc(img, wrist, state, req, [], torch.Generator().manual_seed(ns))
    orig = torch.randn

    def same_noise(*a, generator=None, **k):
        e = orig(1, *a[1:], generator=generator, **k)
        return e.expand(a[0], *a[1:]).contiguous()

    torch.randn = same_noise
    try:
        outB = sc(img, wrist, state, req, [], torch.Generator().manual_seed(ns))
    finally:
        torch.randn = orig
    outC = sc(img, wrist, state, req, [], torch.Generator().manual_seed(ns))
    A, B, Cc = outA["chunks"], outB["chunks"], outC["chunks"]
    print("tasks", outA["tasks"])
    print("B (all noise = eps0): max|row0 - row r| for r=2..5:", [float(np.abs(B[0] - B[r]).max()) for r in range(2, 6)])
    print("B: max|row0 - row1| (empty instruction):", float(np.abs(B[0] - B[1]).max()),
          " rms", float(np.sqrt(((B[0] - B[1]) ** 2).mean())))
    print("A vs B rows 0 and 1 (same eps0 in both):", float(np.abs(A[0] - B[0]).max()), float(np.abs(A[1] - B[1]).max()))
    print("A: max|row0 - row r| r=1..5:", [float(np.abs(A[0] - A[r]).max()) for r in range(1, 6)])
    print("C vs A (same process repeat): chunks", float(np.abs(A - Cc).max()), "emb",
          float(np.abs(outA["emb"].astype(np.float32) - outC["emb"].astype(np.float32)).max()))
    # compare with the logged first call of the validation episode
    rec = [json.loads(l) for l in open(camp / "episodes.jsonl") if l.strip()]
    rec = [r for r in rec if r["key"] == RN.episode_key(sp["task"], 0, init) and not r.get("error")]
    if rec:
        z = np.load(camp / rec[0]["file"])
        print("logged call 0 vs A: call_state", float(np.abs(z["call_state"][0] - state.astype(np.float32)).max()),
              " chunks (fp16 stored)", float(np.abs(z["chunks"][0].astype(np.float32) - A.astype(np.float16).astype(np.float32)).max()),
              " emb", float(np.abs(z["emb"][0].astype(np.float32) - outA["emb"].astype(np.float32)).max()))
    print(f"peak torch alloc {torch.cuda.max_memory_allocated() / 2 ** 20:.0f} MiB reserved "
          f"{torch.cuda.max_memory_reserved() / 2 ** 20:.0f} MiB")
    if len(sys.argv) > 2:
        np.savez(sys.argv[2], chunksA=A, embA=outA["emb"], chunksC=Cc, chunksB=B, state=state)
        print("saved", sys.argv[2])
    env.close()


if __name__ == "__main__":
    main()
