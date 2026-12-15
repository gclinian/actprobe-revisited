"""RQ3 data: the cached per-call inputs, the scene-grouped splits, the input groups and the visual-swap donors.

Pre-registration section 5 (inputs 5.1, groups 5.2, training data 5.3) and section 3 (splits).

Per policy call (all sampled at the policy calls, every 10 env steps, at most 25 calls are stored):
  A    the action chunk that was EXECUTED at the call: row 0 of chunks_env (n_calls, 6, 50, 7) of the episode file
       (row layout in the campaign meta.json: row 0 = "requested instruction, noise eps0 (EXECUTED)"), env space,
       float16 as recorded, flattened to 350 values. Checked against the recorded per-step action array.
  P    call_state (n_calls, 8): the proprioception fed to the policy (eef position 3, axis-angle 3, gripper qpos 2).
  V    one image slot = [agent_cls, agent_pm, wrist_cls, wrist_pm] of the frozen encoder at the call (3,072 values);
       V0 = the slot of call 0, Vt = the slot of the current call.
  shared  task one-hot (10) and call index / 50 (LSTM). Nothing else from the simulator enters a model input.

Files (all under $COMP_WORK/rq3 unless another root is given; nothing is written anywhere else):
  dataset.npz          A (N, 25, 350) float16, P (N, 25, 8) float32, L (N,) = min(n_calls, 25), n_calls, fail,
                       keys, stems, task_id (index into `tasks`), tasks, cell_id (index into comp.pairs.cells()),
                       fold (0-4 = test fold seen_k), in_E, seed, init. Rows in episodes.csv order (N = 3,000).
  vis_<tag>.npy        (N, 25, 3072) float16, zero beyond L; built from $COMP_WORK/feats/<tag>/<stem>.npz.

Splits (fixed, identical for every group, probe, cutoff and training seed):
  test   = the cells of the existing scene-grouped test fold (comp.data.folds()).
  val    = 20 % of the remaining cells of every task (round(0.2 * n)), drawn with numpy default_rng([SPLIT_SEED, k]);
           all replicates of a cell stay together.
  train  = the other remaining cells.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

T_MAX = 25                 # calls stored per episode (largest cutoff)
CUTOFFS = (13, 25)
A_DIM = 350
P_DIM = 8
V_SLOT_DIM = 3072
FEAT_PARTS = ("agent_cls", "agent_pm", "wrist_cls", "wrist_pm")
N_FOLDS = 5
SPLIT_SEED = 20261215      # validation-scene draw
VAL_FRAC = 0.2
SWAP_SEED = 20261216       # visual-swap donor draws: default_rng([SWAP_SEED, repeat])
NEG_SEED = 20261217        # negative-control label permutation: default_rng([NEG_SEED, fold, training seed])
PART_TRAIN, PART_VAL, PART_TEST = 0, 1, 2

# groups: ordered slots (slot name, source). Slot names fix the architecture; the source says what fills the slot.
# M6 and M7 have the same slots (A, P, V0, Vt); in M6 the second image slot is filled with V0 again.
GROUPS = {
    "M1": (("A", "A"),),
    "M2": (("P", "P"),),
    "M3": (("V0", "V0"), ("Vt", "Vt")),
    "M4": (("A", "A"), ("P", "P")),
    "M5": (("A", "A"), ("V0", "V0"), ("Vt", "Vt")),
    "M6": (("A", "A"), ("P", "P"), ("V0", "V0"), ("Vt", "V0")),
    "M7": (("A", "A"), ("P", "P"), ("V0", "V0"), ("Vt", "Vt")),
}
NO_VISION = ("M1", "M2", "M4")
VISION = ("M3", "M5", "M6", "M7")
SRC_DIM = {"A": A_DIM, "P": P_DIM, "V0": V_SLOT_DIM, "Vt": V_SLOT_DIM}


def needs_vision(group: str) -> bool:
    return any(src in ("V0", "Vt") for _, src in GROUPS[group])


def slot_dims(group: str) -> dict:
    return {name: SRC_DIM[src] for name, src in GROUPS[group]}


def work_dir() -> Path:
    w = os.environ.get("COMP_WORK")
    if not w:
        raise RuntimeError("COMP_WORK is not set; source complementarity/env.sh")
    return Path(w)


def default_root() -> Path:
    return work_dir() / "rq3"


def keys_sha(keys) -> str:
    """Fingerprint of the episode order (stored in every per-model result file instead of the 3,000 keys)."""
    import hashlib
    return hashlib.sha1("\n".join(str(k) for k in keys).encode()).hexdigest()


def episode_stem(key: str) -> str:
    """File stem of an episode file (aprollout.rollout_nominal.ep_filename without .npz)."""
    return key.replace("/", "__").replace("|", "__")


# ----------------------------------------------------------------------------------------------------------------
@dataclass
class Data:
    """The per-call inputs of all episodes (numpy, host memory). V is None for the groups without images."""
    keys: np.ndarray
    A: np.ndarray            # (N, T, 350) float16/float32
    P: np.ndarray            # (N, T, 8)
    L: np.ndarray            # (N,) calls available within T_MAX
    fail: np.ndarray         # (N,) 1 = failure
    task_id: np.ndarray      # (N,)
    cell_id: np.ndarray      # (N,)
    fold: np.ndarray         # (N,) test fold 0..4
    in_E: np.ndarray         # (N,)
    n_tasks: int = 10
    V: np.ndarray | None = None   # (N, T, 3072) float16
    tasks: np.ndarray | None = None
    n_calls: np.ndarray | None = None

    @property
    def N(self) -> int:
        return len(self.keys)

    def key_index(self) -> dict:
        return {str(k): i for i, k in enumerate(self.keys)}


def load_dataset(path: Path | str | None = None, vis: Path | str | None = None, mmap_vis: bool = True) -> Data:
    path = Path(path) if path else default_root() / "dataset.npz"
    z = np.load(path, allow_pickle=False)
    d = Data(keys=z["keys"].astype(str), A=z["A"], P=z["P"].astype(np.float32), L=z["L"].astype(np.int64),
             fail=z["fail"].astype(np.int64), task_id=z["task_id"].astype(np.int64),
             cell_id=z["cell_id"].astype(np.int64), fold=z["fold"].astype(np.int64), in_E=z["in_E"].astype(np.int64),
             n_tasks=int(len(z["tasks"])), tasks=z["tasks"].astype(str), n_calls=z["n_calls"].astype(np.int64))
    if vis is not None:
        V = np.load(vis, mmap_mode="r" if mmap_vis else None)
        assert V.shape == (d.N, d.A.shape[1], V_SLOT_DIM), V.shape
        d.V = V
    return d


def vis_path(tag: str, root: Path | None = None) -> Path:
    return (root or default_root()) / f"vis_{tag}.npy"


# ----------------------------------------------------------------------------------------------------------------
# splits
@dataclass
class Split:
    fold: int
    train: np.ndarray        # episode indices
    val: np.ndarray
    test: np.ndarray
    train_cells: np.ndarray
    val_cells: np.ndarray
    test_cells: np.ndarray

    def part(self, N: int) -> np.ndarray:
        p = np.full(N, -1, np.int8)
        p[self.train] = PART_TRAIN
        p[self.val] = PART_VAL
        p[self.test] = PART_TEST
        return p

    def assert_fit_indices(self, idx, cell_id) -> None:
        """Hard guard: indices used for fitting / selection must not touch a test cell."""
        bad = np.intersect1d(np.unique(cell_id[np.asarray(idx)]), self.test_cells)
        assert bad.size == 0, f"fold {self.fold}: {bad.size} TEST cells used for fitting/selection"


def make_split(d: Data, fold: int, seed: int = SPLIT_SEED, val_frac: float = VAL_FRAC) -> Split:
    test_cells = np.unique(d.cell_id[d.fold == fold])
    rest = np.unique(d.cell_id[d.fold != fold])
    cell_task = {}
    for c, t in zip(d.cell_id, d.task_id):
        cell_task[int(c)] = int(t)
    rng = np.random.default_rng([seed, fold])
    val_cells = []
    for t in range(d.n_tasks):
        cs = np.array(sorted(c for c in rest if cell_task[int(c)] == t))
        n_val = int(round(val_frac * len(cs)))
        if n_val:
            val_cells.extend(rng.choice(cs, size=n_val, replace=False).tolist())
    val_cells = np.array(sorted(val_cells), np.int64)
    train_cells = np.setdiff1d(rest, val_cells)
    tr = np.flatnonzero(np.isin(d.cell_id, train_cells))
    va = np.flatnonzero(np.isin(d.cell_id, val_cells))
    te = np.flatnonzero(np.isin(d.cell_id, test_cells))
    sp = Split(fold, tr, va, te, train_cells, val_cells, test_cells)
    # invariants
    assert len(np.intersect1d(train_cells, test_cells)) == 0 and len(np.intersect1d(val_cells, test_cells)) == 0
    assert len(np.intersect1d(train_cells, val_cells)) == 0
    assert len(tr) + len(va) + len(te) == d.N
    assert np.all(d.fold[te] == fold) and not np.any(d.fold[tr] == fold) and not np.any(d.fold[va] == fold)
    sp.assert_fit_indices(tr, d.cell_id)
    sp.assert_fit_indices(va, d.cell_id)
    return sp


def fit_labels(d: Data, sp: Split, shuffle: bool = False, seed: int = 0) -> np.ndarray:
    """Labels handed to the fitting code: float, NaN on every TEST episode (the fitting code cannot see them).
    shuffle=True (negative control, pre-registration section 6): the labels of the training and validation episodes
    are permuted within each task (task base rate kept), with default_rng([NEG_SEED, fold, seed]).
    The permutation depends only on (fold, seed) and the dataset, never on the group or probe: shuffled runs of
    different groups (e.g. M6 and M7) with the same (fold, training seed) get the SAME shuffled labels, so their
    difference is paired (checked by rq3_selftest 'shuffle' and by y_fit_sha in every model's meta)."""
    y = d.fail.astype(np.float64).copy()
    y[sp.test] = np.nan
    if shuffle:
        rng = np.random.default_rng([NEG_SEED, sp.fold, seed])
        fit = np.concatenate([sp.train, sp.val])
        for t in range(d.n_tasks):
            idx = np.sort(fit[d.task_id[fit] == t])
            y[idx] = y[rng.permutation(idx)]
    return y


# ----------------------------------------------------------------------------------------------------------------
# logistic-regression summaries
def _slot_source(d: Data, src: str, idx: np.ndarray, donor: np.ndarray | None):
    if src == "A":
        return d.A[idx]
    if src == "P":
        return d.P[idx]
    if d.V is None:
        raise ValueError("this group needs image features (give --feats)")
    if src == "V0":
        v0 = np.asarray(d.V[idx, 0])
        return np.repeat(v0[:, None, :], d.A.shape[1], axis=1)
    if src == "Vt":
        if donor is None:
            return np.asarray(d.V[idx])
        # visual swap replaces V_1:t only: call 0 stays the receiver's own frame
        v = np.array(d.V[donor[idx]])
        v[:, 0] = np.asarray(d.V[idx, 0])
        return v
    raise KeyError(src)


def summarize(x: np.ndarray, n: np.ndarray) -> np.ndarray:
    """Fixed-length summary of calls 0..n-1 of every row: [mean, last, range (max - min)] -> (B, 3 d).
    n >= 1 required (an episode with one call gives mean = last = x0, range = 0)."""
    x = np.asarray(x, np.float32)
    n = np.asarray(n, np.int64)
    assert np.all(n >= 1)
    B, T, D = x.shape
    m = (np.arange(T)[None, :] < n[:, None])[..., None]
    mean = np.where(m, x, 0).sum(1) / n[:, None]
    last = x[np.arange(B), n - 1]
    mx = np.where(m, x, -np.inf).max(1)
    mn = np.where(m, x, np.inf).min(1)
    return np.concatenate([mean, last, mx - mn], axis=1)


def summary_features(d: Data, group: str, c: int, idx: np.ndarray, donor: np.ndarray | None = None,
                     chunk: int = 256) -> dict:
    """{slot name: (len(idx), 3 d) summary over calls 0..min(L, c)-1}. donor (N,) replaces the Vt source."""
    idx = np.asarray(idx)
    out = {}
    for name, src in GROUPS[group]:
        parts = []
        for s in range(0, len(idx), chunk):
            ii = idx[s:s + chunk]
            x = _slot_source(d, src, ii, donor)[:, :c]
            parts.append(summarize(x, np.minimum(d.L[ii], c)))
        out[name] = np.concatenate(parts) if parts else np.zeros((0, 3 * SRC_DIM[src]), np.float32)
    return out


# ----------------------------------------------------------------------------------------------------------------
# visual swap
def swap_donors(d: Data, c: int, repeat: int, receivers: np.ndarray | None = None, seed: int = SWAP_SEED) -> tuple:
    """Donor episode for the Vt sequence of every receiver (default: every episode), for one repeat.
    The donor supplies calls 1..c-1 of the Vt slot only (V_1:t); call 0 of the Vt slot and the V0 slot stay the
    receiver's own (see DevData.inputs and _slot_source).

    Rule: the donor is drawn uniformly among the OTHER replicates of the same cell that are in set E and have at least
    as many calls within the cutoff as the receiver (min(n_calls, c) >= receiver's); outcomes are never looked at.
    A receiver without an eligible donor keeps its own sequence (counted in the second return value).
    Returns (donor (N,) episode indices, identity for non-receivers; n_receivers_without_donor)."""
    rng = np.random.default_rng([seed, repeat])
    N = d.N
    donor = np.arange(N)
    recv = np.arange(N) if receivers is None else np.asarray(receivers)
    Lc = np.minimum(d.L, c)
    by_cell = {}
    for i in np.flatnonzero(d.in_E == 1):
        by_cell.setdefault(int(d.cell_id[i]), []).append(i)
    n_none = 0
    for i in sorted(recv.tolist()):
        cand = [j for j in by_cell.get(int(d.cell_id[i]), []) if j != i and Lc[j] >= Lc[i]]
        if cand:
            donor[i] = cand[int(rng.integers(len(cand)))]
        else:
            n_none += 1
    return donor, n_none
