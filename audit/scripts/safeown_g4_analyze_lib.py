"""within-task pair-weighted AUROC (copied from safeown_g4_analyze.py)."""
import numpy as np


def within_auc(sc, lab, task):
    """pair-weighted same-task AUROC; lab 1 = failure."""
    sc, lab, task = map(np.asarray, (sc, lab, task))
    num = 0.0; n = 0
    for t in np.unique(task):
        f = sc[(task == t) & (lab == 1)]; s = sc[(task == t) & (lab == 0)]
        if len(f) and len(s):
            d = f[:, None] - s[None, :]
            num += (d > 0).sum() + 0.5 * (d == 0).sum(); n += d.size
    return (num / n if n else float("nan")), n


