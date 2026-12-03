"""Import SAFE's own functions (third_party/SAFE, read-only) for analysis, with no-network stubs for wandb / hydra /
omegaconf / imageio / natsort and the py3.11-patched conf copy in src/safe_patched/conf.py.
Exposes: Rollout, set_task_min_step, split_rollouts_openvla, eval_scores_roc_prc, compute_stac_metrics_single,
FunctionalPredictor, ModulationType, RegressionType, seed_everything, load_meta_rollouts(data_dir)."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import dataclasses, importlib.util, json, os, re, sys, types

RUN = _AUDIT_ROOT
sys.path.insert(1, os.path.join(RUN, "third_party/SAFE"))
os.environ.setdefault("MPLBACKEND", "Agg")

if "wandb" not in sys.modules:
    w = types.ModuleType("wandb")
    w.init = lambda *a, **k: None; w.log = lambda *a, **k: None; w.finish = lambda *a, **k: None
    w.Image = lambda *a, **k: None
    w.Table = lambda *a, **k: None
    sys.modules["wandb"] = w
for name in ["hydra", "hydra.core"]:
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["hydra"].main = lambda *a, **k: (lambda f: f)
if "hydra.core.config_store" not in sys.modules:
    m = types.ModuleType("hydra.core.config_store")
    class _CS:
        @staticmethod
        def instance(): return _CS()
        def store(self, **k): pass
    m.ConfigStore = _CS; sys.modules["hydra.core.config_store"] = m
if "omegaconf" not in sys.modules:
    om = types.ModuleType("omegaconf"); om.MISSING = "???"
    om.OmegaConf = types.SimpleNamespace(to_yaml=lambda c: str(c), to_container=lambda c, resolve=True: dataclasses.asdict(c))
    om.listconfig = types.SimpleNamespace(ListConfig=list); sys.modules["omegaconf"] = om
sys.modules.setdefault("imageio", types.ModuleType("imageio"))
if "natsort" not in sys.modules:
    ns = types.ModuleType("natsort")
    ns.natsorted = lambda x: sorted(x, key=lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)])
    sys.modules["natsort"] = ns

import failure_prob  # noqa
if "failure_prob.conf" not in sys.modules:
    spec = importlib.util.spec_from_file_location("failure_prob.conf", os.path.join(RUN, "src/safe_patched/conf.py"))
    conf = importlib.util.module_from_spec(spec); sys.modules["failure_prob.conf"] = conf; spec.loader.exec_module(conf)

import numpy as np  # noqa
import torch  # noqa
from failure_prob.data.utils import Rollout, set_task_min_step  # noqa
from failure_prob.data.openvla import split_rollouts as split_rollouts_openvla  # noqa
from failure_prob.utils.metrics import eval_scores_roc_prc  # noqa
from failure_prob.utils.failure_metrics import compute_stac_metrics_single  # noqa
from failure_prob.utils.conformal.functional_predictor import FunctionalPredictor, ModulationType, RegressionType  # noqa
from failure_prob.utils.random import seed_everything  # noqa


def load_meta_rollouts(data_dir):
    """SAFE Rollout objects with zero 1-d hidden states of the right length (for split / metric functions)."""
    meta = [json.loads(l) for l in open(os.path.join(data_dir, "meta.jsonl"))]
    rolls = []
    for m in meta:
        rolls.append(Rollout(hidden_states=torch.zeros(m["n_calls"], 1), task_suite_name=m["task_suite_name"],
                             task_id=m["task_id"], task_description=m["task_description"], episode_idx=m["episode_idx"],
                             episode_success=m["episode_success"], mp4_path=str(m["idx"]), exec_horizon=m["replan_steps"]))
    return meta, set_task_min_step(rolls)


def safe_split(rolls, seed, unseen_ratio=0.3, seen_train_ratio=0.6):
    cfg = types.SimpleNamespace(dataset=types.SimpleNamespace(unseen_task_ratio=unseen_ratio, seen_train_ratio=seen_train_ratio,
                                                              data_path_unseen=None))
    seed_everything(seed)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        return split_rollouts_openvla(cfg, rolls)


def safe_falert(rollouts_by_split, scores_by_split, name="m"):
    """SAFE's eval_scores_roc_prc without plots; returns its log dict."""
    import io, contextlib, warnings
    with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return eval_scores_roc_prc(rollouts_by_split, scores_by_split, name, [0.25, 0.5, 0.75, 1.0],
                                   plot_auc_curves=False, plot_score_curves=False)
