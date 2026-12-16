"""X3 inventory, step 5b: are the restored pi0.5 images the images the policy saw? Direct test through the policy itself.

  source complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<i> MUJOCO_EGL_DEVICE_ID=<i>      # from tools/gpu_status.sh (needs ~12 GB)
  RUN_DIR=$ACTPROBE_AUDIT_ROOT $COMP_PY -B complementarity/scripts/p5_emb_check.py --tag <host_gpu>

The pi0.5 rollouts stored, per policy call, the pooled PaliGemma prefix embeddings of the executed row (emb[:, 0]:
mean of the agent-view image tokens, mean of the wrist image tokens, instruction tokens, all language tokens) and the
executed action chunk (chunks_env[:, 0]). Both are functions of the two camera images, the proprioception and the
instruction (and, for the chunk, of the flow-matching noise drawn from the episode's torch generator). This script
feeds the images restored by p5_replay_pilot.py ($COMP_WORK/pi05_probe/frames) together with the recorded
call_state and the instruction through the same scorer (vlafd.policy.Pi05Scorer, lean configuration: rows
[requested, ''], no samples, no attention recording; read-only import) and compares with the record.
Calls checked: 0, 5, 10, ..., 45 of each pilot episode (the generator is advanced for every call, checked or not).
Negative control (one per episode): call 5 scored with the images of call 6 (expected to differ).
bf16 inference is mostly but not always bit-reproducible (meta 'nondeterminism'), so a tiny difference on a few calls
is possible even with identical images; the control shows the size of a real image change.
Outputs: $COMP_WORK/out/08_second_policy/emb_check_<tag>.csv and .json.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import numpy as np  # noqa: E402
import torch  # noqa: E402

AUDIT = Path(os.environ["ACTPROBE_AUDIT_ROOT"])
PI05_DIR = AUDIT / "data/pi05_nominal/campaign6_valid"
WORK = Path(os.environ["COMP_WORK"])
OUT = WORK / "out/08_second_policy"
FRAMES = WORK / "pi05_probe/frames"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--every", type=int, default=5)
    ap.add_argument("--max-call", type=int, default=50)
    ap.add_argument("--frames", default=str(FRAMES), help="directory of restored frames (default: pi05_probe/frames)")
    ap.add_argument("--only", default="", help="comma list of <task_id>:<init>:<seed>:<call>; check only these calls "
                                               "(no control)")
    a = ap.parse_args()
    assert os.environ.get("RUN_DIR") == str(AUDIT), "set RUN_DIR=$ACTPROBE_AUDIT_ROOT (checkpoint and tokenizer)"
    assert os.environ.get("CUDA_VISIBLE_DEVICES"), "GPU job without CUDA_VISIBLE_DEVICES"
    import pandas as pd
    from p5_replay_pilot import pilot_set
    from vlafd.policy import Pi05Scorer

    t0 = time.time()
    torch.manual_seed(0)
    np.random.seed(0)
    sc = Pi05Scorer(n_alt_max=0, n_samples=0, record_attn=False)
    assert sc.share_images and not sc.drop_empty_cameras
    t_load = time.time() - t0
    only = {tuple(int(v) for v in x.split(":")) for x in a.only.split(",") if x}
    rows = []
    for rec in pilot_set():
        ek = (int(rec["task_id"]), int(rec["init"]), int(rec["seed"]))
        if only and not any(o[:3] == ek for o in only):
            continue
        stem = Path(rec["file"]).name[:-4]
        with np.load(PI05_DIR / rec["file"], allow_pickle=False) as z:
            meta = json.loads(str(z["meta_json"]))
            emb = np.asarray(z["emb"])[:, 0]          # (K, 4, 2048) float16
            chs = np.asarray(z["chunks_env"])[:, 0]   # (K, 50, 7) float16
            cs = np.asarray(z["call_state"])
        with np.load(Path(a.frames) / f"{stem}.npz", allow_pickle=False) as f:
            ag, wr = f["agent"], f["wrist"]
        instr = meta["instruction"]
        gen = torch.Generator().manual_seed(int(rec["noise_seed"]))
        n = min(len(ag), a.max_call)
        for i in range(n):
            todo = [("same", i)] if i % a.every == 0 else []
            if only:
                todo = [("same", i)] if ek + (i,) in only else []
            elif i == 5 and n > 6:
                todo.append(("control_next_frame", i + 1))
            if not todo:
                torch.randn(1, sc.cfg.chunk_size, sc.cfg.max_action_dim, generator=gen)  # advance like the rollout
                continue
            gstate = gen.get_state()
            for kind, j in todo:
                gen.set_state(gstate)
                out = sc(ag[j], wr[j], cs[i], instr, [], gen)
                e = out["emb"][0]                     # (4, 2048) float16
                env_ch = sc.post(torch.from_numpy(out["chunks"][:1]).to(sc.device)).float().cpu().numpy()[0]
                d = np.abs(e.astype(np.float32) - emb[i].astype(np.float32))
                rows.append(dict(key=rec["key"], task_id=int(rec["task_id"]), success=int(bool(rec["success"])),
                                 call=i, kind=kind, frame_used=j,
                                 emb_agent_maxdiff=float(d[0].max()), emb_wrist_maxdiff=float(d[1].max()),
                                 emb_task_maxdiff=float(d[2].max()), emb_lang_maxdiff=float(d[3].max()),
                                 emb_bitexact=bool(np.array_equal(e, emb[i])),
                                 chunk_maxdiff=float(np.abs(env_ch.astype(np.float16).astype(np.float32)
                                                            - chs[i].astype(np.float32)).max())))
            # leave the generator where the rollout left it after call i (one draw per call)
        print(json.dumps(rows[-1]), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"emb_check_{a.tag}.csv", index=False)
    s, c = df[df.kind == "same"], df[df.kind != "same"]
    info = dict(tag=a.tag, frames=Path(a.frames).name, only=a.only, cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
                gpu=torch.cuda.get_device_name(0), model_load_s=round(t_load, 1), wall_s=round(time.time() - t0, 1),
                n_episodes=int(df.key.nunique()), n_calls_checked=len(s),
                same_emb_bitexact=int(s.emb_bitexact.sum()),
                same_emb_agent_maxdiff=float(s.emb_agent_maxdiff.max()), same_emb_wrist_maxdiff=float(s.emb_wrist_maxdiff.max()),
                same_chunk_maxdiff=float(s.chunk_maxdiff.max()), same_chunk_exact=int((s.chunk_maxdiff == 0).sum()),
                same_checked_keys=[f"{k}@{i}" for k, i in zip(s.key, s.call)] if only else None,
                control_n=len(c), control_emb_agent_maxdiff_min=float(c.emb_agent_maxdiff.min()) if len(c) else None,
                control_emb_wrist_maxdiff_min=float(c.emb_wrist_maxdiff.min()) if len(c) else None,
                control_emb_lang_maxdiff_min=float(c.emb_lang_maxdiff.min()) if len(c) else None,
                control_emb_bitexact=int(c.emb_bitexact.sum()) if len(c) else None)
    json.dump(info, open(OUT / f"emb_check_{a.tag}.json", "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
