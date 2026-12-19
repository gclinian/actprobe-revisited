"""V4, experiment E2 (EXPLORATORY): shared adapter between the official ReAP code and our stored per-call data.

ReAP = "ReAP: From Visual Failure Recognition to Action-Conditioned Risk Prediction for Runtime Failure Monitoring"
(arXiv 2610.16309), official code https://github.com/jerryliujy/ReAP at commit
8cabd01d2babab61787b251cc9f80768d4e1879e (MIT licence). The official code is NOT copied into this repository: it is
cloned on the server into $COMP_WORK/v4/e2/reap/src and imported from there. This module only feeds it our data.
Operational definition: docs/experiments/11_final_v4/external_method.md section 8 (fixed before the pilot).

What this module provides (all read-only on the project data):
  - cache variables pointed into $COMP_WORK/v4/e2/cache (set before torch is imported);
  - Ctx: the stored per-call inputs (comp.rq3_data dataset.npz) and the 224 x 224 frame cache built by
    v4_reap_data.py from the stored re-rendered frames ($COMP_WORK/frames);
  - reap_split(): our scene-grouped fold (comp.rq3_data.make_split) with the validation scenes divided into a
    calibration half (successful episodes only) and a selection half (all episodes);
  - CallDataset / AdapterDataModule: drop-in replacements of reap.data.Rollouts / reap.data.DataModule that return
    exactly the sample dictionaries the official training, validation and scoring code consumes, one sample per
    policy call (observation = the two camera frames of call k; actions = the first 10 steps of the chunk of call k;
    future observation = the frames of call k + 1);
  - patch_reap(): the two run-time substitutions applied to the official code (listed in section 8).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "4")


def e2_root() -> Path:
    w = os.environ.get("COMP_WORK")
    if not w:
        raise RuntimeError("COMP_WORK is not set; source complementarity/env.sh")
    return Path(w) / "v4" / "e2"


def _set_caches() -> None:
    """Every cache and temporary file of E2 goes under $COMP_WORK/v4/e2/cache (the E2 write area)."""
    c = e2_root() / "cache"
    for var, sub in (("HF_HOME", "hf"), ("TORCH_HOME", "torch"), ("XDG_CACHE_HOME", "xdg"), ("MPLCONFIGDIR", "mpl"),
                     ("TMPDIR", "tmp"), ("PIP_CACHE_DIR", "pip"), ("TORCHINDUCTOR_CACHE_DIR", "inductor"),
                     ("TRITON_CACHE_DIR", "triton")):
        os.environ[var] = str(c / sub)
        (c / sub).mkdir(parents=True, exist_ok=True)


_set_caches()


def _short_tmpdir() -> None:
    """DataLoader workers pass batches through UNIX sockets created in TMPDIR (multiprocessing resource sharer and
    torch_shm_manager); a socket path under $COMP_WORK exceeds the 108-byte AF_UNIX limit. Only these ephemeral
    sockets therefore go to a private, short directory /tmp/comp-v4-e2-<pid>, which is removed at exit. No data
    file is written there (caches and outputs stay under $COMP_WORK/v4/e2)."""
    import atexit
    import shutil
    import tempfile
    d = f"/tmp/comp-v4-e2-{os.getpid()}"
    os.makedirs(d, mode=0o700, exist_ok=True)
    os.environ["TMPDIR"] = d
    tempfile.tempdir = None
    pid = os.getpid()
    atexit.register(lambda: shutil.rmtree(d, ignore_errors=True) if os.getpid() == pid else None)


_short_tmpdir()

import numpy as np  # noqa: E402

REAP_COMMIT = "8cabd01d2babab61787b251cc9f80768d4e1879e"
DINO_REVISION = "47b73eefe95e8d44ec3623f8890bd894b6ea2d6c"
H = 10                      # action horizon: env steps executed between two policy calls (official H = 10)
ACT_DIM = 7
CAMERAS = ("main", "wrist")  # official camera names; main = our 'agent' view, wrist = our 'wrist' view
FRAME_KEYS = {"main": "agent", "wrist": "wrist"}
IMG = 224
CAL_SEED = 20261219          # calibration / selection halves of the validation scenes: default_rng([CAL_SEED, fold])
SEEDS = (0, 1, 2)
FOLDS = (0, 1, 2, 3, 4)


def reap_src() -> Path:
    return e2_root() / "reap" / "src"


def dino_dir() -> Path:
    return e2_root() / "reap" / "dinov2-large"


def import_reap():
    p = str(reap_src() / "src")
    if p not in sys.path:
        sys.path.insert(0, p)
    import reap  # noqa: F401
    return reap


def frames_cache() -> tuple[Path, Path]:
    c = e2_root() / "cache"
    return c / "frames224.u8", c / "frames224_index.npz"


def fold_dir(fold: int) -> Path:
    return e2_root() / "data" / f"fold{fold}"


def run_root(fold: int) -> Path:
    return e2_root() / "runs" / f"fold{fold}"


# ----------------------------------------------------------------------------------------------------------------
class Ctx:
    """Per-call arrays of all 3,000 episodes (rows in comp.rq3_data dataset.npz order) and the frame cache."""

    def __init__(self, with_frames: bool = True):
        from comp import rq3_data
        self.d = rq3_data.load_dataset()
        d = self.d
        self.N = d.N
        self.L = d.L.astype(np.int64)                    # stored calls = min(n_calls, 25)
        self.n_calls = d.n_calls.astype(np.int64)        # true episode length in policy calls
        self.result = (1 - d.fail).astype(np.int64)      # official convention: 1 = success, 0 = failure
        self.offset = np.concatenate([[0], np.cumsum(self.L)[:-1]]).astype(np.int64)
        self.frames = None
        if with_frames:
            path, idx = frames_cache()
            z = np.load(idx)
            assert np.array_equal(z["L"], self.L) and np.array_equal(z["offset"], self.offset), "frame cache index"
            assert str(z["keys_sha"]) == rq3_data.keys_sha(d.keys)
            self.frames = np.memmap(path, dtype=np.uint8, mode="r", shape=(int(self.L.sum()), 2, IMG, IMG, 3))

    def actions(self, row: int, k: int) -> np.ndarray:
        """First H = 10 steps of the chunk the policy returned at call k (row 0 of chunks_env = executed row)."""
        a = np.asarray(self.d.A[row, k], np.float32).reshape(50, ACT_DIM)
        return a[:H].copy()

    def call_pos(self, row: int, k: int) -> int:
        assert 0 <= k < self.L[row]
        return int(self.offset[row] + k)


def progress_label(result: int, frame: int, length: int) -> float:
    """Identical to reap.data.preprocessing.progress_label (official training target); length in policy calls."""
    return 0.0 if result == 1 else float(np.clip(frame / max(length - 1, 1), 0, 1))


def reap_split(ctx: Ctx, fold: int) -> dict:
    """Episode rows per ReAP split for one of our folds.
    train       = rq3_data.make_split(d, fold).train (all 3,000-set episodes of the training scenes, as the BCE runs)
    calibration = successful episodes of the calibration half of the validation scenes
    validation  = all episodes of the selection half of the validation scenes (checkpoint selection, official bTWA)
    test        = the fold's test scenes (never read by training, selection or calibration)
    Halves: per task, the sorted validation cells, rng = default_rng([CAL_SEED, fold]), rng.choice(cells,
    size=len(cells) // 2, replace=False) -> calibration cells; the rest -> selection cells."""
    from comp import rq3_data
    d = ctx.d
    sp = rq3_data.make_split(d, fold)
    rng = np.random.default_rng([CAL_SEED, fold])
    cell_task = {int(c): int(t) for c, t in zip(d.cell_id, d.task_id)}
    cal_cells = []
    for t in range(d.n_tasks):
        cs = np.array(sorted(int(c) for c in sp.val_cells if cell_task[int(c)] == t))
        if len(cs) >= 2:
            cal_cells.extend(int(x) for x in rng.choice(cs, size=len(cs) // 2, replace=False))
    cal_cells = np.array(sorted(cal_cells), np.int64)
    sel_cells = np.setdiff1d(sp.val_cells, cal_cells)
    cal = np.flatnonzero(np.isin(d.cell_id, cal_cells) & (ctx.result == 1))
    sel = np.flatnonzero(np.isin(d.cell_id, sel_cells))
    out = {"train": np.sort(sp.train), "calibration": np.sort(cal), "validation": np.sort(sel), "test": np.sort(sp.test),
           "cal_cells": cal_cells, "sel_cells": sel_cells, "split": sp}
    # program checks: no test scene in training, selection or calibration; parts disjoint
    for name in ("train", "calibration", "validation"):
        sp.assert_fit_indices(out[name], d.cell_id)
        assert not np.any(d.fold[out[name]] == fold), name
    assert len(np.intersect1d(cal_cells, sel_cells)) == 0
    assert len(set(out["train"]) & set(out["calibration"])) == 0 and len(set(out["train"]) & set(out["validation"])) == 0
    assert len(set(out["calibration"]) & set(out["validation"])) == 0
    assert np.all(d.fold[out["test"]] == fold)
    return out


# ----------------------------------------------------------------------------------------------------------------
_ACTIVE_CTX: Ctx | None = None


def active_ctx() -> Ctx:
    global _ACTIVE_CTX
    if _ACTIVE_CTX is None:
        _ACTIVE_CTX = Ctx(with_frames=True)
    return _ACTIVE_CTX


def adapter_info(run) -> dict:
    return json.loads((Path(run.data.dataset_dir) / "adapter.json").read_text())


def build_datasets_torch():
    """Define the torch classes lazily (torch is imported only after the caches are set)."""
    import torch
    from torch.utils.data import Dataset

    reap = import_reap()  # noqa: F841
    from reap.data.preprocessing import ActionPreprocessor, ImagePreprocessor, class_lambdas

    class CallDataset(Dataset):
        """One sample per stored policy call of the given episode rows; same keys as reap.data.Rollouts samples."""

        def __init__(self, ctx: Ctx, run, rows, split: str, stage: str, include_future_image: bool, latents=None,
                     latent_pos=None, predictor_train: bool = False):
            self.ctx, self.split, self.stage = ctx, split, stage
            self.include_future_image = include_future_image
            self.images = ImagePreprocessor(False)          # official default: no augmentation
            self.actions = ActionPreprocessor(run.data)     # official action normalisation (q01 / q99 -> [-1, 1])
            self.latents, self.latent_pos = latents, latent_pos
            rows = np.asarray(rows, np.int64)
            self.episodes = {int(r): {"length": int(ctx.n_calls[r])} for r in rows}
            samples = []
            for r in rows:
                for k in range(int(ctx.L[r])):
                    # predictor training: a call whose next frame was not stored (k = 24 of an episode longer than
                    # 25 calls) has no future target and is left out; every other call is a sample.
                    if predictor_train and k + 1 >= ctx.L[r] and k != ctx.n_calls[r] - 1:
                        continue
                    samples.append((int(r), k))
            self.samples = samples

        def __len__(self):
            return len(self.samples)

        def _obs(self, row: int, k: int):
            if self.latents is not None:
                return self.latents[self.latent_pos[(row, k)]]
            f = self.ctx.frames[self.ctx.call_pos(row, k)]
            return np.stack([self.images.transform(np.asarray(f[i]), cam) for i, cam in enumerate(CAMERAS)])

        def __getitem__(self, idx: int) -> dict:
            row, k = self.samples[idx]
            c = self.ctx
            length = int(c.n_calls[row])
            result = int(c.result[row])
            sample = {
                "image": self._obs(row, k),
                "label": np.float32(progress_label(result, k, length)),
                "result": np.int64(result),
                "episode": np.int64(row),
                "frame": np.int64(k),
                "episode_length": np.int64(length),
            }
            if self.stage == "predictor":
                kf = min(k + 1, length - 1)
                if self.include_future_image:
                    # future observation = frames of call k + 1 (official: frame min(t + H, length - 1)); when call
                    # k + 1 was not stored (validation-loss only, never a training sample) the own frame is used
                    sample["future_image"] = self._obs(row, kf if kf < c.L[row] else k)
                sample["future_label"] = np.float32(progress_label(result, kf, length))
                sample["actions"] = self.actions.transform(c.actions(row, k), None)
            return sample

        def training_lambdas(self, sample_count: int, seed: int = 0) -> dict:
            """Same computation as reap.data.rollouts.Rollouts.training_lambdas, over the calls of the train rows."""
            if self.split != "train":
                raise ValueError("Class weights must use train split only")
            results = []
            for r in self.episodes:
                results.extend([int(self.ctx.result[r])] * int(self.ctx.L[r]))
            generator = torch.Generator().manual_seed(seed)
            torch.empty((), dtype=torch.int64).random_(generator=generator)
            indices = torch.randperm(len(results), generator=generator).numpy()
            indices = indices[:sample_count]
            return class_lambdas(np.asarray(results)[indices])

    class AdapterDataModule:
        """Replacement of reap.data.DataModule (same methods); reads the split JSON files of the run config."""

        def __init__(self, run):
            self.run = run
            self.ctx = active_ctx()
            info = adapter_info(run)
            self.fold = int(info["fold"])
            self._ids = {}
            for split in ("train", "calibration", "validation", "test"):
                ids = json.loads(Path(run.data.split_files[split]).read_text())
                if len(set(ids)) != len(ids):
                    raise ValueError(f"Duplicate episode indices in {split}")
                self._ids[split] = sorted(ids)
            if set(self._ids["train"]) & set(self._ids["calibration"]):
                raise ValueError("Episode leakage between train/calibration")
            # program check: nothing of a test scene in training, selection or calibration
            d = self.ctx.d
            test_cells = set(int(x) for x in np.unique(d.cell_id[d.fold == self.fold]))
            for split in ("train", "calibration", "validation"):
                rows = np.asarray(self._ids[split], np.int64)
                assert not np.any(d.fold[rows] == self.fold), f"{split}: test-fold episode"
                assert not (set(int(x) for x in np.unique(d.cell_id[rows])) & test_cells), f"{split}: test scene"
            self.latents = self.latent_pos = None
            if run.stage == "predictor":
                self._encode_latents()

        def _encode_latents(self):
            """Frozen stage-1 encoder outputs for every stored call of the train, calibration and validation rows.
            The predictor stage keeps the detector frozen and in eval mode, so its observation latents are a fixed
            function of the frames: they are computed once here (same Detector, same checkpoint, same bf16 DINOv2
            autocast) instead of twice per sample in every step. Test rows are never encoded here."""
            import time
            from reap.models import Detector
            from reap.models.artifacts import load_checkpoint
            run = self.run
            t0 = time.time()
            det = Detector(run.detector_parameters.model, run.backbone_dir)
            load_checkpoint(det, run.detector_checkpoint)
            dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            det.to(dev).eval()
            rows = sorted(set(self._ids["train"]) | set(self._ids["calibration"]) | set(self._ids["validation"]))
            calls = [(r, k) for r in rows for k in range(int(self.ctx.L[r]))]
            ds = CallDataset(self.ctx, run, [], "train", "detector", False)
            ds.samples = calls
            loader = torch.utils.data.DataLoader(ds, batch_size=64, shuffle=False, num_workers=4)
            out = torch.empty((len(calls), 32, 1024), dtype=torch.float32)
            n = 0
            with torch.no_grad():
                for b in loader:
                    z = ORIG_ENCODER_FORWARD(det.encoder, b["image"].to(dev)).float().cpu()
                    out[n:n + len(z)] = z
                    n += len(z)
            assert n == len(calls)
            self.latents = out
            self.latent_pos = {c: i for i, c in enumerate(calls)}
            del det
            torch.cuda.empty_cache()
            print(f"[adapter] encoded {len(calls)} calls of {len(rows)} episodes in {time.time() - t0:.1f} s",
                  flush=True)
            LATENT_TIMING["seconds"] = time.time() - t0
            LATENT_TIMING["calls"] = len(calls)

        def dataset(self, split: str, stage: str, *, augmentation: bool = False, future_image: bool = True):
            if augmentation:
                raise ValueError("augmentation is off in the official default and in this adaptation")
            if split == "test":
                raise ValueError("the adapter never builds a test dataset inside training")
            lat = self.latents if stage == "predictor" else None
            pos = self.latent_pos if stage == "predictor" else None
            return CallDataset(self.ctx, self.run, self._ids[split], split, stage, future_image, lat, pos,
                               predictor_train=(stage == "predictor" and split == "train"))

        def class_lambdas(self, stage: str, seed: int = 0) -> dict:
            configured = self.run.class_weights
            if configured is not None:
                return {key: float(value) for key, value in configured.items()}
            return self.dataset("train", "detector").training_lambdas(int(self.run.class_weight_samples), seed)

        def audit(self, seed: int = 0) -> dict:
            lam = self.class_lambdas("detector", seed)
            return {
                "dataset": self.run.data.name,
                "horizon": self.run.data.horizon,
                "episodes": {split: len(ids) for split, ids in self._ids.items() if split != "test"},
                "class_lambdas": {"detector": lam, "predictor": lam},
            }

    return CallDataset, AdapterDataModule


LATENT_TIMING: dict = {}
ORIG_ENCODER_FORWARD = None


def patch_reap():
    """Run-time substitutions in the official code (no file of the clone is edited):
    1. reap.training.trainer.DataModule -> AdapterDataModule (our data instead of the LeRobot-v3 loader);
    2. ObservationEncoder.forward passes an input that is already a (B, 32, 1024) latent tensor through unchanged;
       5-D image input runs the original forward. Used only in the predictor stage, whose detector is frozen."""
    global ORIG_ENCODER_FORWARD
    import_reap()
    import reap.training.trainer as trainer
    from reap.models.detector import ObservationEncoder
    CallDataset, AdapterDataModule = build_datasets_torch()
    trainer.DataModule = AdapterDataModule
    if ORIG_ENCODER_FORWARD is None:
        ORIG_ENCODER_FORWARD = ObservationEncoder.forward

        def forward(self, images):
            if images.dim() == 3:
                return images
            return ORIG_ENCODER_FORWARD(self, images)

        ObservationEncoder.forward = forward
    return CallDataset, AdapterDataModule
