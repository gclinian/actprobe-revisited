"""RQ3 monitors (pre-registration 5.3).

MonitorLSTM, exactly as pre-registered: every modality slot is standardised with training statistics (stored as
buffers, so a saved state dict carries them) and projected by its own linear layer to 64 dimensions with dropout 0.1
(no non-linearity); the projections are concatenated with the shared inputs (task one-hot 10, call index / 50);
one LSTM layer, hidden size 256; a linear layer and a sigmoid give one score per call. forward() returns LOGITS;
apply torch.sigmoid for the score.

SummaryLR, the second probe type: per slot the summary [mean, last, range] over calls 0..c-1 (comp.rq3_data
.summary_features) is standardised and reduced by PCA (whitened, at most PCA_K components), both fitted on the
training scenes only; the concatenation plus the task one-hot goes into an L2 logistic regression whose strength is
chosen on the validation scenes (lowest validation log loss) from LR_C_GRID.
"""
from __future__ import annotations

import numpy as np
import torch
from torch import nn

PROJ = 64
HIDDEN = 256
DROPOUT = 0.1
N_SHARED_LSTM = 11          # task one-hot (10) + call index / 50
PCA_K = 32
LR_C_GRID = (1e-3, 1e-2, 1e-1, 1.0, 10.0)
STD_FLOOR = 1e-6


class MonitorLSTM(nn.Module):
    def __init__(self, dims: dict, n_tasks: int = 10, proj: int = PROJ, hidden: int = HIDDEN, dropout: float = DROPOUT):
        super().__init__()
        self.slots = list(dims)
        self.dims = dict(dims)
        self.n_tasks = n_tasks
        self.proj = nn.ModuleDict({s: nn.Linear(d, proj) for s, d in dims.items()})
        self.drop = nn.Dropout(dropout)
        for s, d in dims.items():
            self.register_buffer(f"mu_{s}", torch.zeros(d))
            self.register_buffer(f"sd_{s}", torch.ones(d))
        self.lstm = nn.LSTM(proj * len(dims) + n_tasks + 1, hidden, num_layers=1, batch_first=True)
        self.head = nn.Linear(hidden, 1)

    def set_stats(self, stats: dict) -> None:
        for s, (mu, sd) in stats.items():
            getattr(self, f"mu_{s}").copy_(torch.as_tensor(mu, dtype=torch.float32))
            getattr(self, f"sd_{s}").copy_(torch.as_tensor(np.maximum(sd, STD_FLOOR), dtype=torch.float32))

    def embed(self, x: dict, shared: torch.Tensor) -> torch.Tensor:
        z = [self.drop(self.proj[s]((x[s].float() - getattr(self, f"mu_{s}")) / getattr(self, f"sd_{s}")))
             for s in self.slots]
        return torch.cat(z + [shared], dim=-1)

    def forward(self, x: dict, shared: torch.Tensor, state=None, return_state: bool = False):
        h, st = self.lstm(self.embed(x, shared), state)
        out = self.head(h).squeeze(-1)
        return (out, st) if return_state else out


def n_params(model: nn.Module) -> int:
    return int(sum(p.numel() for p in model.parameters()))


def arch_signature(model: MonitorLSTM) -> list:
    return [(k, tuple(v.shape)) for k, v in model.state_dict().items()]


def assert_m6_m7_identical(n_tasks: int = 10) -> dict:
    """M6 and M7 must have identical architecture, input dimensions and parameter count (pre-registration 5.2)."""
    from comp.rq3_data import slot_dims
    d6, d7 = slot_dims("M6"), slot_dims("M7")
    assert d6 == d7, (d6, d7)
    m6, m7 = MonitorLSTM(d6, n_tasks), MonitorLSTM(d7, n_tasks)
    assert arch_signature(m6) == arch_signature(m7)
    assert n_params(m6) == n_params(m7)
    return dict(dims=d6, n_params=n_params(m6))


# ----------------------------------------------------------------------------------------------------------------
class SummaryLR:
    """Logistic-regression probe on fixed-length summaries (fit on train rows, C chosen on val rows)."""

    def __init__(self, slots: list, n_tasks: int = 10, k: int = PCA_K, c_grid=LR_C_GRID):
        self.slots, self.n_tasks, self.k, self.c_grid = list(slots), n_tasks, k, tuple(c_grid)

    def _transform_slot(self, s, x):
        mu, sd, pca = self.pre[s]
        z = (np.asarray(x, np.float64) - mu) / sd
        return pca.transform(z)

    def design(self, feats: dict, task_id: np.ndarray) -> np.ndarray:
        cols = [self._transform_slot(s, feats[s]) for s in self.slots]
        cols.append(np.eye(self.n_tasks)[np.asarray(task_id)])
        X = np.concatenate(cols, axis=1)
        if not np.isfinite(X).all():
            raise ValueError("non-finite design matrix")
        return X

    def fit(self, feats_tr: dict, task_tr, y_tr, feats_va: dict, task_va, y_va):
        from sklearn.decomposition import PCA
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import log_loss
        assert np.isfinite(y_tr).all() and np.isfinite(y_va).all(), "fit labels must be finite (no test rows)"
        self.pre = {}
        for s in self.slots:
            x = np.asarray(feats_tr[s], np.float64)
            mu = x.mean(0)
            sd = x.std(0)
            sd = np.where(sd < STD_FLOOR, 1.0, sd)
            k = int(min(self.k, x.shape[1], x.shape[0] - 1))
            pca = PCA(n_components=k, whiten=True, svd_solver="full", random_state=0).fit((x - mu) / sd)
            self.pre[s] = (mu, sd, pca)
        Xtr, Xva = self.design(feats_tr, task_tr), self.design(feats_va, task_va)
        self.val_loss = {}
        best = None
        for C in self.c_grid:
            m = LogisticRegression(C=C, max_iter=5000).fit(Xtr, y_tr.astype(int))
            vl = float(log_loss(y_va.astype(int), m.predict_proba(Xva)[:, 1], labels=[0, 1]))
            self.val_loss[C] = vl
            if best is None or vl < best[0]:
                best = (vl, C, m)
        self.best_val_loss, self.C, self.model = best
        return self

    def predict(self, feats: dict, task_id) -> np.ndarray:
        return self.model.predict_proba(self.design(feats, task_id))[:, 1]
