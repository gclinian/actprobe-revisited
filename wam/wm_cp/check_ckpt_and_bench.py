"""(1) Load the Cosmos Policy RoboCasa model through the official get_model() and prove that every parameter and
persistent buffer of the model equals the tensor of the same name in the fine-tuned checkpoint (no weight from the
gated base checkpoint). (2) Benchmark policy queries (official get_action, official RoboCasa args) on synthetic
observations: seconds per query and peak GPU memory of this process. No simulator is needed.

Run from the cosmos-policy clone with HF_HUB_OFFLINE=1 and COSMOS_POLICY_VAE_PTH=<Wan2.1_VAE.pth>:
  .venv/bin/python $WM_REPO/wm_cp/check_ckpt_and_bench.py --ckpt <.pt> --stats <json> --t5 <pkl> --out <json>
"""
import argparse
import json
import os
import time

import numpy as np
import torch

ap = argparse.ArgumentParser()
ap.add_argument("--ckpt", required=True)
ap.add_argument("--stats", required=True)
ap.add_argument("--t5", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--n_queries", type=int, default=12)
args = ap.parse_args()

os.environ["DETERMINISTIC"] = "True"  # what eval_robocasa sets for --deterministic True
import cosmos_policy.experiments.robot.cosmos_utils as CU  # noqa: E402
import cosmos_policy.experiments.robot.robocasa.run_robocasa_eval as R  # noqa: E402

try:
    import pynvml

    pynvml.nvmlInit()
except Exception:
    pynvml = None


def proc_mib():
    if pynvml is None:
        return None
    h = pynvml.nvmlDeviceGetHandleByIndex(0)
    best = 0
    for fn in ("nvmlDeviceGetComputeRunningProcesses", "nvmlDeviceGetGraphicsRunningProcesses"):
        for p in getattr(pynvml, fn)(h):
            if p.pid == os.getpid() and p.usedGpuMemory:
                best = max(best, p.usedGpuMemory)
    return best / 2**20


res = {"gpu_uuid": "GPU-" + str(torch.cuda.get_device_properties(0).uuid),
       "gpu_name": torch.cuda.get_device_properties(0).name, "torch": torch.__version__,
       "cuda": torch.version.cuda, "vae_pth": os.environ.get("COSMOS_POLICY_VAE_PTH"),
       "hf_hub_offline": os.environ.get("HF_HUB_OFFLINE")}

# Official eval config (ROBOCASA.md command), with local paths
cfg = R.PolicyEvalConfig(
    config="cosmos_predict2_2b_480p_robocasa_50_demos_per_task__inference", ckpt_path=args.ckpt,
    config_file="cosmos_policy/config/config.py", use_wrist_image=True, num_wrist_images=1, use_proprio=True,
    normalize_proprio=True, unnormalize_actions=True, dataset_stats_path=args.stats,
    t5_text_embeddings_path=args.t5, trained_with_image_aug=True, chunk_size=32, num_open_loop_steps=16,
    task_name="TurnOffMicrowave", seed=195, randomize_seed=False, deterministic=True, use_variance_scale=False,
    use_jpeg_compression=True, flip_images=True, num_denoising_steps_action=5, num_denoising_steps_future_state=1,
    num_denoising_steps_value=1)
CU_seed = cfg.seed

# --- attention-kernel instrumentation: count calls per backend actually dispatched ---
import collections  # noqa: E402

ATTN_CALLS = collections.Counter()
import cosmos_policy._src.imaginaire.attention.frontend as AF  # noqa: E402

for _name, _fn in list(AF.BACKEND_MAP.items()):
    def _wrap(fn=_fn, name=_name):
        def w(*a, **k):
            ATTN_CALLS["imaginaire:" + name] += 1
            return fn(*a, **k)
        return w
    AF.BACKEND_MAP[_name] = _wrap()
try:
    from transformer_engine.pytorch.attention import DotProductAttention as _DPA

    _dpa_fwd = _DPA.forward

    def _dpa_forward(self, *a, **k):
        ATTN_CALLS["transformer_engine:DotProductAttention"] += 1
        return _dpa_fwd(self, *a, **k)

    _DPA.forward = _dpa_forward
except Exception as e:  # pragma: no cover
    res["te_dpa_wrap_error"] = repr(e)
_sdpa = torch.nn.functional.scaled_dot_product_attention


def _sdpa_count(*a, **k):
    ATTN_CALLS["torch:scaled_dot_product_attention"] += 1
    return _sdpa(*a, **k)


torch.nn.functional.scaled_dot_product_attention = _sdpa_count
from cosmos_policy.utils.utils import set_seed_everywhere  # noqa: E402

set_seed_everywhere(cfg.seed)

# ---------------- (1) load + exactness check ----------------
t0 = time.time()
model, cosmos_config = CU.get_model(cfg)
res["load_s"] = time.time() - t0
res["config_checkpoint_load_path"] = str(cosmos_config.checkpoint.load_path)
res["config_vae_pth"] = str(cosmos_config.model.config.tokenizer.vae_pth)
res["mem_after_load_proc_mib"] = proc_mib()
res["torch_allocated_after_load_mib"] = torch.cuda.memory_allocated() / 2**20

ck = torch.load(args.ckpt, map_location="cpu", weights_only=False, mmap=True)
if isinstance(ck, dict) and "model" in ck and isinstance(ck["model"], dict):
    ck = ck["model"]
msd = model.state_dict()
missing = [k for k in msd if k not in ck]
unexpected = [k for k in ck if k not in msd]
mismatch, equal, extra_state = [], 0, []
for k, v in msd.items():
    if k not in ck:
        continue
    c = ck[k]
    if not isinstance(v, torch.Tensor) or not isinstance(c, torch.Tensor):
        # TransformerEngine '_extra_state' entries (FP8 metadata; empty when FP8 is unused)
        extra_state.append((k, type(v).__name__, type(c).__name__,
                            (v.numel() if isinstance(v, torch.Tensor) else None),
                            (c.numel() if isinstance(c, torch.Tensor) else None)))
        continue
    if c.shape != v.shape:
        mismatch.append((k, f"shape {tuple(c.shape)} vs {tuple(v.shape)}"))
        continue
    if torch.equal(c.to(v.dtype), v.detach().cpu()):
        equal += 1
    else:
        d = (c.float() - v.detach().cpu().float()).abs().max().item()
        mismatch.append((k, f"values differ (max abs {d:.3g}; ckpt dtype {c.dtype}, model dtype {v.dtype})"))
named_params = dict(model.named_parameters())
named_bufs = dict(model.named_buffers())
nonpersistent = [k for k in named_bufs if k not in msd]
res.update(n_model_state_keys=len(msd), n_ckpt_keys=len(ck), n_equal=equal, extra_state_entries=extra_state,
           n_extra_state=len(extra_state),
           n_param_buffer_tensors_in_state=sum(1 for v in msd.values() if isinstance(v, torch.Tensor)),
           missing_keys=missing,
           unexpected_keys=unexpected, mismatched=mismatch, n_params=len(named_params),
           n_param_elems=sum(p.numel() for p in named_params.values()), n_buffers=len(named_bufs),
           nonpersistent_buffers=nonpersistent,
           params_not_in_state_dict=[k for k in named_params if k not in msd],
           ckpt_dtypes=sorted({str(v.dtype) for v in ck.values() if isinstance(v, torch.Tensor)}),
           model_state_prefixes=sorted({k.split(".")[0] for k in msd}))
# Is the VAE part of the nn.Module tree (then it would be in the state dict)?
tok = model.tokenizer
vae_mod = getattr(getattr(tok, "model", None), "model", None)
res["vae_is_submodule_of_model"] = any(m is vae_mod for m in model.modules()) if vae_mod is not None else None
if vae_mod is not None:
    vsd = torch.load(os.environ["COSMOS_POLICY_VAE_PTH"], map_location="cpu", weights_only=False)
    vm = vae_mod.state_dict()
    res["vae_keys_missing_vs_file"] = [k for k in vm if k not in vsd]
    res["vae_keys_unexpected_in_file"] = [k for k in vsd if k not in vm]
    res["vae_n_equal_to_file"] = sum(
        1 for k in vm if k in vsd and torch.equal(vsd[k].to(vm[k].dtype).cpu(), vm[k].detach().cpu()))
    res["vae_n_keys"] = len(vm)
del ck
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 20 else v[:20] + [f"... {len(v)} total"])
                  for k, v in res.items()}, indent=1, default=str), flush=True)

# ---------------- (2) query benchmark on synthetic observations ----------------
CU.init_t5_text_embeddings_cache(cfg.t5_text_embeddings_path)
res["n_t5_instructions"] = len(CU.t5_text_embeddings_cache)
instr = sorted(CU.t5_text_embeddings_cache.keys())
res["t5_instruction_examples"] = instr[:5]
stats = CU.load_dataset_stats(cfg.dataset_stats_path)
rng = np.random.default_rng(0)
task = next((s for s in instr if "microwave" in s.lower()), instr[0])
times, mems = [], []
torch.cuda.reset_peak_memory_stats()
for i in range(args.n_queries):
    obs = {"primary_image": rng.integers(0, 256, (224, 224, 3), dtype=np.uint8),
           "secondary_image": rng.integers(0, 256, (224, 224, 3), dtype=np.uint8),
           "wrist_image": rng.integers(0, 256, (224, 224, 3), dtype=np.uint8),
           "proprio": rng.normal(size=9).astype(np.float64)}
    torch.cuda.synchronize()
    t0 = time.time()
    out = CU.get_action(cfg, model, stats, obs, task, seed=cfg.seed, randomize_seed=False,
                        num_denoising_steps_action=cfg.num_denoising_steps_action,
                        generate_future_state_and_value_in_parallel=True)
    torch.cuda.synchronize()
    times.append(time.time() - t0)
    mems.append(proc_mib())
    a = np.stack(out["actions"], 0)
    if i == 0:
        res["first_chunk_shape"] = list(a.shape)
        res["first_chunk_row0"] = a[0].tolist()
        res["future_image_keys"] = sorted(out.get("future_image_predictions", {}).keys())
res["attention_calls_total"] = dict(ATTN_CALLS)
res["attention_calls_per_query"] = {k: v / args.n_queries for k, v in ATTN_CALLS.items()}
res["attn_module_backends"] = dict(collections.Counter(
    f"{type(m).__name__}:{getattr(m, 'backend', None)}:{type(getattr(m, 'attn_op', None)).__name__}"
    for m in model.modules() if hasattr(m, "attn_op")))
res["query_s"] = times
res["query_s_mean_excl_first"] = float(np.mean(times[1:]))
res["proc_gpu_mib_per_query"] = mems
res["peak_proc_gpu_mib"] = max(m for m in mems if m is not None) if any(mems) else None
res["torch_max_allocated_mib"] = torch.cuda.max_memory_allocated() / 2**20
res["torch_max_reserved_mib"] = torch.cuda.max_memory_reserved() / 2**20
with open(args.out, "w") as f:
    json.dump(res, f, indent=1, default=str)
print("query_s", [round(t, 3) for t in times], "peak_proc_gpu_mib", res["peak_proc_gpu_mib"], flush=True)
