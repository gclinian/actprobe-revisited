"""Episode labels and per-call detector scores computed offline from rollout logs."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

LIFT_M = 0.03  # object lifted >3 cm above its initial height counts as "grasped/lifted"
REPLAN = 5


def load_episodes(dirs):
    recs = []
    for d in dirs:
        d = Path(d)
        if not (d / "episodes.jsonl").exists():
            continue
        for line in open(d / "episodes.jsonl"):
            r = json.loads(line)
            if r.get("error"):
                continue
            r["path"] = str(d / r["file"])
            recs.append(r)
    # de-duplicate by key (keep last)
    return list({r["key"]: r for r in recs}.values())


def episode_objects(rec, z):
    """Object roles used by label_episode (and vlafd.reach_target): (objects, req_subj, dest, others) where `others` are
    the indices of the movable, non-requested, non-destination objects."""
    cands = rec["candidates"]
    objects = [str(o) for o in z["objects"]]
    req_subj = cands[0]["subject"]
    # destinations / containers mentioned in requested goal (touching them is not "wrong object")
    dest = set()
    for p in cands[0]["goal"]:
        for tok in p.split()[2:]:
            for o in objects:
                if tok.startswith(o) or o.startswith(tok.split("_contain")[0]):
                    dest.add(o)
    others = [k for k, o in enumerate(objects) if o != req_subj and o not in dest]
    return objects, req_subj, dest, others


def label_episode(rec, z):
    """Outcome label + event times (env steps after the 10 settle steps)."""
    cands = rec["candidates"]
    cond = z["cond"]
    touch = z["touch"]
    grasp = z["touch_l"] & z["touch_r"]
    pos = z["obj_pos"].astype(np.float32)
    lifted = (pos[:, :, 2] - pos[:1, :, 2]) > LIFT_M  # (T, n_obj)
    objects, req_subj, dest, others = episode_objects(rec, z)
    alt_subj = {c["subject"] for c in cands[1:]} - {req_subj}
    alt_idx = [k for k, o in enumerate(objects) if o in alt_subj]

    def first(mask):
        idx = np.flatnonzero(mask)
        return int(idx[0]) if len(idx) else None

    success = bool(cond[:, 0].any())
    alt_goal = bool(cond[:, 1:].any()) if cond.shape[1] > 1 else False
    wrong_engage = (grasp[:, others] | (lifted[:, others] & touch[:, others])).any(1) if others else np.zeros(len(cond), bool)
    wrong_touch = touch[:, others].any(1) if others else np.zeros(len(cond), bool)
    alt_touch = touch[:, alt_idx].any(1) if alt_idx else np.zeros(len(cond), bool)
    k_req = objects.index(req_subj) if req_subj in objects else None
    req_touch = touch[:, k_req] if k_req is not None else np.zeros(len(cond), bool)
    t_wrong_touch = first(wrong_touch)
    t_wrong_engage = first(wrong_engage)
    t_req_touch = first(req_touch)
    if success:
        label = "success"
    elif alt_goal or wrong_engage.any():
        label = "wrong_task"
    else:
        label = "other_fail"
    # first object engaged (grasped / lifted)
    eng = grasp | (lifted & touch)
    t_eng = first(eng.any(1))
    first_obj = objects[int(np.flatnonzero(eng[t_eng])[0])] if t_eng is not None else None
    # grounding target (round 2): which object is engaged first, the requested subject or a non-requested,
    # non-destination object (`others`). Same `eng` definition as above. A tie (same step) counts as "req".
    t_req_engage = first(eng[:, k_req]) if k_req is not None else None
    if t_wrong_engage is not None and (t_req_engage is None or t_wrong_engage < t_req_engage):
        ground = "wrong"
    elif t_req_engage is not None:
        ground = "req"
    else:
        ground = "none"
    return dict(label=label, success=success, alt_goal=alt_goal, t_wrong_touch=t_wrong_touch,
                t_wrong_engage=t_wrong_engage, t_req_touch=t_req_touch, T=len(cond),
                first_engaged=first_obj, first_engaged_is_req=(first_obj == req_subj) if first_obj else None,
                touched_req=bool(req_touch.any()), touched_alt=bool(alt_touch.any()),
                t_req_engage=t_req_engage, ground=ground, req_subj_in_scene=k_req is not None)


def chunk_dist(a, b, H=50, dims=slice(0, 7)):
    """Mean over the first H steps of L2 distance over action dims (normalized action space)."""
    return np.linalg.norm(a[..., :H, dims].astype(np.float32) - b[..., :H, dims].astype(np.float32), axis=-1).mean(-1)


def call_scores(z, H=50):
    """Per-call raw quantities. Higher-is-more-anomalous conventions are applied later."""
    C = z["chunks"].astype(np.float32)  # (K, B, 50, 7)
    ns = int(z["n_shared"])
    K, B = C.shape[:2]
    r, e = C[:, 0], C[:, 1]
    alts = C[:, 2:ns]
    samp = np.concatenate([C[:, :1], C[:, ns:]], 1)  # requested-instruction samples incl. eps0
    out = {}
    out["d_req_empty"] = chunk_dist(r, e, H)
    if alts.shape[1] > 0:
        d_ra = np.stack([chunk_dist(r, alts[:, j], H) for j in range(alts.shape[1])], 1)
        d_ea = np.stack([chunk_dist(e, alts[:, j], H) for j in range(alts.shape[1])], 1)
        out["d_req_alt_min"] = d_ra.min(1)
        out["d_empty_alt_min"] = d_ea.min(1)
    else:
        out["d_req_alt_min"] = np.full(K, np.nan)
        out["d_empty_alt_min"] = np.full(K, np.nan)
    # sample diversity: mean per-step total std across S+1 samples
    out["sample_std"] = samp[:, :, :H].std(1).mean(-1).mean(-1)
    # pairwise noise floor: distance between requested-instruction samples with different noise
    out["noise_floor"] = chunk_dist(samp[:, 0], samp[:, 1], H) if samp.shape[1] > 1 else np.full(K, np.nan)
    # temporal consistency of executed (row 0) chunks: overlap of consecutive predictions
    tc = np.full(K, np.nan)
    ct = np.asarray(z["call_t"])
    rp = int(np.median(np.diff(ct))) if len(ct) > 1 else REPLAN  # executed steps between calls (5 pi0.5, 10 SmolVLA)
    rp = max(1, min(rp, 49))
    for k in range(1, K):
        tc[k] = np.linalg.norm(C[k - 1, 0, rp:] - C[k, 0, : 50 - rp], axis=-1).mean()
    out["temporal_incons"] = tc
    # attention mass of the action expert on task-text tokens (row 0), mean over layers
    A = z["attn"].astype(np.float32)
    if A.ndim == 4:
        out["attn_task_req"] = A[:, 0, :, 2].mean(-1)
        out["attn_img_req"] = A[:, 0, :, :2].sum(-1).mean(-1)
        out["attn_task_minus_empty"] = A[:, 0, :, 2].mean(-1) - A[:, 1, :, 2].mean(-1)
    # distances of every shared-noise row to the empty-instruction row and to the requested row
    shared = C[:, :ns]
    out["d_rows_empty"] = np.stack([chunk_dist(shared[:, j], e, H) for j in range(ns)], 1)  # (K, ns)
    out["d_rows_req"] = np.stack([chunk_dist(shared[:, j], r, H) for j in range(ns)], 1)
    out["row_tasks"] = [str(x) for x in z["tasks"][:ns]]
    out["t"] = z["call_t"]
    return out
