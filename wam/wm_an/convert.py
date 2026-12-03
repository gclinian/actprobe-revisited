"""[exp-an] Policy-agnostic converter: per-call action chunks (env space) -> official ActProbe feature rows.

`features_from_chunks(chunks, s)` is the ONLY place where TCE / ACM are computed. It calls the official
`compute_chunk_mse` (TCE) and `compute_action_norm` (ACM) of
benchmarks/pi0_libero/scripts/collect/extract_features.py (imported unchanged), in the same loop structure as the
official `extract_all` (prev_actions = None at the first call -> chunk_mse 0; executed part = chunk[:s]).
Any policy (VLA or world-action model) is plugged in by producing, per episode, the list of the chunks it returned at
each policy call (env-space actions, shape (H, D)), the number of executed steps per call s, the instruction and the
success flag; `write_feature_set` writes the official jsonl layout + meta.json.
"""
from __future__ import annotations

import importlib.util
import shutil
from collections import Counter, defaultdict

import numpy as np

from wm_an import common as C

_EXTRACT = None


def official_extractor():
    """The official feature-extraction module (functions only; its CLI is not run)."""
    global _EXTRACT
    if _EXTRACT is None:
        p = C.REPO / "benchmarks/pi0_libero/scripts/collect/extract_features.py"
        spec = importlib.util.spec_from_file_location("ap_extract_features", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _EXTRACT = mod
    return _EXTRACT


CHANNEL_GROUPS = {   # action-dimension groups per feature space (channel decomposition)
    "env7": {"trans": [0, 1, 2], "rot": [3, 4, 5], "grip": [6]},
    "env6": {"trans": [0, 1, 2], "rot": [3, 4, 5]},
    "raw10": {"trans": [0, 1, 2], "rot": [3, 4, 5, 6, 7, 8], "grip": [9]},
}
GRIP_IDX = {"env7": 6, "raw10": 9, "env6": None}


def features_from_chunks(chunks, s, space=None, tce_window=None, acm_steps=None):
    """chunks: sequence of K arrays (H, D) = the chunk returned at each policy call (detector stream), in call order.
    s: detector stride = env steps between consecutive calls (= executed steps per call without monitoring).
    Returns list of K dicts {t, chunk_mse, action_norm} (official functions). With `space` in CHANNEL_GROUPS the
    dicts also carry the channel decomposition (not used by the detector; the official loader ignores these keys):
      tce_sse_<g> = sum over the overlap (prev[s:], cur[:H-s]) of squared differences of group g's dimensions
                    (sum over groups / (overlap x D) = chunk_mse, asserted),
      acm_ss_<g>  = sum of squares of cur[:s] over group g (sum / (s x D) = action_norm^2, asserted),
      grip_flip   = number of overlap steps where sign(prev gripper) != sign(cur gripper), n_overlap = overlap
                    steps compared (0 at the first call).
    Overlap-restricted controls (used for smolvla_lw_ov8 / _ovfar): tce_window = (a, b) restricts TCE to overlap
    steps a..b-1, i.e. mse(prev[s+a:s+b], cur[a:b]) = official compute_chunk_mse(prev[a:s+b], cur[a:s+b], s);
    acm_steps = n computes ACM = official compute_action_norm(cur, n) (first n steps of the chunk)."""
    X = official_extractor()
    groups = CHANNEL_GROUPS.get(space) if space else None
    gi = GRIP_IDX.get(space) if space else None
    steps, prev = [], None
    for t, a in enumerate(chunks):
        a = np.asarray(a, dtype=np.float32)
        if a.ndim == 3:            # (1, H, D) as in the official extractor
            a = a[0]
        # s == H (no overlap) is allowed: the official compute_chunk_mse then returns 0.0 at every call (kept
        # unchanged = what the unchanged detector sees); meta.json records overlap = 0 / tce_defined = false.
        assert a.ndim == 2 and a.shape[0] >= s >= 1, (a.shape, s)
        wa, wb = tce_window if tce_window else (0, a.shape[0] - s)
        pw = prev[wa:s + wb] if prev is not None else None
        st = {"t": t,
              "chunk_mse": X.compute_chunk_mse(pw, a[wa:s + wb], s),     # TCE (0 at the first call)
              "action_norm": X.compute_action_norm(a, acm_steps or s)}   # ACM
        if tce_window:
            assert prev is None or len(pw) == s + wb - wa
        if groups is not None:
            assert sum(len(v) for v in groups.values()) == a.shape[1], (space, a.shape)
            H = a.shape[0]
            if prev is not None and H > s:
                d2 = (prev[s + wa:s + wb].astype(np.float64) - a[wa:wb].astype(np.float64)) ** 2
                tot = 0.0
                for g, idx in groups.items():
                    st[f"tce_sse_{g}"] = float(d2[:, idx].sum())
                    tot += st[f"tce_sse_{g}"]
                assert abs(tot / d2.size - st["chunk_mse"]) <= 1e-5 * max(1.0, st["chunk_mse"]) + 1e-9
                st["n_overlap"] = wb - wa
                st["grip_flip"] = int((np.sign(prev[s + wa:s + wb, gi]) != np.sign(a[wa:wb, gi])).sum()) \
                    if gi is not None else 0
            else:
                for g in groups:
                    st[f"tce_sse_{g}"] = 0.0
                st["n_overlap"], st["grip_flip"] = 0, 0
            e2 = a[:(acm_steps or s)].astype(np.float64) ** 2
            for g, idx in groups.items():
                st[f"acm_ss_{g}"] = float(e2[:, idx].sum())
            assert abs(e2.sum() / e2.size - st["action_norm"] ** 2) <= 1e-5 * max(1.0, st["action_norm"] ** 2)
        steps.append(st)
        prev = a
    return steps


def write_feature_set(tag, episodes, meta):
    """episodes: list of dicts with task_id (int 0-9, LIBERO-10 order of task_instructions.json), task_description,
    episode_id, success, steps (from features_from_chunks or copied), and extra fields key, init, seed, source
    (+ any other scalars). Writes $RUN/data/an/features/<tag>/{metrics_logs/task_<i>.jsonl, meta.json,
    task_embeddings.npy, task_instructions.json}. Episode order inside a task file = order given."""
    import json
    out = C.feature_dir(tag)
    ml = out / "metrics_logs"
    ml.mkdir(parents=True, exist_ok=True)
    for old in ml.glob("task_*.jsonl"):
        old.unlink()
    instr = C.task_instructions()
    by_task = defaultdict(list)
    for e in episodes:
        assert C.norm_instr(e["task_description"]) == C.norm_instr(instr[f"task_{int(e['task_id'])}"]), e["key"]
        assert e["length"] == len(e["steps"])
        by_task[int(e["task_id"])].append(e)
    for tid in sorted(by_task):
        with open(ml / f"task_{tid}.jsonl", "w") as fh:
            for e in by_task[tid]:
                fh.write(json.dumps(e) + "\n")
    shutil.copy2(C.OFFICIAL_DATA / "task_embeddings.npy", out / "task_embeddings.npy")
    shutil.copy2(C.OFFICIAL_DATA / "task_instructions.json", out / "task_instructions.json")
    per_task = {}
    for tid in sorted(by_task):
        eps = by_task[tid]
        per_task[f"task_{tid}"] = dict(n=len(eps), n_fail=sum(not e["success"] for e in eps),
                                       success_rate=float(np.mean([e["success"] for e in eps])),
                                       instruction=instr[f"task_{tid}"])
    meta = dict(meta)
    meta.setdefault("overlap", int(meta["H"]) - int(meta["s"]))
    meta.setdefault("tce_defined", bool(meta["overlap"] > 0))
    meta.setdefault("control_hz", 20)
    meta.setdefault("complete", None)
    meta.update(tag=tag, n_episodes=len(episodes), n_fail=sum(not e["success"] for e in episodes),
                success_rate=float(np.mean([e["success"] for e in episodes])), per_task=per_task,
                seeds=dict(Counter(int(e["seed"]) for e in episodes)),
                calls_per_episode=dict(mean=float(np.mean([e["length"] for e in episodes])),
                                       min=int(min(e["length"] for e in episodes)),
                                       max=int(max(e["length"] for e in episodes))))
    C.dump(out / "meta.json", meta)
    return meta
