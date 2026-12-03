"""Run SAFE's own training code (failure_prob/train.py main loop, models, splits, metrics) on the reduced
pi0-FAST LIBERO-10 rollouts, CPU only.

third_party/SAFE stays untouched. Two files are copied to src/safe_patched/ and patched (one line each):
  conf.py  (= failure_prob/conf/__init__.py): `train: TrainConfig = field(default_factory=TrainConfig)` (py3.11)
  train.py (= failure_prob/train.py): `model.to(os.environ.get("SAFE_DEVICE", "cuda"))` (CPU-only run)
Stubs (no network, nothing installed): wandb (records logs in memory), hydra (identity decorator),
omegaconf (MISSING / to_yaml / to_container), imageio (unused at our settings).
Only the rollout loader is replaced (load_rollouts in the patched train module): it builds SAFE `Rollout` objects
from the reduced npz exactly as data/pizero_fast.py:146-198 would (feature -> float32 tensor, actions reshaped,
dim_features / dim_action / pred_horizon / exec_horizon set, then SAFE's set_task_min_step).
eval_model_and_log is wrapped to also save the per-rollout score curves of the final evaluation.

Usage: python -I -B safeown_safe_train.py --feat pre_logits --model indep --lr 3e-4 --lambda_reg 1e-2 --seeds 0-1-2 --out DIR
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse, dataclasses, importlib.util, json, os, sys, types, time

RUN = _AUDIT_ROOT
SAFE = os.path.join(RUN, "third_party/SAFE")
sys.path.insert(0, SAFE)
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ["SAFE_DEVICE"] = "cpu"

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.path.join(RUN, "data/safe/pi0fast_libero10"))
ap.add_argument("--feat", default="pre_logits")
ap.add_argument("--pool", default="mean")
ap.add_argument("--mean_variant", default="bf16", choices=["bf16", "f32"])
ap.add_argument("--model", default="indep")
ap.add_argument("--lr", type=float, required=True)
ap.add_argument("--lambda_reg", type=float, required=True)
ap.add_argument("--seeds", default="0-1-2")
ap.add_argument("--n_epochs", type=int, default=None)
ap.add_argument("--split_override", default=None, help="json file {seed: {train:[idx], val_seen:[idx], val_unseen:[idx]}} (CV)")
ap.add_argument("--out", required=True)
ap.add_argument("--distance", default=None, help="embed model: mahala / cosine / euclid / pca_kmeans")
ap.add_argument("--cumsum", default=None, choices=[None, "true", "false"])
ap.add_argument("--use_success_only", default=None, choices=[None, "true", "false"])
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)

# ---------------- stubs
LOGS = {"current": {}}
wandb = types.ModuleType("wandb")
class _Img:
    def __init__(self, *a, **k): pass
class _Table:
    def __init__(self, dataframe=None, **k): self.dataframe = dataframe
def _log(d, *a, **k):
    for kk, v in d.items():
        LOGS["current"][kk] = v
wandb.init = lambda *a, **k: types.SimpleNamespace()
wandb.log = _log
wandb.finish = lambda *a, **k: None
wandb.Image = _Img
wandb.Table = _Table
sys.modules["wandb"] = wandb
hydra = types.ModuleType("hydra")
hydra.main = lambda *a, **k: (lambda f: f)
sys.modules["hydra"] = hydra
hc = types.ModuleType("hydra.core"); sys.modules["hydra.core"] = hc
hcs = types.ModuleType("hydra.core.config_store")
class _CS:
    @staticmethod
    def instance(): return _CS()
    def store(self, **k): pass
hcs.ConfigStore = _CS; sys.modules["hydra.core.config_store"] = hcs
om = types.ModuleType("omegaconf")
om.MISSING = "???"
class OmegaConf:
    @staticmethod
    def to_yaml(cfg): return json.dumps(dataclasses.asdict(cfg), indent=1, default=str)
    @staticmethod
    def to_container(cfg, resolve=True): return dataclasses.asdict(cfg)
om.OmegaConf = OmegaConf
om.listconfig = types.SimpleNamespace(ListConfig=list)
sys.modules["omegaconf"] = om
sys.modules["imageio"] = types.ModuleType("imageio")
_ns = types.ModuleType("natsort")  # imported by data/pizero_fast.py; only used by its raw-file loader (not called)
def _natsorted(x):
    import re
    return sorted(x, key=lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)])
_ns.natsorted = _natsorted
sys.modules["natsort"] = _ns

import failure_prob  # noqa: E402 (empty package)
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
conf = _load("failure_prob.conf", os.path.join(RUN, "src/safe_patched/conf.py"))
failure_prob.conf = conf

import numpy as np  # noqa: E402
import torch  # noqa: E402
torch.set_num_threads(int(os.environ.get("SAFE_THREADS", "2")))
if os.environ.get("SAFE_FTZ") == "1":  # flush float32 denormals (CPU denormal slowdown, ~20x, seen with LSTM on `encoded`)
    torch.set_flush_denormal(True)
from failure_prob.data.utils import Rollout, set_task_min_step  # noqa: E402
import failure_prob.utils.routines as routines  # noqa: E402
train_mod = _load("safe_patched_train", os.path.join(RUN, "src/safe_patched/train.py"))

meta = [json.loads(l) for l in open(os.path.join(args.data, "meta.jsonl"))]


def bf16bits_to_f32(u):
    return (u.astype(np.uint32) << 16).view(np.float32)


def my_load_rollouts(cfg):
    rolls = []
    for m in meta:
        z = np.load(os.path.join(args.data, "rollouts", f"r{m['idx']:04d}.npz"))
        if args.pool == "mean" and args.mean_variant == "f32":
            z2 = np.load(os.path.join(args.data, "rollouts_meanf32", f"r{m['idx']:04d}.npz"))
            x = z2[f"feat_{args.feat}_meanf32"].astype(np.float32)
        elif args.feat == "pre_logits":
            x = z[f"feat_pre_logits_{args.pool}"].astype(np.float32)
        else:
            x = bf16bits_to_f32(z[f"feat_{args.feat}_{args.pool}_bf16bits"])
        act = z["actions"].astype(np.float32)  # (n_calls, 10, 7)
        hs = torch.from_numpy(np.ascontiguousarray(x))
        av = torch.from_numpy(act.reshape(act.shape[0], -1))
        cfg.dataset.dim_features = hs.shape[-1]
        cfg.dataset.dim_action = act.shape[2]
        cfg.dataset.pred_horizon = act.shape[1]
        cfg.dataset.exec_horizon = m["replan_steps"]
        rolls.append(Rollout(hidden_states=hs, task_suite_name=m["task_suite_name"], task_id=m["task_id"],
                             task_description=m["task_description"], episode_idx=m["episode_idx"],
                             episode_success=m["episode_success"], mp4_path=str(m["idx"]), logs=None,
                             exec_horizon=m["replan_steps"], action_vectors=av))
    return set_task_min_step(rolls)


train_mod.load_rollouts = my_load_rollouts

if args.split_override:
    SPL = json.load(open(args.split_override))
    _orig_split = train_mod.split_rollouts
    def split_override(cfg, all_rollouts):
        _orig_split(cfg, all_rollouts)  # consume RNG as SAFE would
        s = SPL[str(cfg.train.seed)]
        by = {int(r.mp4_path): r for r in all_rollouts}
        return {k: [by[i] for i in s[k]] for k in ["train", "val_seen", "val_unseen"] if len(s[k])}
    train_mod.split_rollouts = split_override

_orig_eval = train_mod.eval_model_and_log
def eval_wrap(cfg, model, rollouts_by_split_name, dataloader_by_split_name, tq, plot_score_curves=True,
              plot_auc_curves=True, log_classification_metrics=True):
    out = _orig_eval(cfg, model, rollouts_by_split_name, dataloader_by_split_name, tq,
                     plot_score_curves=False, plot_auc_curves=False,  # plots skipped (figures only)
                     log_classification_metrics=log_classification_metrics)
    if log_classification_metrics:  # final epoch
        seed = cfg.train.seed
        save = {}
        for split, dl in dataloader_by_split_name.items():
            from torch.utils.data import DataLoader
            dl2 = DataLoader(dl.dataset, batch_size=cfg.model.batch_size, shuffle=False, num_workers=0)
            with torch.no_grad():
                sc, vm, _ = routines.model_forward_dataloader(model, dl2)
            sc = sc.cpu().numpy(); L = vm.sum(-1).cpu().numpy().astype(int)
            idx = [int(r.mp4_path) for r in rollouts_by_split_name[split]]
            save[f"{split}_idx"] = np.asarray(idx)
            save[f"{split}_len"] = L
            save[f"{split}_scores"] = np.concatenate([sc[i, :L[i]] for i in range(len(L))]).astype(np.float32)
        np.savez(os.path.join(args.out, f"scores_seed{seed}.npz"), **save)
    return out
train_mod.eval_model_and_log = eval_wrap

# ---------------- config (defaults from the dataclasses = SAFE's yaml defaults; overrides as on SAFE's command line)
DS = conf.PizeroFastDatasetConfig(data_path=args.data, feat_name=args.feat,
                                 token_idx_rel=(args.pool if args.pool == "mean" else float(args.pool)),
                                 load_to_cuda=False)
MC = {"indep": conf.IndepModelConfig, "lstm": conf.LstmModelConfig, "embed": conf.EmbedModelConfig}[args.model]
_kw = {"n_epochs": args.n_epochs} if args.n_epochs else {}
if args.distance: _kw["distance"] = args.distance
if args.cumsum: _kw["cumsum"] = args.cumsum == "true"
if args.use_success_only: _kw["use_success_only"] = args.use_success_only == "true"
MD = MC(lr=args.lr, lambda_reg=args.lambda_reg, **_kw)
TR = conf.TrainConfig(seed=args.seeds, wandb_group_name="local", exp_suffix=args.model)
TR.exp_name = f"{DS.name}-{DS.subset_name}-{MD.name}-{TR.exp_suffix}"
TR.logs_save_path = os.path.join(RUN, "scratch/safe_own/logs_unused")
cfg = conf.Config(dataset=DS, model=MD, train=TR)

# capture logs per seed: SAFE calls wandb.init at the start of each seed and wandb.finish at the end
per_seed = {}
def _init(*a, **k):
    LOGS["current"] = {}
    return types.SimpleNamespace()
def _finish(*a, **k):
    per_seed[str(cfg.train.seed)] = LOGS["current"]
wandb.init, wandb.finish = _init, _finish

t0 = time.time()
train_mod.main(cfg)
el = time.time() - t0

# dump scalar logs and tables
res = {"args": vars(args), "elapsed_s": el, "cfg": json.loads(OmegaConf.to_yaml(cfg)), "seeds": {}}
for s, d in per_seed.items():
    scal = {k: float(v) for k, v in d.items() if isinstance(v, (int, float, np.floating, np.integer))}
    res["seeds"][s] = scal
    for k, v in d.items():
        if isinstance(v, _Table) and v.dataframe is not None:
            v.dataframe.to_csv(os.path.join(args.out, f"table_seed{s}_{k.replace('/', '_')}.csv"), index=False)
json.dump(res, open(os.path.join(args.out, "logs.json"), "w"), indent=1)
for s in res["seeds"]:
    d = res["seeds"][s]
    print(s, {k: round(v, 4) for k, v in d.items() if k.startswith("falert_early_roc_auc")})
print("elapsed", round(el), "s")
