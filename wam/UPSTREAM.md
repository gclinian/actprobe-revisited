# Upstream: ActProbe

The files in this directory are an overlay. They are meant to sit on top of the ActProbe repository

- https://github.com/air-embodied-brain/actprobe
- commit `bcdd52d201527100e0c337addfbc7d8be4a38e38` (Apache License 2.0)

This directory contains only the files that we added on our branch. It does not contain any ActProbe file. The code
here imports ActProbe's modules (`lib_shared`, `benchmarks/*/code`, `scripts/_table1_core.py`, ...) and uses its
released data and checkpoints, which ship inside the ActProbe repository. It does not run without that checkout.

## How to overlay

The code assumes the layout of the original run: a run directory `$WM_RUN` that holds environments, caches, data,
logs and third-party checkouts, with the ActProbe checkout at `$WM_RUN/worktrees/worldmodel`.

```bash
RUN=/path/to/run                       # any empty directory with enough disk space; no spaces in the path
mkdir -p "$RUN/worktrees"
git clone https://github.com/air-embodied-brain/actprobe "$RUN/worktrees/worldmodel"
cd "$RUN/worktrees/worldmodel"
git checkout bcdd52d201527100e0c337addfbc7d8be4a38e38
cp -a /path/to/actprobe-revisited/wam/. .      # adds files only; no upstream file has the same path
source wm_env.sh                               # sets WM_REPO (this checkout) and WM_RUN (default: $WM_REPO/../..)
```

Notes:

- `wm_env.sh` creates cache, data and log directories inside `$WM_RUN`. With a different layout, export `WM_RUN`
  before you source it. Without it, `WM_RUN` is two levels above the checkout. Some number-audit scripts
  (`scripts/audit_r0*`) build the checkout path as `$WM_RUN/worktrees/worldmodel`.
- ActProbe's `.gitignore` ignores `results/` and `figures/`. The copied tables and figures are therefore invisible to
  `git status` in the checkout. Our branch had changed `.gitignore` to track them; that change is not part of this
  release.
- On our branch the upstream `README.md` had an extra section at the top. It is here as `README_WAM.md`.
- Analyses that compare with VLA rollouts of the audit part (`wm_an/sources.py`, tags `smolvla_lw`, `pi05_lw`,
  `pi05_full`) read that part's run directory. Set `ACTPROBE_AUDIT_ROOT` to it (default: `$WM_RUN/../actprobe-audit`).
  In records of those rollouts, the host with the faulty GPU is matched by name; set `WM_FAULTY_GPU_HOST` to that name.
- Third-party checkouts expected under `$WM_RUN/third_party/`: `LIBERO`, `Light-WAM` (commit `db7d05e`), and, for the
  parts that were prepared but not run, `cosmos-policy` (commit `18a2acc`, with the patches in
  `third_party_patches/cosmos_policy/`), `robocasa-cosmos-policy` and `unified_video_action` (commit `fe3dec8`).
- Result tables in `results/` refer to rollout data under `<WAM_ROOT>/data/...`. That data is not part of this release.
