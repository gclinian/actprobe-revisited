"""[exp-M0] Variant registry: name -> (class, config, direction, one-line description).
Every hyper-parameter is fixed here (or chosen by cross-fitting inside the fit part by the class itself); nothing
is chosen on dev outcomes. The registry entry (class name + config) is what results/method/configs/<name>.json
records and what scripts/m_eval.py freezes."""
from .. import features as FT
from .learned import EvidenceModel, GRUModel, HazardModel, SelfRefEvidence
from .multi import CrossSetting, Stack
from .stats import (CUSUM, EWMA, Bands, EProcess, PageHinkley, RefKnnPrior, RefLookup, RefSTAC, RefSTACTaskNorm,
                    SelfRef)

OPS4 = ("cum", "mean", "max", "last")
R = {}


def reg(name, cls, direction, desc, **cfg):
    R[name] = dict(cls=cls, cfg=cfg, direction=direction, description=desc)


# ---------------------------------------------------------------- harness-computed references (training-free)
reg("ref_stac", RefSTAC, "ref", "STAC-Single = cumsum of the chunk error (C's stac_cumsum)")
reg("ref_lookup", RefLookup, "ref", "lookup table = Laplace-shrunk per-task fit failure rate (C's task_prior); unseen: global rate")
reg("ref_knnprior", RefKnnPrior, "ref", "kNN prior: softmax(cos/0.05)-weighted fit failure rate in instruction-embedding space (C's lang_knn)")
reg("ref_stac_tasknorm", RefSTACTaskNorm, "ref", "STAC divided by the task's median fit-success STAC (opv task-norm rule)")

# ---------------------------------------------------------------- D1: integrated statistics + low-capacity learner
reg("d1_lr2_raw", EvidenceModel, "D1", "logistic (episode-weighted pooled loss) on integrated 2 features (cum/mean/max/last/slope) + time; Platt-composed with the prior",
    which="two", std="none", learner="lr", loss="pooled")
reg("d1_lr2_tstd", EvidenceModel, "D1", "as d1_lr2_raw plus per-task time-indexed standardisation (shrunk to pooled)",
    which="two", std="both", learner="lr", loss="pooled")
reg("d1_bal2_tstd", EvidenceModel, "D1", "as d1_lr2_tstd with the task-balanced loss",
    which="two", std="both", learner="lr", loss="balanced")
reg("d1_res2_tstd", EvidenceModel, "D1", "as d1_lr2_tstd trained as a residual on the fixed prior logit (score = sigmoid(prior + e))",
    which="two", std="both", learner="lr", loss="pooled", compose="res")
reg("d1_rank2_tstd", EvidenceModel, "D1", "linear model on integrated + standardised 2 features, task-stratified at-risk ranking loss",
    which="two", std="both", learner="lr", loss="rank")
reg("d1_bal_all_tstd", EvidenceModel, "D1", "task-balanced logistic on integrated + standardised ALL released features",
    which="all", std="both", learner="lr", loss="balanced", l2=3.0)
reg("d1_rank_all_tstd", EvidenceModel, "D1", "ranking loss on integrated + standardised ALL released features",
    which="all", std="both", learner="lr", loss="rank", l2=3.0)
reg("d1_gbt_all_tstd", EvidenceModel, "D1", "gradient-boosted trees (monotone + on chunk-error integrals), task-balanced, ALL features integrated (cum/mean/max/last) + standardised",
    which="all", std="both", ops=OPS4, learner="gbt", loss="balanced", K=2, max_rows=40000)
reg("d1_gbt2_tstd", EvidenceModel, "D1", "gradient-boosted trees (monotone + on chunk-error integrals), task-balanced, 2 features integrated + standardised",
    which="two", std="both", learner="gbt", loss="balanced", K=2, max_rows=40000)
reg("d1_gru2_tstd", GRUModel, "D1", "small GRU (16) on integrated + standardised 2 features, residual on the prior, task-balanced, epoch by inner hold-out",
    which="two", std="both")

# ---------------------------------------------------------------- D2: sequential statistics
reg("d2_cusum_task", CUSUM, "D2", "CUSUM (kappa 0.5) of the chunk error standardised per task and call index against fit successes",
    ref="task", cols=("tce",))
reg("d2_cusum_pooled", CUSUM, "D2", "CUSUM of the chunk error standardised against pooled fit successes", ref="pooled", cols=("tce",))
reg("d2_cusum_tce_acm", CUSUM, "D2", "CUSUM of standardised chunk error + two-sided CUSUM of standardised action magnitude",
    ref="task", cols=("tce", "acm"))
reg("d2_ewma_task", EWMA, "D2", "EWMA (lambda 0.2) of the per-task standardised chunk error", ref="task")
reg("d2_ph_task", PageHinkley, "D2", "Page-Hinkley (delta 0.25) of the per-task standardised chunk error", ref="task")
reg("d2_eproc_task", EProcess, "D2", "betting e-process: log-wealth of bets on conformal p-values of the chunk error at the same call index",
    ref="task")

# ---------------------------------------------------------------- D3: hazard
reg("d3_cumhaz2", HazardModel, "D3", "discrete-time logistic hazard of success on integrated + standardised 2 features (+time basis); evidence = cumulative hazard of a still-running episode",
    which="two", std="both", evidence="cumhaz")
reg("d3_remfail2", HazardModel, "D3", "same hazard; evidence = log P(no success until the step limit | covariates frozen at t)",
    which="two", std="both", evidence="remfail")
reg("d3_negcumhaz2", HazardModel, "D3", "same hazard; evidence = MINUS the cumulative success hazard (added after the pi0 smoke run, dev data, showed d3_cumhaz2 ranks the wrong way: a still-running episode with high success hazard is about to succeed)",
    which="two", std="both", evidence="negcumhaz")
reg("d3_cumhaz_all", HazardModel, "D3", "hazard on integrated + standardised ALL features; cumulative hazard",
    which="all", std="both", evidence="cumhaz", l2=3.0)

# ---------------------------------------------------------------- D5: one-class bands
reg("d5_band2_nn", Bands, "D5", "functional band (fit successes) of running mean / max of the 2 features, own task shrunk to its 3 nearest tasks in instruction space; max |z|",
    which="two", ops=("mean", "max"), neighbours=True, agg="max")
reg("d5_band2_pooled", Bands, "D5", "as d5_band2_nn but shrunk to the pooled band (no instruction neighbours)",
    which="two", ops=("mean", "max"), neighbours=False, agg="max")
reg("d5_bandall_rms", Bands, "D5", "band of the running mean of ALL features, instruction neighbours, rms deviation",
    which="all", ops=("mean",), neighbours=True, agg="rms")

# ---------------------------------------------------------------- D6: across settings
reg("d6_cross_bal", CrossSetting, "D6", "one task-balanced logistic evidence model over the 5 settings' fit parts, setting-standardised integrated 2 features",
    loss="balanced")
reg("d6_cross_rank", CrossSetting, "D6", "one ranking-loss evidence model over the 5 settings' fit parts (pairs within setting and task)",
    loss="rank")

# ---------------------------------------------------------------- D7: self-referenced
reg("d7_self_tce", SelfRef, "D7", "chunk error standardised by the episode's own first 3 calls; cumulative positive deviation", kk=3)
reg("d7_self_tce_k5", SelfRef, "D7", "as d7_self_tce with the first 5 calls as reference", kk=5)
reg("d7_self_rank_all", SelfRefEvidence, "D7", "ranking-loss linear model on integrated self-referenced ALL features (first 3 calls)",
    which="all", std="none", learner="lr", loss="rank", kk=3, l2=3.0)

# ---------------------------------------------------------------- D13: stacking (registered after the D1 sub-batch)
# best D1 by the dev screen (seen-mean RUN q.25, batch 1, commit 42ae693) = d1_gbt_all_tstd; the D7 member is the
# first registered training-free D7 variant (fixed before any D7 result); d13_stack_lin uses the best LINEAR D1
# (d1_bal_all_tstd) as a cheaper alternative in case the GBT stack exceeds the budget.
reg("d13_stack_gbt", Stack, "D13", "non-negative stacking (ranking loss, cross-fitted K=3 inside fit) of STAC-Single, d1_gbt_all_tstd and d7_self_tce",
    members=("ref_stac", "d1_gbt_all_tstd", "d7_self_tce"))
reg("d13_stack_lin", Stack, "D13", "non-negative stacking of STAC-Single, d1_bal_all_tstd and d7_self_tce",
    members=("ref_stac", "d1_bal_all_tstd", "d7_self_tce"))


# ---------------------------------------------------------------- batch 2 (development protocol v2, DR-M3)
from .v2 import CrossGBT, GBTOffsetSTAC, HierPool, SelNested, StackShrunk, TemplateGBT  # noqa: E402

reg("sel_nested", SelNested, "D13", "per-unit choice among {STAC, cusum, ewma, gbt_all, gbt2, bal_all, stack_lin} by nested cross-fitted same-task AUROC; STAC unless beaten by > the member's nested SE")
reg("gbt_offset_stac", GBTOffsetSTAC, "D1", "boosted trees starting from the rank-transformed STAC-Single score as offset; strong regularisation; tree count by nested early stopping (0 allowed)")
reg("gbt_offset_stac_b", GBTOffsetSTAC, "D1", "gbt_offset_stac with max 15,000 training rows and max 120 trees (registered after gbt_offset_stac exceeded the 60-minute budget)",
    max_rows=15000, max_trees=120)
reg("stack_shrunk", StackShrunk, "D13", "non-negative stacking of STAC, d1_gbt_all_tstd, d7_self_tce with a ridge penalty towards the STAC-only weights; penalty by nested cross-fitting")
reg("hier_pool", HierPool, "D6", "per-setting logistic on integrated 2 features with empirical-Bayes shrinkage of the coefficients towards the cross-setting mean")
reg("d6_cross_gbt2", CrossGBT, "D6", "boosted trees on the setting-standardised integrated 2 features across all five settings", finetune=False)
reg("d6_cross_gbt2_ft", CrossGBT, "D6", "d6_cross_gbt2 plus a per-setting residual of 20 small trees", finetune=True)
reg("tmpl_grip", TemplateGBT, "D9", "d1_gbt_all_tstd + per-task time-indexed templates of gripper opening / eef height / vertical velocity / speed from fit successes (OpenVLA: eef height only)",
    which="all", std="both", ops=OPS4, learner="gbt", loss="balanced", K=2, max_rows=40000)


# ---------------------------------------------------------------- batch 3 (development protocol v3, DR-M4)
from .v3 import GBTOffsetExact  # noqa: E402

reg("gbt_offset_exact", GBTOffsetExact, "D1", "boosted trees from an offset that IS STAC-Single (log1p(STAC/q), slope 1): zero trees reproduces STAC exactly; trees by nested early stopping (0 allowed)")


# ---------------------------------------------------------------- batch 4: ablations of stack_shrunk (Part B)
from .v3 import StackShrunkAbl  # noqa: E402

reg("abl_full", StackShrunkAbl, "abl", "ablation copy of stack_shrunk with default options (must reproduce it)")
reg("abl_no_stac", StackShrunkAbl, "abl", "stack without STAC-Single (members d1_gbt_all_tstd, d7_self_tce; shrinkage target = d1 alone)",
    members=("d1_gbt_all_tstd", "d7_self_tce"))
reg("abl_no_gbt", StackShrunkAbl, "abl", "stack without the boosted member", members=("ref_stac", "d7_self_tce"))
reg("abl_no_d7", StackShrunkAbl, "abl", "stack without the self-referenced member", members=("ref_stac", "d1_gbt_all_tstd"))
reg("abl_lam0", StackShrunkAbl, "abl", "stack without shrinkage (lambda = 0)", lams=(0.0,))
reg("abl_laminf", StackShrunkAbl, "abl", "stack with lambda -> infinity (weights = STAC-only vector)", lams=(1e12,))
reg("abl_pooledw", StackShrunkAbl, "abl", "stack weights fitted with a pooled per-step logistic loss instead of the same-task ranking loss",
    weight_loss="pooled")
reg("abl_gbt2", StackShrunkAbl, "abl", "stack with the two-feature boosted member (d1_gbt2_tstd) instead of all features",
    members=("ref_stac", "d1_gbt2_tstd", "d7_self_tce"))
reg("abl_prior_none", StackShrunkAbl, "abl", "stack, composed score without prior", prior="none")
reg("abl_prior_raw", StackShrunkAbl, "abl", "stack, prior = per-task fit failure rate without shrinkage", prior="raw")
reg("abl_prior_kernel", StackShrunkAbl, "abl", "stack, kernel prior in instruction space also on seen tasks", prior="kernel")


def make(name, **override):
    e = R[name]
    cfg = dict(e["cfg"])
    cfg.update(override)
    v = e["cls"](**cfg)
    v.name, v.direction, v.description = name, e["direction"], e["description"]
    return v


def describe(name):
    e = R[name]
    v = make(name)
    return dict(name=name, cls=e["cls"].__name__, module=e["cls"].__module__, direction=e["direction"],
                description=e["description"], config={k: (list(x) if isinstance(x, tuple) else x)
                                                      for k, x in v.cfg.items()})
