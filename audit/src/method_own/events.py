"""[exp-E3] Grasp events from PROPRIOCEPTION ALONE (deployable): executed gripper command + gripper finger joints +
end-effector position. No object pose, no contact, no predicate, no simulator state.

Recorded arrays used (per policy step t = 0..T-1, recorded after env.step(action[t])):
  action[:, 6]   executed gripper command (> 0 = close; the labeller's convention)          -- policy output
  grip[:, 0:2]   robot0_gripper_qpos (two finger joints); width w = grip[:,0] - grip[:,1]   -- robot proprioception
  eef[:, 2]      robot0_eef_pos z                                                          -- robot proprioception
Constants: the close-run, settle and lift rules are the labeller's (src/apdata/events.py: close runs = runs of
action[:,6] > 0 with gaps <= 2 closed; t_closed = first step >= start+2 at which |dw| < 5e-4, capped at
min(end, start+20); LIFT = 0.03 m) with the OBJECT height replaced by the EEF height; W_EMPTY = finger width below
which the gripper is closed to its limit (set from the UNLABELLED distribution of the minimum width of close runs,
see results/method_own/dry/e3_events_vs_sim.md: mode 0.05-0.25 cm = fingers closed on nothing, valley 0.25-0.35 cm,
object widths >= 0.35 cm (bowl rims) up to 7 cm).
Attempt outcomes (one per close run; causal scan over the run's steps):
  empty      the width reaches the finger limit (< W_EMPTY) before the fingers settled on anything ('closed on
             nothing'; also a close command issued while the fingers are still at the limit)   known then   FAILED
  slip       settled on something (|dw| < 5e-4 after a drop >= W_DROP), then the width reaches the limit before the
             eef rose LIFT ('lost object' before the lift)                                       known then   FAILED
  unlifted   settled on something, the run ends (open command) before the eef rose LIFT          known at end+1  (counted separately)
  lifted     settled on something and eef z - z(settle) > LIFT while the width stays above the limit  SUCCESS
  open_end   settled, not lifted, still closed at the last step                         (not an outcome)
  aborted    the run ends while the fingers are still closing                           (not an outcome)
  blip       the width never fell W_DROP below its value at the run start (command blip; not an attempt)
  lost       (extra event) after 'lifted', w < W_EMPTY while still commanded closed  known then   ('lost object')
An event is available to policy call k only if its known-step <= 10 k - 1 (call k observes the state after step
10 k - 1).
"""
from __future__ import annotations

import numpy as np

GAP_CMD = 2
SETTLE_DW = 5e-4
SETTLE_MAX = 20
LIFT = 0.03
W_EMPTY = 0.003          # finger limit: valley of the unlabelled minimum-width histogram (0.25-0.35 cm; dry-run report)
W_DROP = 0.005           # a close run whose width never drops by W_DROP below its start width is a 'blip' (no attempt)
REPLAN = 10
FAILED = ("empty", "slip")   # main definition (dry-run comparison: adding "unlifted" costs episode precision 92 -> 73)
NONE = 99.0              # "never" value of the time-since features (calls)


def _runs(mask):
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.flatnonzero(d == 1).tolist(), (np.flatnonzero(d == -1) - 1).tolist()))


def _close_gaps(mask, gap):
    m = np.asarray(mask, bool).copy()
    idx = np.flatnonzero(m)
    if len(idx) > 1:
        for a, b in zip(idx[:-1], idx[1:]):
            if 1 < b - a <= gap + 1:
                m[a:b] = True
    return m


def attempts(action, grip, eef, w_empty=W_EMPTY, w_drop=W_DROP, lift=LIFT):
    """List of attempt dicts (t start, t_end, t_closed, w_closed, outcome, t_known, t_lift, t_lost); causal scan:
    every decision at step t uses steps <= t only."""
    T = len(action)
    cmd = np.asarray(action, np.float32)[:, 6] > 0
    w = np.asarray(grip, np.float32)[:, 0] - np.asarray(grip, np.float32)[:, 1]
    dw = np.abs(np.diff(w, prepend=w[0]))
    z = np.asarray(eef, np.float32)[:, 2]
    out = []
    for (a, b) in _runs(_close_gaps(cmd, GAP_CMD)):
        d = dict(t=int(a), t_end=int(b), t_closed=None, w_closed=None, w_min=float(w[a:b + 1].min()), outcome=None,
                 t_known=None, t_lost=None, t_lift=None)
        if w[a] < w_empty:                                   # re-close with the fingers still at their limit
            d.update(outcome="empty", t_known=int(a), t_closed=int(a), w_closed=float(w[a]))
            out.append(d)
            continue
        tc = None
        for t in range(a, b + 1):
            if w[t] < w_empty:
                if d["t_lift"] is not None:
                    d["t_lost"] = int(t)
                elif tc is not None:
                    d.update(outcome="slip", t_known=int(t))
                else:
                    d.update(outcome="empty", t_known=int(t), t_closed=int(t), w_closed=float(w[t]))
                break
            if tc is None and t >= a + 2 and dw[t] < SETTLE_DW and w[a] - w[t] >= w_drop:
                tc = t                                         # fingers settled on something
                d.update(t_closed=int(t), w_closed=float(w[t]))
            if tc is not None and d["t_lift"] is None and z[t] - z[tc] > lift:
                d.update(outcome="lifted", t_known=int(t), t_lift=int(t))
        if d["outcome"] is None:
            if w[a] - d["w_min"] < w_drop:
                d.update(outcome="blip", t_known=int(b + 1) if b < T - 1 else None)
            elif tc is None:
                d.update(outcome="aborted", t_known=int(b + 1) if b < T - 1 else None)
            elif b >= T - 1:
                d.update(outcome="open_end")
            else:
                d.update(outcome="unlifted", t_known=int(b + 1))
        out.append(d)
    return out


EV_FEATS = ["ev_n_att", "ev_n_fail", "ev_n_empty", "ev_n_slip", "ev_n_unlifted", "ev_n_lifted", "ev_n_lost",
            "ev_since_att", "ev_since_fail", "ev_since_lift", "ev_any_fail", "ev_recovered", "ev_holding",
            "ev_hold_steps", "ev_hold_total", "ev_lifted_now", "ev_closed_empty_now", "ev_cmd_closed"]


def call_features(att, action, grip, eef, n_calls, w_empty=W_EMPTY):
    """(n_calls, len(EV_FEATS)) float64; row k uses only steps <= 10 k - 1 (row 0: nothing has happened)."""
    T = len(action)
    cmd = np.asarray(action, np.float32)[:, 6] > 0
    w = np.asarray(grip, np.float32)[:, 0] - np.asarray(grip, np.float32)[:, 1]
    F = np.zeros((n_calls, len(EV_FEATS)))
    # step-level holding state (needs only steps <= t): inside a close run, past t_closed, width >= w_empty
    hold = np.zeros(T, bool)
    lifted = np.zeros(T, bool)
    for d in att:
        if d["outcome"] in ("blip", "empty", "aborted") or d["t_closed"] is None:
            continue
        tc, b = d["t_closed"], d["t_end"]
        for t in range(tc, b + 1):
            if w[t] < w_empty:
                break
            hold[t] = True
            if d["t_lift"] is not None and t >= d["t_lift"]:
                lifted[t] = True
    hold_cum = np.cumsum(hold)
    for k in range(n_calls):
        s = REPLAN * k - 1                       # last observed step
        if s < 0:
            F[k, EV_FEATS.index("ev_since_att")] = NONE
            F[k, EV_FEATS.index("ev_since_fail")] = NONE
            F[k, EV_FEATS.index("ev_since_lift")] = NONE
            continue
        started = [d for d in att if d["t"] <= s and d["outcome"] != "blip"]
        known = [d for d in att if d["t_known"] is not None and d["t_known"] <= s]
        fails = [d for d in known if d["outcome"] in FAILED]
        lifts = [d for d in known if d["outcome"] == "lifted"]
        lost = [d for d in att if d["t_lost"] is not None and d["t_lost"] <= s]
        v = dict(ev_n_att=len(started), ev_n_fail=len(fails), ev_n_empty=sum(d["outcome"] == "empty" for d in fails),
                 ev_n_slip=sum(d["outcome"] == "slip" for d in fails),
                 ev_n_unlifted=sum(d["outcome"] == "unlifted" for d in fails), ev_n_lifted=len(lifts),
                 ev_n_lost=len(lost),
                 ev_since_att=(s - max(d["t"] for d in started)) / REPLAN if started else NONE,
                 ev_since_fail=(s - max(d["t_known"] for d in fails)) / REPLAN if fails else NONE,
                 ev_since_lift=(s - max(d["t_known"] for d in lifts)) / REPLAN if lifts else NONE,
                 ev_any_fail=float(bool(fails)),
                 ev_recovered=float(bool(fails) and bool(lifts) and max(d["t_known"] for d in lifts)
                                    > max(d["t_known"] for d in fails)),
                 ev_holding=float(hold[s]),
                 ev_hold_steps=float(_trailing(hold, s)), ev_hold_total=float(hold_cum[s]),
                 ev_lifted_now=float(lifted[s]), ev_closed_empty_now=float(cmd[s] and w[s] < w_empty),
                 ev_cmd_closed=float(cmd[s]))
        F[k] = [v[n] for n in EV_FEATS]
    return F


def _trailing(mask, s):
    n = 0
    while s - n >= 0 and mask[s - n]:
        n += 1
    return n
