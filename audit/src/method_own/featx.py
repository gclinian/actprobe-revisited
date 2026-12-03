"""[exp-E3] Per-call feature matrices for the learned variants (deployable unless the group is flagged PRIVILEGED).
Every row k uses only what exists at policy call k: chunks of calls <= k, executed actions of calls <= k (the chunk
being started), proprioception of steps <= 10 k - 1, events known by step 10 k - 1, hidden states of calls <= k.

Groups (columns):
  stac     log1p STAC-Single (cumulative TCE), TCE, running max TCE, mean TCE of the last 3 calls, ACM, exec jerk,
           exec jump and its cumulative sum, instruction gap
  disp     sample variance (all steps / executed steps / gripper dim), mean pairwise distance of the 5 samples,
           energy distance of consecutive sample sets (per call and cumulative), cumulative / running-max dispersion,
           dispersion change against the mean of the previous 3 calls, log ratio to the first call's dispersion
  prop     finger width, eef speed, eef z rise since call 0, eef z, gripper command (current chunk / previous
           steps), cumulative path length, calls since the eef was last moving (speed > 1e-3 m / step)
  ev       proprioceptive grasp events (src/method_own/events.py EV_FEATS)
  time     k / step limit
  hs       hidden state: PCA components (fitted on the fit part only, outside this module), ||h_k - h_{k-1}||,
           cos(h_k, h_{k-1}), cumulative ||dh||, ||h_k - h_0||
  priv_ev  PRIVILEGED: simulator-state events known by step 10 k - 1 (labeller-v3 failed attempts all / artefact
           removed, count and calls since the first; first slip, drop, wrong object, wrong fixture: flags and calls since)
"""
from __future__ import annotations

import numpy as np

from . import events as EVP
from . import store as ST

NONE = EVP.NONE


def _rmax(x):
    return np.maximum.accumulate(x)


def _last3(x):
    c = np.cumsum(np.concatenate([[0.0], x]))
    k = np.arange(1, len(x) + 1)
    lo = np.maximum(0, k - 3)
    return (c[k] - c[lo]) / (k - lo)


def stac(e):
    return np.cumsum(e["tce"])


def g_stac(e):
    t = e["tce"]
    ej = e["exec_jump"]
    return np.stack([np.log1p(stac(e)), t, _rmax(t), _last3(t), e["acm"], e["exec_jerk"], ej, np.cumsum(ej),
                     e["instr_gap"]], 1)


def g_disp(e):
    d = e["disp_pair"]
    prev = np.concatenate([[d[0]], _last3(d)[:-1]])
    return np.stack([e["samp_var"], e["samp_var_exec"], e["samp_var_dim"][:, 6], d, e["stac_energy"],
                     np.cumsum(e["stac_energy"]), np.cumsum(d), _rmax(d), d - prev,
                     np.log((d + 1e-6) / (d[0] + 1e-6))], 1)


def g_prop(e):
    sp = e["eef_speed"]
    moving = sp > 1e-3
    since = np.zeros(len(sp))
    for k in range(1, len(sp)):
        since[k] = 0 if moving[k] else since[k - 1] + 1
    return np.stack([e["width"], sp, e["eef_dz"], e["state"][:, 2], e["grip_cmd_now"], e["grip_cmd_prev"],
                     np.cumsum(sp), since], 1)


def g_ev(e):
    return np.asarray(e["ev"], float)


def g_time(e):
    return (np.arange(e["n_calls"]) / e["limit_calls"])[:, None]


EV_MONO = {"ev_n_att": 0, "ev_n_fail": 1, "ev_n_empty": 1, "ev_n_slip": 1, "ev_n_unlifted": 0, "ev_n_lifted": 0,
           "ev_n_lost": 1, "ev_since_att": 0, "ev_since_fail": 0, "ev_since_lift": 0, "ev_any_fail": 1,
           "ev_recovered": 0, "ev_holding": 0, "ev_hold_steps": 0, "ev_hold_total": 0, "ev_lifted_now": 0,
           "ev_closed_empty_now": 0, "ev_cmd_closed": 0}


def hs_dyn(e, H):
    """H: (K, 2880) hidden states of the episode."""
    d = np.zeros(len(H))
    cs = np.ones(len(H))
    if len(H) > 1:
        dh = H[1:] - H[:-1]
        d[1:] = np.linalg.norm(dh, axis=1)
        n = np.linalg.norm(H, axis=1) + 1e-9
        cs[1:] = (H[1:] * H[:-1]).sum(1) / (n[1:] * n[:-1])
    return np.stack([d, cs, np.cumsum(d), np.linalg.norm(H - H[:1], axis=1)], 1)


PRIV_NAMES = ["pv_n_fa", "pv_n_fa_p", "pv_since_fa", "pv_any_fa", "pv_slip", "pv_since_slip", "pv_drop",
              "pv_since_drop", "pv_wrong_obj", "pv_since_wrong_obj", "pv_wrong_fix", "pv_any_anom", "pv_since_anom"]


def g_priv(e):
    """PRIVILEGED simulator-state events (store.privileged: anomalies only, no outcome field is used)."""
    a = ST.privileged(e["uid"])["anomalies"]
    K = e["n_calls"]
    F = np.zeros((K, len(PRIV_NAMES)))
    fa = sorted(tc for tc, _ in a["fa"])
    fap = sorted(tc for tc, _ in a["fa_p"])
    for k in range(K):
        s = 10 * k - 1
        nf = sum(t <= s for t in fa)
        nfp = sum(t <= s for t in fap)

        def since(t):
            return (s - t) / 10 if (t is not None and t <= s) else NONE

        def flag(t):
            return float(t is not None and t <= s)
        anom = [t for t in (a["t_slip"], a["t_drop"], a["t_wrong_obj"], a["t_wrong_fix"], fa[0] if fa else None)
                if t is not None]
        ta = min(anom) if anom else None
        F[k] = [nf, nfp, since(fa[0]) if fa else NONE, float(nf > 0), flag(a["t_slip"]), since(a["t_slip"]),
                flag(a["t_drop"]), since(a["t_drop"]), flag(a["t_wrong_obj"]), since(a["t_wrong_obj"]),
                flag(a["t_wrong_fix"]), flag(ta), since(ta)]
    return F


GROUPS = dict(stac=g_stac, disp=g_disp, prop=g_prop, ev=g_ev, time=g_time, priv_ev=g_priv)
NAMES = dict(stac=["log1p_stac", "tce", "tce_rmax", "tce_last3", "acm", "exec_jerk", "exec_jump", "exec_jump_cum",
                   "instr_gap"],
             disp=["samp_var", "samp_var_exec", "samp_var_grip", "disp_pair", "stac_energy_k", "stac_energy_cum",
                   "disp_cum", "disp_rmax", "disp_change", "disp_logratio0"],
             prop=["width", "eef_speed", "eef_dz", "eef_z", "grip_cmd_now", "grip_cmd_prev", "path_cum",
                   "calls_since_moving"],
             ev=list(EVP.EV_FEATS), time=["t_frac"], priv_ev=PRIV_NAMES)


def matrix(e, groups):
    return np.concatenate([GROUPS[g](e) for g in groups], 1)


def names(groups):
    return [n for g in groups for n in NAMES[g]]
