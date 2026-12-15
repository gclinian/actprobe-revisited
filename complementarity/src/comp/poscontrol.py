"""Positive control (pre-registration section 6, work item W6): can a linear probe on the frozen image features tell
whether an object has been lifted?

Label (from simulator state, never an input of any probe)
---------------------------------------------------------
Per episode file (campaign1_valid / campaign2_valid only): obj_pos_f32 (T, K, 3) of the K tracked bodies named in
`objects`, recorded after env.step(action[t]); touch (T, K) = gripper finger contact with the body.

* Observation step of call i: s_i = call_t[i] - 1 (the observation of call i is sampled inside env step call_t[i]-1,
  within one physics sub-step of the recorded obj_pos_f32[call_t[i]-1]; see docs/experiments/01_rendering/pilot.md).
  Call 0 is observed after the last settle step, before step 0, which is not in the per-step arrays: we use step 0
  (one env step = 50 ms later; the robot has executed one action of the first chunk).
* Resting height z_rest of body k in this episode: median of z[t] over the steps t in REST_WIN = [10, 30) that come
  before the body's first gripper contact. Steps 0-9 are skipped because in tasks 0, 1 and 7 some bodies are still
  falling at call 0 (settling_objects.csv). If the body is touched before step 13 (fewer than 3 such steps), z_rest is
  the median of z over the steps before the first contact (at least step 0), and the episode is flagged.
* "Settled" step t_set of body k: first step t with |z[t] - z_rest| <= SETTLE_TOL (5 mm). Before t_set the body is
  still falling into place and cannot count as lifted.
* lifted_k(t) = t >= t_set_k and z_k[t] - z_rest_k >= LIFT_M (0.02 m).
* Label of call i = any_k lifted_k(s_i)  ("a tracked object is lifted"). Variants (reported, not gated):
  `lifted_goal` = only the bodies that are the first argument of an `in`/`on` goal predicate, `lifted_inhand` = lifted
  and touched by the gripper at s_i (or one step before / after).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

LIFT_M = 0.02
REST_WIN = (10, 30)
SETTLE_TOL = 0.005
N_FRAMES_MAX = 25
CAMS = ("agent_cls", "agent_pm", "wrist_cls", "wrist_pm")
FEAT_TAG = "dinov3_vitb16"


def work() -> Path:
    return Path(os.environ["COMP_WORK"])


def pc_dir() -> Path:
    p = work() / "poscontrol"
    p.mkdir(parents=True, exist_ok=True)
    return p


def out_dir() -> Path:
    p = work() / "out" / "04_controls"
    p.mkdir(parents=True, exist_ok=True)
    return p


def goal_bodies(meta: dict, objects: list[str]) -> list[str]:
    out = []
    for g in meta["goal"]:
        parts = g.split()
        if parts[0] in ("in", "on") and len(parts) >= 2 and parts[1] in objects:
            out.append(parts[1])
    return out


def rest_heights(z: np.ndarray, touch: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """z, touch: (T, K). Returns z_rest (K,), t_set (K,), early_touch flag (K,)."""
    T, K = z.shape
    z_rest = np.zeros(K)
    t_set = np.zeros(K, int)
    early = np.zeros(K, bool)
    for k in range(K):
        tt = np.flatnonzero(touch[:, k])
        t_first = int(tt[0]) if len(tt) else T
        lo, hi = REST_WIN[0], min(REST_WIN[1], t_first, T)
        if hi - lo >= 3:
            z_rest[k] = np.median(z[lo:hi, k])
        else:
            early[k] = True
            z_rest[k] = np.median(z[:max(t_first, 1), k])
        ok = np.flatnonzero(np.abs(z[:, k] - z_rest[k]) <= SETTLE_TOL)
        t_set[k] = int(ok[0]) if len(ok) else T
    return z_rest, t_set, early


def episode_labels(e: dict) -> dict:
    """Labels of every policy call of one episode (all n_calls calls, not only the rendered ones).
    e: an entry of comp.render.l10_episodes()."""
    with np.load(e["path"], allow_pickle=False) as z:
        objs = [str(o) for o in z["objects"]]
        pos = z["obj_pos_f32"].astype(np.float64)
        touch = z["touch"]
        call_t = z["call_t"].astype(int)
        call_state = z["call_state"].astype(np.float32)
        meta = json.loads(str(z["meta_json"]))
    T, K = pos.shape[:2]
    zz = pos[:, :, 2]
    z_rest, t_set, early = rest_heights(zz, touch)
    steps = np.arange(T)
    dz = zz - z_rest[None]
    lifted_k = (dz >= LIFT_M) & (steps[:, None] >= t_set[None])                       # (T, K)
    goal = goal_bodies(meta, objs)
    gmask = np.array([o in goal for o in objs])
    # touch within one step of t
    tpad = np.pad(touch, ((1, 1), (0, 0)))
    touch_near = tpad[:-2] | tpad[1:-1] | tpad[2:]
    step_any = lifted_k.any(1)
    step_goal = (lifted_k & gmask[None]).any(1)
    step_inhand = (lifted_k & touch_near).any(1)
    n = len(call_t)
    s = np.maximum(call_t - 1, 0)
    dzc = np.where(steps[s][:, None] >= t_set[None], dz[s], -np.inf)                   # (n, K)
    kmax = dzc.argmax(1)
    return dict(
        key=e["key"], n=n, obs_step=s, step_any=step_any, step_goal=step_goal, step_inhand=step_inhand,
        lifted=step_any[s], lifted_goal=step_goal[s], lifted_inhand=step_inhand[s],
        dz_max=dzc.max(1), obj_max=np.array(objs)[kmax], call_state=call_state,
        objects=objs, goal=goal, z_rest=z_rest, t_set=t_set, early_touch=early,
        ever_lifted=lifted_k.any(0), n_lifted_steps=lifted_k.sum(0), T=T)


def load_features(stem: str, tag: str = FEAT_TAG) -> np.ndarray:
    with np.load(work() / "feats" / tag / f"{stem}.npz", allow_pickle=False) as z:
        return np.concatenate([z[c] for c in CAMS], 1)                                # (n, 3072) float16


# ------------------------------------------------------------------------------------------------------------------
# AUROC with scene-level bootstrap weights
def _tie_groups(score: np.ndarray):
    order = np.argsort(score, kind="mergesort")
    ss = score[order]
    starts = np.r_[0, np.flatnonzero(np.diff(ss) != 0) + 1]
    return order, starts


def weighted_auc(score: np.ndarray, y: np.ndarray, W: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mann-Whitney AUROC with row weights. score, y: (N,); W: (B, N) row weights (multiplicities).
    Returns (numerator, denominator), each (B,): numerator = weighted count of concordant (pos > neg) pairs + 0.5 x
    ties, denominator = Wpos x Wneg. AUROC = num / den."""
    order, starts = _tie_groups(np.asarray(score, float))
    yo = np.asarray(y, bool)[order]
    Wo = W[:, order]
    pos = np.add.reduceat(Wo * yo, starts, axis=1)                                     # (B, G)
    neg = np.add.reduceat(Wo * ~yo, starts, axis=1)
    neg_below = np.cumsum(neg, 1) - neg
    num = (pos * (neg_below + 0.5 * neg)).sum(1)
    den = pos.sum(1) * neg.sum(1)
    return num, den


def auc_point(score, y) -> float:
    n, d = weighted_auc(score, y, np.ones((1, len(y))))
    return float(n[0] / d[0])


def boot_auc(score, y, row_w_fn, B: int, chunk: int = 200, strata=None) -> tuple[float, np.ndarray]:
    """Point AUROC and its bootstrap distribution. row_w_fn(b0, b1) -> (b1-b0, N) row weights.
    With strata (N,) the AUROC is computed within each stratum and pooled with weights = number of (pos, neg) pairs in
    the stratum (i.e. the pair-weighted mean of the per-stratum AUROCs); strata without both classes drop out."""
    score = np.asarray(score, float)
    y = np.asarray(y, bool)
    if strata is None:
        groups = [np.arange(len(y))]
    else:
        st = np.asarray(strata)
        groups = [np.flatnonzero(st == u) for u in np.unique(st)]
        groups = [g for g in groups if 0 < y[g].sum() < len(g)]
    num = den = 0.0
    for g in groups:
        a, b = weighted_auc(score[g], y[g], np.ones((1, len(g))))
        num, den = num + a[0], den + b[0]
    point = num / den
    out = []
    for b0 in range(0, B, chunk):
        Wr = row_w_fn(b0, min(B, b0 + chunk))
        nn = np.zeros(Wr.shape[0])
        dd = np.zeros(Wr.shape[0])
        for g in groups:
            a, b = weighted_auc(score[g], y[g], Wr[:, g])
            nn += a
            dd += b
        with np.errstate(invalid="ignore", divide="ignore"):
            out.append(nn / dd)
    return float(point), (np.concatenate(out) if out else np.zeros(0))
