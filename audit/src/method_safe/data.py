"""[exp-E2] Data layer for SAFE's released pi0-FAST LIBERO-10 rollouts.

Source: data/safe/pi0fast_libero10 (round 4, scripts/safeown_reduce_pi0fast.py: SAFE loader replica over the official
archive; 500 rollouts, meta.jsonl + rollouts/rNNNN.npz). Rollout objects, task_min_step and the train / val_seen /
val_unseen split are produced by SAFE's OWN functions through scripts/safeown_safeimport.py (load_meta_rollouts,
safe_split = SAFE's data/openvla.py:split_rollouts after seed_everything(seed)), exactly as the round-4 scripts did.

What the archive allows per rollout and policy call (all deployable, i.e. known at the call):
  actions        (n, 10, 7) float32  predicted action chunk (pred_horizon 10, exec horizon = replan_steps = 5)
  state          (n, 8)     float32  policy-record key `state` = the model's (normalised) proprio input
  raw_actions    (n, <=256) + raw_actions_len = n_tokens = decode_step  generated FAST action tokens and their count
  token_metrics  (n, 4)     avg / max token entropy, max / avg token probability from the stored logits
                            (the logits themselves were not kept by the reduction; these 4 are SAFE's own metrics)
  feat_pre_logits_{mean,0.0,1.0} (n, 2048) fp16 (exact bf16 values); feat_encoded_* as bf16 bits
  task_id, task_description (instruction; prompt == description for every call), episode_success, n_calls
Not available: images (only in the deleted zip), sampled chunks (pi0-FAST is decoded once per call), raw logits.

Episode record (the src/method interface): audit_id (= str(idx), SAFE's mp4_path), task_id (= "task<k>", a string:
src/method/variants/base.FeaturePipe maps a falsy task id 0 to the pooled reference, so integer ids are not safe),
task_int (= k, SAFE's task id), label (1 = failure),
length (= n_calls), emb_key (= instruction), raw2 = [ACM, TCE] and rawall = ALL_COLS below, plus `T` (SAFE's
task_min_step) and `stac` (SAFE's compute_stac_metrics_single, float32, per call).
"""
import json
import os
import pickle
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[2]
DATA = RUN / "data/safe/pi0fast_libero10"
EMB_SRC = RUN / "results/method_safe/e2_instr_emb.pkl"   # copy of the 10 LIBERO-10 instructions (Qwen3-Embedding-0.6B, hf_doc, CPU; provenance in e2_instr_emb.json)
for p in [str(RUN / "scripts"), str(RUN / "src")]:
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
assert os.environ["CUDA_VISIBLE_DEVICES"] == "", "E2 is CPU only"

SEEDS = [0, 1, 2]
EXEC = 5
ALL_COLS = ["acm", "tce_stac", "jerk", "grip_osc", "tok_avg_ent", "tok_max_ent", "tok_max_prob", "tok_avg_prob",
            "n_tokens", "eef_z", "eef_z_vel", "eef_speed", "grip_open", "grip_open_vel"]
TCE_COL = 1


def _safeimport():
    import safeown_safeimport as SI  # noqa: E402  (SAFE's own functions, read-only third_party/SAFE)
    return SI


def _per_call(z, replan):
    """Per-call scalar quantities (ActProbe's released pi0_libero feature set, computed from the stored chunk and
    state; denoising curvature has no analogue in pi0-FAST and is replaced by the 4 token metrics + token count).
    Executed history = concat(a_s[:replan]) for s <= t (the executed part of the current chunk is known at the call)."""
    import torch
    SI = _safeimport()
    A = z["actions"].astype(np.float32)
    n = A.shape[0]
    st = SI.compute_stac_metrics_single(torch.from_numpy(A), replan).numpy().astype(np.float32)
    ex = A[:, :replan, :]                                     # (n, 5, 7)
    acm = np.sqrt((ex.astype(np.float64) ** 2).mean(axis=(1, 2)))
    hist = ex.reshape(-1, A.shape[2]).astype(np.float64)      # executed env-step actions in order
    jerk = np.zeros(n)
    osc = np.zeros(n)
    for t in range(n):
        h = hist[: (t + 1) * replan]
        if len(h) >= 3:
            j = h[-1] - 2 * h[-2] + h[-3]
            jerk[t] = np.sqrt(np.mean(j ** 2))
        g = np.sign(h[-10:, -1])
        osc[t] = float(np.sum(g[1:] != g[:-1])) if len(g) > 1 else 0.0
    tm = z["token_metrics"].astype(np.float64)
    ntok = z["n_tokens"].astype(np.float64)
    S = z["state"].astype(np.float64)
    ez = S[:, 2]
    ezv = np.r_[0.0, np.abs(np.diff(ez))]
    spd = np.r_[0.0, np.linalg.norm(np.diff(S[:, :3], axis=0), axis=1)]
    go = S[:, 6] - S[:, 7]
    gov = np.r_[0.0, np.abs(np.diff(go))]
    X = np.column_stack([acm, st.astype(np.float64), jerk, osc, tm, ntok, ez, ezv, spd, go, gov])
    assert X.shape == (n, len(ALL_COLS)) and np.isfinite(X).all()
    return X, st


@lru_cache(None)
def meta():
    return [json.loads(l) for l in open(DATA / "meta.jsonl")]


@lru_cache(None)
def safe_rollouts():
    """SAFE Rollout objects (zero 1-d hidden states, right length) with SAFE's task_min_step."""
    SI = _safeimport()
    m, rolls = SI.load_meta_rollouts(str(DATA))
    return rolls


@lru_cache(None)
def episodes():
    """{idx: episode record} for all 500 rollouts (labels included; the runner strips them before scoring)."""
    rolls = safe_rollouts()
    out = {}
    for m, r in zip(meta(), rolls):
        assert int(r.mp4_path) == m["idx"]
        z = np.load(DATA / "rollouts" / f"r{m['idx']:04d}.npz")
        X, st = _per_call(z, int(m["replan_steps"]))
        assert len(X) == m["n_calls"] == len(r.hidden_states)
        out[m["idx"]] = dict(audit_id=str(m["idx"]), idx=m["idx"], task_id=f"task{int(m['task_id'])}",
                             task_int=int(m["task_id"]),
                             label=int(1 - m["episode_success"]), length=int(m["n_calls"]),
                             emb_key=m["task_description"], T=int(r.task_min_step),
                             raw2=X[:, [0, TCE_COL]].copy(), rawall=X, stac=st)
    return out


@lru_cache(None)
def split(seed):
    """SAFE's split for one seed (SAFE's own function); lists of idx in SAFE's order."""
    SI = _safeimport()
    sp = SI.safe_split(safe_rollouts(), seed)
    return {k: [int(r.mp4_path) for r in v] for k, v in sp.items()}


@lru_cache(None)
def cohort_T_g():
    """Audit convention (scripts/cv_folds.py): T_g = longest rollout of the task over the whole set (= the step limit
    of 104 calls here, every task has failures)."""
    T = {}
    for e in episodes().values():
        T[e["task_id"]] = max(T.get(e["task_id"], 0), e["length"])
    return T


@lru_cache(None)
def embeddings():
    E = pickle.load(open(EMB_SRC, "rb"))
    keys = {e["emb_key"] for e in episodes().values()}
    missing = keys - set(E)
    assert not missing, missing
    return {k: np.asarray(E[k], np.float32) for k in keys}


_HS = {}


def hidden(idx, feat="pre_logits", pool="mean"):
    """Per-call hidden state (n, 2048) float32 as SAFE's loader builds it (pre_logits fp16-stored exact bf16 values;
    encoded from bf16 bits)."""
    key = (idx, feat, pool)
    if key not in _HS:
        z = np.load(DATA / "rollouts" / f"r{idx:04d}.npz")
        if feat == "pre_logits":
            x = z[f"feat_pre_logits_{pool}"].astype(np.float32)
        else:
            u = z[f"feat_{feat}_{pool}_bf16bits"]
            x = (u.astype(np.uint32) << 16).view(np.float32)
        _HS[key] = x
    return _HS[key]


def strip(e):
    return {k: v for k, v in e.items() if k != "label"}


class Ctx:
    """What a variant may see (src/method/variants/base.Ctx interface) for one SAFE seed and protocol.
    protocol 'seen' -> scored on val_seen (per-task standardisation, Beta-binomial task prior);
    'unseen' -> scored on val_unseen (pooled standardisation, kernel prior over instruction embeddings,
    task-disjoint inner folds). k = SAFE seed (seeds the inner randomness of the members)."""

    def __init__(self, seed, protocol, fit_ids):
        self.b = "safe_pi0fast_libero10"
        self.fold = f"{protocol}_{seed}"
        self.protocol = protocol
        self.k = seed
        self.seed = 0
        self.split = dict(fit=list(fit_ids))
        self.D = None
        self.T_g = cohort_T_g()
        self.n_feat = len(ALL_COLS)
        self.tce_all = TCE_COL
        E = episodes()
        self.step_limit = int(max(E[i]["length"] for i in fit_ids))

    def emb(self, key):
        return embeddings()[key]


def fit_eps(seed):
    E = episodes()
    return [E[i] for i in split(seed)["train"]]


def test_eps(seed, which):
    E = episodes()
    return [E[i] for i in split(seed)[which]]
