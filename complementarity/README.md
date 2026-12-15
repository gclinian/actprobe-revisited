# Part 5: detector complementarity and the value of continued vision

Code and small result tables for the follow-up study planned in [`docs/plan/PLAN.md`](../docs/plan/PLAN.md), with the
rules fixed in advance in [`docs/plan/PREREGISTRATION.md`](../docs/plan/PREREGISTRATION.md). It reuses the replicated
SmolVLA rollouts, the per-call scores and the trained probes of parts 1-3 and asks two questions:

- **RQ2.** Do failure detectors with similar same-scene AUROC miss the same failures, and does score fusion turn any
  difference into an improvement?
- **RQ3.** With the action chunks, the proprioception and the first frame fixed, do the later camera frames add
  information about the outcome?

## Layout

```
env.sh          environment for the servers (reads the run directory of parts 1-3, writes only to work/)
src/comp/       library: data access, matched pairs and bootstrap, rendering, image features, models
scripts/        entry points (one per step; usage in each header)
tools/          gpu_status.sh (pick the least used GPU), sync.sh (commit, push, update the mirror),
                fetch_results.sh (copy small tables back), leak_check.sh (pre-commit check)
results/        small result tables behind the reported numbers
figures/        figures
work/           frames, features, checkpoints, logs (not in git)
local/          machine-specific settings (not in git): hosts.env, paths.env, leak_patterns.txt
```

## Setup

`local/paths.env` must define `ACTPROBE_AUDIT_ROOT`, the run directory of parts 1-3 (see the main README). The code
never writes there. `local/hosts.env` defines the servers for `tools/gpu_status.sh` and the mirror checkout for
`tools/sync.sh`.

```bash
source complementarity/env.sh
$COMP_PY -B complementarity/scripts/<step>.py --help
```
