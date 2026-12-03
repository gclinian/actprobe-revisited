"""G2: reduce SAFE's pi0-FAST LIBERO rollout zip (untrusted) to what a failure-detection audit needs.

Reads members one at a time with zipfile (never extracts), unpickles with a restricted unpickler
(scripts/safeown_unpickle.py), and replicates SAFE's loader (third_party/SAFE/failure_prob/data/pizero_fast.py:94-200):
  env records  = natsorted(glob(<root>/env_records/*.pkl))
  policy recs  = natsorted(glob(<root>/policy_records/*meta.pkl)), consumed sequentially,
                 env_record['model_infer_times'] records per rollout
  feature      = policy_record[feat_name] (n_tokens, 2048) bf16 -> process_tensor_idx_rel(., token_idx_rel)
                 default feat_name='pre_logits', token_idx_rel='mean' (conf/__init__.py:86-88); the sweep in
                 scripts/batch_training/submit_pi0fast_libero.bash also uses encoded / pre_logits x 0.0 / 1.0 / mean.
  'mean' on an ml_dtypes bfloat16 array accumulates in bfloat16 (numpy has no float32 upcast for bf16): emulated
  here as sequential bf16-rounded adds over tokens then bf16-rounded division (see bf16_mean_safe).
Output (per rollout, in SAFE load order): <out>/rollouts/r{idx:04d}.npz and <out>/meta.jsonl
Usage: python -I -B safeown_reduce_pi0fast.py <zip> <out_dir> [root_prefix]
"""
import collections, hashlib, json, os, re, sys, time, zipfile

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_unpickle import BF16, restricted_load, list_globals, bf16_bits_to_f32, f32_to_bf16_bits  # noqa

torch.set_num_threads(1)
FEATS = ["pre_logits", "encoded"]
POOLS = ["mean", 0.0, 1.0]
DEFAULT = ("pre_logits", "mean")


def natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def bf16_mean_safe(u16):
    """numpy mean over axis -2 of an ml_dtypes bfloat16 array (n_tok, d): sequential bf16 accumulation
    (ml_dtypes add = float32 add then round-to-nearest-even), then divide by n and round to bf16."""
    acc = bf16_bits_to_f32(u16[0])
    for k in range(1, u16.shape[0]):
        acc = bf16_bits_to_f32(f32_to_bf16_bits(acc + bf16_bits_to_f32(u16[k])))
    out = (acc.astype(np.float64) / u16.shape[0]).astype(np.float32)
    return bf16_bits_to_f32(f32_to_bf16_bits(out))


def pool(x, cmd):
    """x: BF16 (n_tok, d) -> float32 (d,), as process_tensor_idx_rel (data/utils.py:352-401)."""
    u = x.u16
    if isinstance(cmd, float):
        return bf16_bits_to_f32(u[round((u.shape[-2] - 1) * cmd)])
    if cmd == "mean":
        return bf16_mean_safe(u)
    raise ValueError(cmd)


def to_np(v):
    if isinstance(v, BF16):
        return v.to_f32()
    return v


def token_metrics(logits_f32):
    """failure_metrics.compute_token_metrics (utils/failure_metrics.py:173-194)."""
    lg = torch.from_numpy(logits_f32.astype(np.float32))
    p = F.softmax(lg, dim=-1)
    sel = p.max(dim=-1).values
    ent = -(p * F.log_softmax(lg, dim=-1)).sum(-1)
    return [ent.mean().item(), ent.max().item(), (-torch.log(sel)).max().item(), (-torch.log(sel)).mean().item()]


def describe(d):
    out = {}
    for k, v in d.items():
        if isinstance(v, BF16):
            out[k] = f"bf16{tuple(v.shape)}"
        elif isinstance(v, np.ndarray):
            out[k] = f"{v.dtype}{tuple(v.shape)}"
        elif isinstance(v, (str, int, float, bool, np.generic)) or v is None:
            out[k] = f"{type(v).__name__}:{str(v)[:80]}"
        elif isinstance(v, (list, tuple)):
            out[k] = f"{type(v).__name__}[{len(v)}]" + (f" of {type(v[0]).__name__}" if len(v) else "")
        elif isinstance(v, dict):
            out[k] = f"dict{list(v.keys())[:10]}"
        else:
            out[k] = type(v).__name__
    return out


def main():
    zp, out = sys.argv[1], sys.argv[2]
    root = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(os.path.join(out, "rollouts"), exist_ok=True)
    z = zipfile.ZipFile(zp)
    names = [i.filename for i in z.infolist() if not i.is_dir()]
    if root is None:
        roots = sorted({n.split("env_records/")[0] for n in names if "/env_records/" in n or n.startswith("env_records/")})
        print("candidate roots:", roots)
        assert len(roots) == 1, roots
        root = roots[0]
    env_p = natsorted_direct(names, root + "env_records/", lambda b: b.endswith(".pkl"))
    pol_p = natsorted_direct(names, root + "policy_records/", lambda b: b.endswith("meta.pkl"))
    other_pol = [n for n in names if n.startswith(root + "policy_records/") and not n.endswith("meta.pkl")]
    print(f"root={root!r} env_records={len(env_p)} policy_records(*meta.pkl)={len(pol_p)} other policy files={len(other_pol)}")

    globals_seen = collections.Counter()
    skipped = []
    meta_f = open(os.path.join(out, "meta.jsonl"), "w")
    policy_step = 0
    t0 = time.time()
    diag = collections.defaultdict(float)
    env_keys_desc, pol_keys_desc = None, None
    for idx, ep in enumerate(env_p):
        raw = z.read(ep)
        try:
            env = restricted_load(raw, globals_seen)
        except Exception as e:
            skipped.append((ep, repr(e)))
            print("SKIP env record", ep, e)
            # SAFE would crash here; we cannot keep alignment of policy records -> abort
            raise
        if "eposide_idx" in env:
            env["episode_idx"] = env.pop("eposide_idx")
        if env_keys_desc is None:
            env_keys_desc = describe(env)
            print("env record keys:", json.dumps(env_keys_desc, indent=1))
        n_calls = int(env["model_infer_times"])
        feats = {f"{f}_{p}": [] for f in FEATS for p in POOLS}
        actions, states, raw_actions, raw_len, decode_step, tokm, n_tok, prompts, pol_names = [], [], [], [], [], [], [], [], []
        for c in range(n_calls):
            pn = pol_p[policy_step]
            policy_step += 1
            pr = restricted_load(z.read(pn), globals_seen)
            if pol_keys_desc is None:
                pol_keys_desc = describe(pr)
                print("policy record keys:", json.dumps(pol_keys_desc, indent=1))
            pol_names.append(os.path.basename(pn))
            for f in FEATS:
                x = pr[f]
                assert isinstance(x, BF16), (f, type(x))
                for p in POOLS:
                    v = pool(x, p)
                    feats[f"{f}_{p}"].append(v)
                if f == "pre_logits" or f == "encoded":
                    exact = bf16_bits_to_f32(x.u16).mean(0)
                    emu = pool(x, "mean")
                    diag[f"maxabs_mean_emul_vs_f32_{f}"] = max(diag[f"maxabs_mean_emul_vs_f32_{f}"], float(np.abs(exact - emu).max()))
                    diag[f"maxabs_{f}"] = max(diag[f"maxabs_{f}"], float(np.abs(bf16_bits_to_f32(x.u16)).max()))
            n_tok.append(pr[FEATS[0]].shape[0])
            actions.append(np.asarray(to_np(pr["actions"]), dtype=np.float32))
            st = pr.get("state", pr.get("observation/state"))
            states.append(np.asarray(to_np(st), dtype=np.float32) if st is not None else np.zeros(0, np.float32))
            ra = np.asarray(to_np(pr["raw_actions"])).reshape(-1) if "raw_actions" in pr else np.zeros(0)
            raw_actions.append(ra.astype(np.float32)); raw_len.append(len(ra))
            decode_step.append(int(np.asarray(to_np(pr["decode_step"]))) if "decode_step" in pr else -1)
            tokm.append(token_metrics(to_np(pr["logits"])) if "logits" in pr else [np.nan] * 4)
            prompts.append(pr.get("prompt"))
        rec = {"idx": idx, "env_record": os.path.basename(ep)}
        for k, v in env.items():
            if isinstance(v, (str, int, float, bool)) or v is None:
                rec[k] = v
            elif isinstance(v, np.generic):
                rec[k] = v.item()
            elif isinstance(v, np.ndarray) and v.size == 1 and v.dtype.kind in "biuf":
                rec[k] = v.item()
        rec["episode_success"] = int(env["episode_success"])
        rec["n_calls"] = n_calls
        rec["n_tokens_min"], rec["n_tokens_max"] = int(min(n_tok)) if n_tok else 0, int(max(n_tok)) if n_tok else 0
        rec["pred_horizon"], rec["dim_action"] = (actions[0].shape[0], actions[0].shape[1]) if actions else (0, 0)
        rec["policy_record_first"], rec["policy_record_last"] = (pol_names[0], pol_names[-1]) if pol_names else (None, None)
        rec["prompt_matches_task_description"] = all(p == env.get("task_description") for p in prompts)
        rec["prompt_first"] = prompts[0] if prompts else None
        # env-record arrays we keep (small numeric, not images)
        kept_env = {}
        for k, v in env.items():
            v = to_np(v)
            if isinstance(v, np.ndarray) and v.dtype.kind in "biuf" and v.ndim <= 2 and v.size <= 200000 and v.size > 1:
                kept_env["env_" + k.replace("/", "_")] = v
            elif isinstance(v, list) and len(v) and all(isinstance(t, (int, float, np.generic)) for t in v[:5]):
                try:
                    kept_env["env_" + k.replace("/", "_")] = np.asarray(v, dtype=np.float64)
                except Exception:
                    pass
        rec["env_arrays_kept"] = sorted(kept_env.keys())
        # pre_logits (|x| < ~60) -> float16 (bf16 values are exactly representable except fp16-subnormal range);
        # encoded (pre-norm residual stream, |x| up to ~1e6 > fp16 max 65504) -> raw bfloat16 bits (uint16), lossless
        arrs = {}
        for k, v in feats.items():
            if not v:
                continue
            x32 = np.stack(v).astype(np.float32)
            if k.startswith("pre_logits"):
                x16 = x32.astype(np.float16)
                if not np.isfinite(x16).all():
                    diag[f"nonfinite_fp16_{k}"] += 1
                diag[f"maxabs_fp16_err_{k}"] = max(diag[f"maxabs_fp16_err_{k}"], float(np.abs(x16.astype(np.float32) - x32).max()))
                arrs[f"feat_{k}"] = x16
            else:
                b = f32_to_bf16_bits(x32)
                assert np.array_equal(bf16_bits_to_f32(b), x32), "encoded feature not exactly bf16"
                arrs[f"feat_{k}_bf16bits"] = b
        maxlen = max(raw_len) if raw_len else 0
        ra_pad = np.full((n_calls, maxlen), np.nan, np.float32)
        for c, ra in enumerate(raw_actions):
            ra_pad[c, :len(ra)] = ra
        np.savez(os.path.join(out, "rollouts", f"r{idx:04d}.npz"),
                 actions=np.stack(actions) if actions else np.zeros((0,)),
                 state=np.stack(states) if states else np.zeros((0,)),
                 raw_actions=ra_pad, raw_actions_len=np.asarray(raw_len, np.int32),
                 decode_step=np.asarray(decode_step, np.int32), n_tokens=np.asarray(n_tok, np.int32),
                 token_metrics=np.asarray(tokm, np.float32), **arrs, **kept_env)
        meta_f.write(json.dumps(rec) + "\n"); meta_f.flush()
        if idx % 25 == 0:
            print(f"[{time.strftime('%H:%M:%S')}] {idx+1}/{len(env_p)} rollouts, policy_step {policy_step}, {time.time()-t0:.0f}s", flush=True)
    meta_f.close()
    summary = {"root": root, "n_env_records": len(env_p), "n_policy_records": len(pol_p),
               "policy_records_consumed": policy_step, "n_other_policy_files": len(other_pol),
               "globals_resolved_by_unpickler": dict(globals_seen), "skipped": skipped,
               "env_record_keys": env_keys_desc, "policy_record_keys": pol_keys_desc,
               "token_metrics_columns": ["avg_token_entropy", "max_token_entropy", "max_token_prob", "avg_token_prob"],
               "default_feature": "feat_pre_logits_mean", "diagnostics": dict(diag)}
    json.dump(summary, open(os.path.join(out, "reduce_summary.json"), "w"), indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str))


def natsorted_direct(names, prefix, cond):
    sel = [n for n in names if n.startswith(prefix) and "/" not in n[len(prefix):] and cond(os.path.basename(n))]
    return sorted(sel, key=natkey)


if __name__ == "__main__":
    main()
