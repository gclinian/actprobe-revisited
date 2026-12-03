# [exp-G0S] Settings of the SmolVLA GPU-0 re-run chain (scripts/g0s_chain.sh; was gpu0_rerun_chain.sh). Re-read at the start of every
# stage (and of every re-launch of a stage), so an edit takes effect at the next stage without restarting the chain.
# Workers per stage (all on GPU 1). Lead's instruction: 6 for stages 1-2, 3 for stages 3-5 (a pi0.5 worker of another
# agent shares GPU 1 after campaign 2).
W_STAGE1=6   # campaign 1, LIBERO-10 keys          -> campaign1_gpu1
W_STAGE2=4   # campaign 2                          -> campaign2_gpu1
W_STAGE3=5   # campaign 1, other suites            -> campaign1_gpu1 (+ COMPLETE)
W_STAGE4=3   # campaign 4                          -> campaign4_gpu1 (+ COMPLETE)
W_STAGE5=3   # validation sets                     -> validate_gpu1, _validate_perturb/*_gpu1
# Free-memory guard of src/aprollout/worker_loop.sh: a worker (about 2.6 GB) starts only when GPU 1 has at least this
# much free, so about 4 GB stay free for the other agent's probe trainings / other users.
MIN_FREE_MIB=7000
STAGGER_S=60          # seconds between worker starts (model loading; the guard then sees the previous worker)
MAX_LAUNCHES_PER_STAGE=2   # a stage whose workers all ended with keys never run is launched once more
SCENE_HALT_N=5        # periodic check: more than this many non-identical scenes in a campaign -> chain stops (STOP)
CHECK_EVERY_S=600     # periodic scene / noise check while a stage runs
