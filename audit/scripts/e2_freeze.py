"""[exp-E2] Freeze the configuration of the E2 test run from the development choice (train-only;
results/method_safe/dev/e2_dev_choice.json). Writes results/method_safe/configs/e2_frozen.json.
Rows (fixed before any development number, JOURNAL.md):
  stack_shrunk       members cons, gbt, self; shrinkage target cons (= the frozen method without hidden states)
  stack_shrunk_hs    members cons, gbt, self, <HS member chosen in development>; target cons (= the frozen method)
  stack_lstm_target  VARIANT, not the frozen method: members pre_safe_lstm (target), cons, gbt, self (+ the HS member if
                     it is not SAFE-LSTM)
Each row yields 'evidence' (stack evidence) and 'composed' (sigmoid(prior + a evidence + c); prior = Beta-binomial
shrunk task rate on seen tasks, kernel prior over Qwen3 instruction embeddings on unseen tasks; (a, c) Platt-fitted on
the cross-fitted evidence of the train split).
Usage: python -B scripts/e2_freeze.py"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from method_safe import data as D, members as MB, saved as S  # noqa: E402

ch = json.load(open(D.RUN / "results/method_safe/dev/e2_dev_choice.json"))
assert not ch["partial"] and ch["choice"], ch
hs = ch["choice"]
lstm_row = ["pre_safe_lstm", "cons", "gbt", "self"] + ([] if hs == "pre_safe_lstm" else [hs])
cfg = dict(
    experiment="E2", seeds=D.SEEDS, data=str(D.DATA), test_splits=["val_seen", "val_unseen"],
    hs_choice=dict(member=hs, rule="highest mean over 6 (seed, protocol) cells of cross-fitted same-task still-running "
                   "AUROC q .25 inside SAFE's train split", dev_means=ch["hs_means"]),
    method_rows={
        "stack_shrunk": dict(members=["cons", "gbt", "self"], role="method without hidden-state member"),
        "stack_shrunk_hs": dict(members=["cons", "gbt", "self", hs], role="FROZEN METHOD (with hidden-state member)"),
        "stack_lstm_target": dict(members=lstm_row, role="VARIANT: shrinkage target SAFE-LSTM (not the frozen method)"),
    },
    stack_class="method_safe.members.StackShrunkSafe (= method.variants.v2.StackShrunk, defaults: K=3, n_pairs=30000, "
                "lams=(0,10,100,1000,10000))",
    members={m: MB.describe_member(m) for m in ["cons", "gbt", "self"] + MB.HS_CANDIDATES},
    baselines={k: str(v) for k, v in S.BASELINES.items()},
    safe_train_args=S.TRAIN_ARGS,
    metrics=dict(paper="SAFE eval_scores_roc_prc falert_early_roc_auc", run_q=[0.25, 0.5], T_g="longest rollout per task",
                 fcp=dict(alpha=0.2, calibration="val_seen successes (SAFE's / round 4's procedure)"),
                 bootstrap=dict(nb=2000, over=["rollout", "task"])),
)
out = D.RUN / "results/method_safe/configs"
out.mkdir(parents=True, exist_ok=True)
json.dump(cfg, open(out / "e2_frozen.json", "w"), indent=1, default=str)
print(json.dumps(cfg["method_rows"], indent=1))
