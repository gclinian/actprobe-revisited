"""[exp-P0] Checks on the pi0 validation batch (CPU only, read-only on all campaign dirs).

  python scripts/pi0_val_checks.py summary <camp>             per-task outcome / length / timing / memory / size
  python scripts/pi0_val_checks.py rows <camp>                six-row layout, executed row, row differences, emb
  python scripts/pi0_val_checks.py features <camp>            apdata.features.chunk_features with r=5; episode_features
  python scripts/pi0_val_checks.py determinism <campA> <campB>   same keys: max abs diff of all arrays
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))


def rj(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def eps(camp):
    return {e["key"]: e for e in rj(Path(camp) / "episodes.jsonl")}


def summary(camp):
    E = sorted(eps(camp).values(), key=lambda e: (e["task_id"], e["init"]))
    ok = [e for e in E if not e.get("error")]
    print(f"{len(E)} records, {len(ok)} without error, {len(E) - len(ok)} crashed")
    for e in E:
        if e.get("error"):
            print("CRASH", e["key"], e["error"].strip().splitlines()[-1])
    print("task init  succ  T    calls  med_infer_s  mean_infer_s  wall_s  s/step  MB    peak_alloc_MiB peak_reserved_MiB dummy recr")
    for e in ok:
        print(f"t{e['task_id']}   {e['init']}   {str(e['success']):5s} {e['T']:4d} {e['n_calls']:4d}   "
              f"{e['median_infer_ms'] / 1e3:7.3f}      {e['mean_infer_ms'] / 1e3:7.3f}    {e['wall_s']:7.1f} "
              f"{e['wall_s'] / e['T']:6.3f} {e['file_bytes'] / 1e6:5.2f} {e.get('cuda_max_alloc_mb', 0):10.0f} "
              f"{e.get('cuda_max_reserved_mb', 0):10.0f}      {e.get('n_dummy_resets')}     {e.get('env_recreated_for_reset_index')}")
    per = defaultdict(list)
    for e in ok:
        per[e["task_id"]].append(e)
    print("\nper task: failures/episodes")
    for t in sorted(per):
        print(f"  t{t}: {sum(not e['success'] for e in per[t])}/{len(per[t])}  T={[e['T'] for e in per[t]]}  "
              f"{per[t][0]['task'].split('/', 1)[1][:80]}")
    nf = sum(not e["success"] for e in ok)
    T = np.array([e["T"] for e in ok]); W = np.array([e["wall_s"] for e in ok])
    med = np.array([e["median_infer_ms"] for e in ok]) / 1e3; mean = np.array([e["mean_infer_ms"] for e in ok]) / 1e3
    nc = np.array([e["n_calls"] for e in ok]); mb = np.array([e["file_bytes"] for e in ok]) / 1e6
    print(f"\noverall failures {nf}/{len(ok)} = {100 * nf / max(1, len(ok)):.0f}%")
    print(f"T: mean {T.mean():.1f} median {np.median(T):.0f} min {T.min()} max {T.max()}; successes mean T "
          f"{T[[e['success'] for e in ok]].mean():.1f}")
    print(f"per call (scorer only): median of per-episode medians {np.median(med):.3f} s, range {med.min():.3f}-"
          f"{med.max():.3f}; call-weighted mean {np.sum(mean * nc) / nc.sum():.3f} s")
    print(f"wall per episode: mean {W.mean():.1f} s median {np.median(W):.1f} min {W.min():.1f} max {W.max():.1f}; "
          f"total {W.sum() / 60:.1f} min; wall per policy step {W.sum() / T.sum():.3f} s; "
          f"non-policy time per step {(W.sum() - np.sum(mean * nc)) / T.sum():.3f} s")
    print(f"file MB: mean {mb.mean():.2f} min {mb.min():.2f} max {mb.max():.2f}; per 500-step failure "
          f"{np.mean([e['file_bytes'] / 1e6 for e in ok if e['T'] == 500]) if any(e['T'] == 500 for e in ok) else float('nan'):.2f}")
    print(f"peak torch alloc {max(e.get('cuda_max_alloc_mb', 0) for e in ok):.0f} MiB, reserved "
          f"{max(e.get('cuda_max_reserved_mb', 0) for e in ok):.0f} MiB")
    print(f"success-flag disagreements: {sum(bool(e['success']) != bool(e['env_success']) or e['cond_env_mismatch_steps'] for e in ok)}; "
          f"max post_row0_maxdiff {max(e['post_row0_maxdiff'] for e in ok):.2e}")


def rows(camp):
    camp = Path(camp)
    meta = json.load(open(camp / "meta.json"))
    from safetensors.numpy import load_file
    st = load_file(str(RUN / "models/pi0_libero_finetuned_v044/policy_postprocessor_step_0_unnormalizer_processor.safetensors"))
    mean, std = st["action.mean"].astype(np.float64), st["action.std"].astype(np.float64)
    W = defaultdict(float)
    agg = defaultdict(list)
    for e in sorted(eps(camp).values(), key=lambda e: (e["task_id"], e["init"])):
        if e.get("error"):
            continue
        z = np.load(camp / e["file"])
        tasks = [str(t) for t in z["tasks"]]
        req = json.loads(str(z["meta_json"]))["instruction"]
        ns = int(meta.get("n_samples", 4)); B = 2 + ns; er = len(meta.get("emb_rows", [0, 1]))
        assert tasks == [req, ""] + [req] * ns, tasks
        assert int(z["n_shared"]) == 2
        ct = z["call_t"]; C = z["chunks"].astype(np.float64); CE = z["chunks_env"].astype(np.float64)
        A = z["action"].astype(np.float64); emb = z["emb"].astype(np.float32)
        K = len(ct)
        assert C.shape == (K, B, 50, 7) and CE.shape == C.shape and emb.shape == (K, er, 4, 2048), (C.shape, emb.shape)
        assert np.all(np.diff(ct) == 5) and ct[0] == 0
        # executed = row 0: first min(5, T - t) actions of each call
        d_env, d_un = 0.0, 0.0
        for k, t in enumerate(ct):
            n = min(5, len(A) - t)
            d_env = max(d_env, np.abs(CE[k, 0, :n] - A[t:t + n]).max())
            d_un = max(d_un, np.abs(C[k, 0, :n] * std + mean - A[t:t + n]).max())
        W["exec_vs_chunks_env_row0 (fp16 stored)"] = max(W["exec_vs_chunks_env_row0 (fp16 stored)"], d_env)
        W["exec_vs_unnorm(chunks row0) (fp16 stored)"] = max(W["exec_vs_unnorm(chunks row0) (fp16 stored)"], d_un)
        for r in range(1, B):
            dd = np.sqrt(((C[:, 0] - C[:, r]) ** 2).mean((1, 2)))  # per call rms difference to row 0 (normalised)
            agg[f"rms(row0-row{r})"].append(dd)
        # alternative executed-row candidates: does any other row match the actions? (should not)
        for r in range(1, B):
            m = max(np.abs(CE[k, r, :min(5, len(A) - t)] - A[t:t + min(5, len(A) - t)]).max() for k, t in enumerate(ct))
            agg[f"exec_vs_row{r}_max"].append(np.array([m]))
        if er > 1:
            agg["emb_row1_tasktok_absmax"].append(np.array([np.abs(emb[:, 1, 2]).max()]))
        agg["emb_row0_tasktok_absmax_min"].append(np.array([np.abs(emb[:, 0, 2]).max(1).min()]))
        if er > 1:
            agg["emb_img_main row0-row1 rms"].append(np.sqrt(((emb[:, 0, 0] - emb[:, 1, 0]) ** 2).mean(1)))
            agg["emb_lang(all) row0-row1 rms"].append(np.sqrt(((emb[:, 0, 3] - emb[:, 1, 3]) ** 2).mean(1)))
        agg["emb vec2 vs vec3 row0 maxdiff"].append(np.array([np.abs(emb[:, 0, 2] - emb[:, 0, 3]).max()]))
        agg["emb_finite"].append(np.array([float(np.isfinite(emb).all())]))
    print(f"mode {meta.get('mode', 'full')}: {B} rows, emb rows {er}; episodes checked: all finished")
    print("max over episodes:")
    for k, v in W.items():
        print(f"  {k}: {v:.3e}")
    print("distribution over calls (normalised chunk space) / episodes:")
    for k, v in agg.items():
        v = np.concatenate(v)
        print(f"  {k:36s} median {np.median(v):.4g}  min {v.min():.4g}  max {v.max():.4g}  (n={len(v)})")


def features(camp):
    camp = Path(camp)
    from apdata import features as F
    for e in list(eps(camp).values())[:20]:
        if e.get("error"):
            continue
        z = np.load(camp / e["file"])
        C = np.asarray(z["chunks"], np.float32)
        f5 = F.chunk_features(C, r=5)
        f10 = F.chunk_features(C)  # default r = apdata.common.REPLAN = 10 (WRONG for pi0, shown for contrast)
        print(f"{e['key'][9:60]}|i{e['init']} K={C.shape[0]} shapes " +
              " ".join(f"{k}{tuple(v.shape)}" for k, v in f5.items()) +
              f" | tce r5 median {np.median(f5['tce'][1:]):.4f} vs r10 {np.median(f10['tce'][1:]):.4f}")
        try:
            F.episode_features(z)
            print("  episode_features: OK")
        except AssertionError as ex:
            print(f"  episode_features: AssertionError {ex}")
        break
    # check overlap logic numerically for one episode: C_{k-1}[5:] vs C_k[:45] are meant to describe the same steps
    e = [e for e in eps(camp).values() if not e.get("error")][0]
    z = np.load(camp / e["file"]); C = np.asarray(z["chunks"], np.float32)[:, 0]
    for r in (5, 10):
        tce = ((C[:-1, r:] - C[1:, :50 - r]) ** 2).mean((1, 2))
        print(f"  r={r}: median tce over calls {np.median(tce):.4f}")


def determinism(a, b):
    a, b = Path(a), Path(b)
    EA, EB = eps(a), eps(b)
    for k in EB:
        ea, eb = EA[k], EB[k]
        za, zb = np.load(a / ea["file"]), np.load(b / eb["file"])
        print(f"{k[9:70]} A: succ {ea['success']} T {ea['T']} dummy {ea.get('n_dummy_resets')} | B: succ {eb['success']} "
              f"T {eb['T']} dummy {eb.get('n_dummy_resets')} recreated {eb.get('env_recreated_for_reset_index')}")
        diffs = {}
        for f in sorted(set(za.files) | set(zb.files)):
            if f in ("infer_ms",):
                continue
            if f not in za.files or f not in zb.files:
                diffs[f] = "missing"; continue
            x, y = za[f], zb[f]
            if x.dtype.kind in "fiub" and y.dtype.kind in "fiub":
                if x.shape != y.shape:
                    diffs[f] = f"shape {x.shape} vs {y.shape}"
                else:
                    diffs[f] = float(np.nanmax(np.abs(x.astype(np.float64) - y.astype(np.float64)))) if x.size else 0.0
            else:
                diffs[f] = "equal" if np.array_equal(x, y) else "DIFFERENT"
        ma, mb = json.loads(str(za["meta_json"])), json.loads(str(zb["meta_json"]))
        diffs["meta_json(excl sw/sw_id/host)"] = "equal" if {k_: v for k_, v in ma.items() if k_ not in ("sw", "sw_id", "host")} == \
            {k_: v for k_, v in mb.items() if k_ not in ("sw", "sw_id", "host")} else "DIFFERENT"
        nz = {f: v for f, v in diffs.items() if v not in (0.0, "equal")}
        print("  key fields: " + "  ".join(f"{f} {diffs[f]}" for f in ["action", "chunks", "chunks_env", "emb", "sim_state",
                                                                           "call_state", "fixture_pos", "obj_pos_f32"]))
        print(f"  {len(diffs)} fields compared; nonzero / unequal: {nz if nz else 'none'}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"summary": summary, "rows": rows, "features": features, "determinism": determinism}[cmd](*sys.argv[2:])
