"""[exp-E3] Screening harness for method variants on our own SmolVLA rollouts (valid GPU-1 sets only).

Modules: valid (record loader with the GPU-1 assertion), store (feature store reader with the lock guard),
events (proprioceptive event detector), folds (own-audit folds, copied), protocol (lock + inner cross-fitting),
metrics (same-task AUROC, matched pairs, scene decomposition, alarms, decision value, bootstrap), variants.
"""
