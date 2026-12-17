"""v3 item Y4 (EXPLORATORY phase 3), analysis B, inference part: Outcome-controlled Visual Swap
(docs/plan/PLAN_1223_V3.md section 6). Inference with the FROZEN phase-1 M7 and M6 checkpoints only; nothing is trained.

Code paths reused unchanged (imported, not copied):
  comp.rq3_data.load_dataset / vis_path / swap_donors / make_split      data, test folds, phase-1 donors
  comp.rq3_train.setup_torch / DevData / score_lstm / running_max_at     device setup (TF32 off), the swap wiring of
                                                                         DevData.inputs (= rq3_data._slot_source:
                                                                         calls 1..c-1 of the Vt slot from the donor;
                                                                         call 0 and V0 stay the receiver's own),
                                                                         sigmoid per call, running max over 0..c-1
  scripts/rq3_run.load_lstm                                              checkpoint -> MonitorLSTM, eval mode; the
                                                                         normalisation is the mu_/sd_ buffers inside
  comp.rq3_train.select_config + comp.v3.config                          the selected grid configuration

Every model scores ALL test episodes of its fold in every pass (exactly the batches of the original evaluation, chunk
512), so s(i, i) is computed in the same batch layout as the stored scores. A swap pass changes only the donor array.

  source <mirror>/complementarity/env.sh
  export CUDA_VISIBLE_DEVICES=<gpu from tools/gpu_status.sh>
  nice -n 10 $COMP_PY -B complementarity/scripts/v3_b_infer.py [--small]

Writes caches to $COMP_WORK/v3/B/ (npz) and nothing else. --small: fold 0, training seed 0, M7 only (timing run;
written to $COMP_WORK/v3/B/small/).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

from comp import rq3_data as RD, rq3_train as RT, v3, v3_swap as VS  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rq3_run  # noqa: E402  (phase-1 runner: load_lstm)

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "4"         # rq3_run sets 1 at import; numpy and torch are already loaded

FEATS = "dinov3_vitb16"
N_REPEATS_P1 = 20


def log(m):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {m}", flush=True)


def taipei() -> str:
    return subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True,
                          env={**os.environ, "TZ": "Asia/Taipei"}).stdout.strip()


def cache_dir(small: bool) -> Path:
    p = Path(os.environ["COMP_WORK"]) / "v3" / "B" / ("small" if small else "")
    p.mkdir(parents=True, exist_ok=True)
    return p


def models_dir() -> Path:
    return v3.rq3_root() / "runs" / "main" / "models"


def load_models(group: str, c: int, folds, seeds, device: str) -> tuple:
    """{(fold, seed): model} of the selected configuration; list of checkpoint ids."""
    cfgs = v3.config(group, c)
    out, ids = {}, []
    for f in folds:
        for s in seeds:
            cfg = str(cfgs[f, s])
            sel, _, _ = RT.select_config(models_dir(), "lstm", group, c, f, s)
            assert sel == cfg, f"{group} c={c} f{f} s{s}: select_config {sel} != score-file config {cfg}"
            mid = RT.model_id("lstm", group, c, f, s, cfg)
            m, _ = rq3_run.load_lstm(models_dir() / f"{mid}.pt", device)
            assert not m.training
            out[(f, s)] = m
            ids.append(mid)
    return out, ids


def score_pass(models, dd, group, c, tests, seeds, folds, N, donor=None) -> np.ndarray:
    """(len(seeds), N) episode scores of all test episodes (NaN elsewhere) for one donor array (None = natural)."""
    sc = np.full((len(seeds), N), np.nan)
    for f in folds:
        te = tests[f]
        for si, s in enumerate(seeds):
            pc = RT.score_lstm(models[(f, s)], dd, group, te, c, donor)
            sc[si, te] = RT.running_max_at(pc, c)
    return sc


@torch.no_grad()
def score_broken_m6(model, dd, te, c, donor) -> np.ndarray:
    """DEMONSTRATION ONLY (shows that check 2 can fail): M6 with a deliberately WRONG wiring that fills M6's second
    image slot with the swapped current-image sequence (receiver's call 0, donor's calls 1..c-1), i.e. M7's source.
    (Feeding the donor's V0 would not do: all runs of one scene share the call-0 frame.) Not used for any result."""
    slots = RD.GROUPS["M6"]
    dn = torch.as_tensor(donor, device=dd.device)
    out = []
    for s0 in range(0, len(te), 512):
        ii = torch.as_tensor(te[s0:s0 + 512], device=dd.device)
        x, sh, m = dd.inputs(slots, ii, c, dn)
        x["Vt"] = torch.cat([dd.V[ii, 0:1], dd.V[dn[ii], 1:c]], dim=1)
        p = torch.sigmoid(model(x, sh))
        p = torch.where(m > 0, p, torch.full_like(p, float("nan")))
        out.append(p.float().cpu().numpy())
    return RT.running_max_at(np.concatenate(out), c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true", help="fold 0, training seed 0, M7 only (timing)")
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    if not os.environ.get("CUDA_VISIBLE_DEVICES") or not torch.cuda.is_available():
        sys.exit("needs a GPU: export CUDA_VISIBLE_DEVICES from tools/gpu_status.sh")
    t_start = time.time()
    meta = dict(item="Y4 v3_b inference", status="exploratory (phase 3)", started_taipei=taipei(), small=a.small,
                torch=torch.__version__, cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(),
                device="cuda", gpu_model=torch.cuda.get_device_name(0), precision="float32, TF32 off "
                "(rq3_train.setup_torch), eval mode, score_lstm chunk 512, all test episodes of a fold per pass",
                timings={})
    RT.setup_torch(a.threads)
    out = cache_dir(a.small)
    d = RD.load_dataset(vis=RD.vis_path(FEATS), mmap_vis=False)
    N = d.N
    dd = RT.DevData(d, "cuda", True)
    log(f"data on GPU ({torch.cuda.get_device_name(0)}), N = {N}")
    folds = [0] if a.small else list(range(RD.N_FOLDS))
    seeds = [0] if a.small else list(v3.SEEDS)
    groups = ["M7"] if a.small else ["M7", "M6"]
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    tests = {f: splits[f].test for f in range(RD.N_FOLDS)}
    ckpts = []
    for c in (25, 13):
        pop = VS.population(c)
        rounds = VS.donor_rounds(pop["runs"], N)
        for g in groups:
            t0 = time.time()
            models, ids = load_models(g, c, folds, seeds, "cuda")
            ckpts += ids
            # normalisation statistics of the A and P slots (training fold of each model)
            st = {}
            for (f, s), m in models.items():
                sd_ = m.state_dict()
                st[(f, s)] = {f"{k}_{sl}": sd_[f"{k}_{sl}"].cpu().numpy() for k in ("mu", "sd") for sl in ("A", "P")}
            # 1. natural input (reproduction check) and identity donor (must equal it)
            nat = score_pass(models, dd, g, c, tests, seeds, folds, N)
            ident = score_pass(models, dd, g, c, tests, seeds, folds, N, np.arange(N))
            # 4. swap rounds over the B population
            rows = []
            for si, s in enumerate(seeds):
                for i in pop["receivers"]:
                    if d.fold[i] in folds:
                        rows.append((s, i, i, nat[si, i]))
            for k, (donor, active) in enumerate(rounds):
                sc = score_pass(models, dd, g, c, tests, seeds, folds, N, donor)
                for si, s in enumerate(seeds):
                    for i in np.flatnonzero(active):
                        if d.fold[i] in folds:
                            rows.append((s, i, int(donor[i]), sc[si, i]))
            R = np.array(rows, dtype=float)
            np.savez_compressed(out / f"swap_{g}_c{c}.npz", seed=R[:, 0].astype(int), receiver=R[:, 1].astype(int),
                                donor=R[:, 2].astype(int), score=R[:, 3], natural=nat, identity=ident,
                                seeds=np.array(seeds), folds=np.array(folds), ckpts=np.array(ids))
            np.savez_compressed(out / f"stats_{g}_c{c}.npz",
                                **{f"{k}_f{f}_s{s}": v for (f, s) in st for k, v in st[(f, s)].items()})
            meta["timings"][f"{g}_c{c}_natural_identity_swap_s"] = time.time() - t0
            log(f"{g} c={c}: {len(R)} s(i, j) rows, {len(rounds)} rounds, {time.time() - t0:.1f} s")
            # 2. wiring acceptance: phase-1 random swap with the phase-1 donors (M7 only)
            if g == "M7":
                t1 = time.time()
                p1 = np.full((N_REPEATS_P1, len(seeds), N), np.nan)
                donors = np.zeros((N_REPEATS_P1, N), int)
                for r in range(N_REPEATS_P1):
                    donor, _ = RD.swap_donors(d, c, r)
                    donors[r] = donor
                    p1[r] = score_pass(models, dd, g, c, tests, seeds, folds, N, donor)
                np.savez_compressed(out / f"p1swap_M7_c{c}.npz", score=p1, donor=donors, natural=nat,
                                    seeds=np.array(seeds), folds=np.array(folds))
                meta["timings"][f"p1swap_M7_c{c}_s"] = time.time() - t1
                log(f"phase-1 swap re-scored c={c}: {time.time() - t1:.1f} s")
                # demonstration that check 1 can fail: score fold 0's test episodes with the fold-1 model
                if not a.small:
                    m_wrong = load_models(g, c, [1], [0], "cuda")[0][(1, 0)]
                    pc = RT.score_lstm(m_wrong, dd, g, tests[0], c, None)
                    wrong = RT.running_max_at(pc, c)
                    meta[f"demo_check1_wrong_fold_c{c}"] = dict(
                        description="fold-0 test episodes scored by the fold-1, seed-0 M7 model",
                        max_abs_diff_vs_stored=float(np.abs(wrong - v3.oof("M7", c)[0, tests[0]]).max()))
            # demonstration that check 2 can fail: M6 with a wrong wiring (donor V0 too), round 1 donors
            if g == "M6":
                donor1 = rounds[0][0]
                br = np.full((len(seeds), N), np.nan)
                for f in folds:
                    for si, s in enumerate(seeds):
                        br[si, tests[f]] = score_broken_m6(models[(f, s)], dd, tests[f], c, donor1)
                np.savez_compressed(out / f"demo_m6broken_c{c}.npz", score=br, donor=donor1,
                                    active=rounds[0][1], natural=nat)
            del models
            torch.cuda.empty_cache()
    meta["checkpoints"] = ckpts
    meta["finished_taipei"] = taipei()
    meta["total_s"] = time.time() - t_start
    meta["peak_gpu_mib"] = float(torch.cuda.max_memory_allocated() / 2 ** 20)
    (out / "infer_meta.json").write_text(json.dumps(meta, indent=1))
    log(f"done in {meta['total_s']:.1f} s; peak GPU memory {meta['peak_gpu_mib']:.0f} MiB")


if __name__ == "__main__":
    main()
