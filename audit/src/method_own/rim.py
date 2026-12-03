"""[exp-E3] Rehearsal-informed monitoring (RIM; rounds/08/REPORT.md §1). PRIVILEGED: needs a simulator copy of the
scene of known accuracy (the twin error).

Inputs per evaluated episode: the task, the rehearsal result (k failures of m rehearsal rollouts in the twin), the
per-call evidence e_t of the monitor.
  task prior      p_g = (f_g + 1) / (n_g + 2) over the fit episodes of task g (no fit episode of the task: pooled
                  fit rate)
  scene prior     r = (k + kappa p_g) / (m + kappa): the Beta(kappa p_g, kappa (1 - p_g)) posterior mean of the scene's
                  failure probability = the failure fraction of the rehearsals, Beta-smoothed and shrunk towards the
                  task's rate; kappa (one per twin error and m) chosen on the fit episodes from KAPPAS by the mean
                  Bernoulli log-likelihood of their outcomes (r of a fit episode uses only its own rehearsals)
  composed score  s_t = logit(p_g) + a logit(r) + b e_t + c; (a, b, c) by logistic regression on the fit episodes'
                  calls (label = outcome, weight 1 / n_calls per call, offset logit(p_g)); e_t of the fit episodes
                  must be out-of-sample for a learned monitor (cross-fitted by the caller)
  prior only      s_0 = logit(p_g) + a logit(r) + c (before the first action)
A scene prior from another source (e.g. the pre-execution predictor of Paper B) replaces r directly (kappa unused).
"""
from __future__ import annotations

import math

import numpy as np

KAPPAS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0)
EPS = 1e-4


def logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


class RIM:
    def __init__(self, kappas=KAPPAS):
        self.kappas = kappas

    def task_prior(self, fit):
        n, f = {}, {}
        for e in fit:
            n[e["task"]] = n.get(e["task"], 0) + 1
            f[e["task"]] = f.get(e["task"], 0) + e["label"]
        self.p = {t: (f[t] + 1) / (n[t] + 2) for t in n}
        self.glob = sum(f.values()) / max(sum(n.values()), 1)

    def pg(self, e):
        return self.p.get(e["task"], self.glob)

    def r(self, e, reh, kappa=None):
        """reh: {uid: (k, m)} rehearsal counts, or {uid: p} a direct scene prior (float)."""
        x = reh[e["uid"]]
        if not isinstance(x, tuple):
            return float(x)
        k, m = x
        kp = self.kappa if kappa is None else kappa
        return (k + kp * self.pg(e)) / (m + kp)

    def fit(self, fit, reh, evid):
        """fit: labelled episodes; reh: rehearsal counts or direct prior; evid: {uid: per-call evidence}."""
        self.task_prior(fit)
        y = np.array([e["label"] for e in fit], float)
        if isinstance(reh[fit[0]["uid"]], tuple):
            ll = {}
            for kp in self.kappas:
                r = np.clip([self.r(e, reh, kp) for e in fit], EPS, 1 - EPS)
                ll[kp] = float(np.mean(y * np.log(r) + (1 - y) * np.log(1 - r)))
            self.kappa = max(ll, key=lambda k: (ll[k], -k))
            self.kappa_ll = ll
        else:
            self.kappa, self.kappa_ll = None, None
        lr = np.concatenate([np.full(e["n_calls"], logit(self.r(e, reh))) for e in fit])
        ev = np.concatenate([np.asarray(evid[e["uid"]], float) for e in fit])
        off = np.concatenate([np.full(e["n_calls"], logit(self.pg(e))) for e in fit])
        yy = np.concatenate([np.full(e["n_calls"], e["label"], float) for e in fit])
        w = np.concatenate([np.full(e["n_calls"], 1.0 / e["n_calls"]) for e in fit])
        self.ev_sd = float(np.std(ev)) or 1.0
        X = np.column_stack([lr, ev / self.ev_sd])
        # logistic with an offset: sklearn has none -> Newton on (a, b, c) with the offset (tiny L2 for stability)
        th = np.zeros(3)
        Xa = np.column_stack([X, np.ones(len(X))])
        for _ in range(100):
            z = off + Xa @ th
            pz = 1 / (1 + np.exp(-z))
            g = Xa.T @ (w * (yy - pz)) - 1e-6 * th
            H = (Xa * (w * pz * (1 - pz))[:, None]).T @ Xa + 1e-6 * np.eye(3)
            step = np.linalg.solve(H, g)
            th += step
            if np.max(np.abs(step)) < 1e-9:
                break
        self.a, self.b, self.c = float(th[0]), float(th[1]) / self.ev_sd, float(th[2])
        return self

    def score(self, e, reh, evid_e):
        return logit(self.pg(e)) + self.a * logit(self.r(e, reh)) + self.b * np.asarray(evid_e, float) + self.c

    def prior_only(self, e, reh):
        return np.full(e["n_calls"], float(logit(self.pg(e)) + self.a * logit(self.r(e, reh)) + self.c))

    def config(self):
        return dict(kappa=self.kappa, kappa_loglik=self.kappa_ll, a=self.a, b=self.b, c=self.c,
                    task_prior=self.p, pooled_rate=self.glob)

    @classmethod
    def from_config(cls, cfg):
        o = cls()
        o.kappa, o.kappa_ll = cfg["kappa"], cfg.get("kappa_loglik")
        o.a, o.b, o.c = cfg["a"], cfg["b"], cfg["c"]
        o.p, o.glob = cfg["task_prior"], cfg["pooled_rate"]
        return o
