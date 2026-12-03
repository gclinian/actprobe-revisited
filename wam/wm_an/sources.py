"""[exp-an] Feature-set builders, one per data source. Each returns (episodes, meta) for convert.write_feature_set.

pi0_released : copy of the paper's released pi0 LIBERO-10 features (benchmarks/pi0_libero/data/metrics_logs).
smolvla_lw   : SmolVLA LIBERO-10 rollouts of the earlier run (READ-ONLY), merged valid sets campaign1_valid +
               campaign2_valid (10 tasks x 50 inits x 6 noise seeds = 3,000 keys).
pi05_lw      : pi0.5 LIBERO-10 rollouts of the earlier run, campaign6_valid (10 x 50 x 3 = 1,500 keys; 2 recorded
               rows per call, row 0 executed; H = 50, s = 5).
  Both "lw" (server-A) sets: episodes with gpu == "0" in episodes.jsonl are refused (hard rule; gpu taken from
  the record, never from the npz); a set is labelled complete only if every libero_10 key of the campaign plan(s)
  is present (meta.json "complete").
harness      : output of the world-model harness wm/rollout_lerobot.py ([exp-c3]): <dir>/episodes.jsonl (last record
               per key wins; records with "error" are skipped and counted) + <dir>/episodes/<key>.npz with
               chunk_env (C, H, 7) = env-space chunk and chunk_unnorm (C, H, 10) = un-normalised policy output
               (chunk_raw = normalised model output, not used). s = record n_action_steps; call_t asserted = k * s.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from wm_an import common as C
from wm_an.convert import features_from_chunks

LW = {
    "smolvla_lw": dict(dirs=[C.EARLIER / "data/smolvla_nominal/campaign1_valid",
                             C.EARLIER / "data/smolvla_nominal/campaign2_valid"],
                       s=10, H=50, rows=6, n_expected=3000, max_env_steps=500,
                       policy="SmolVLA (lerobot/smolvla_libero, LeRobot 0.7.0), earlier run 2026-11-17-actprobe"),
    # unselected good-GPU set: one GPU-1 rollout per campaign-6 key, assembled by scripts/wm_an_build_pi05_full.py
    "pi05_full": dict(list=C.DATA_AN / "pi05_full/list.jsonl", dirs=[C.EARLIER / "data/pi05_nominal/campaign6"],
                      s=5, H=50, rows=2, n_expected=1500, max_env_steps=500,
                      policy="pi0.5 (lerobot/pi05_libero_finetuned_v044, LeRobot 0.7.0, bf16), earlier run "
                             "2026-11-17-actprobe, all 1,500 campaign-6 keys, one good-GPU rollout per key"),
    "pi05_lw": dict(dirs=[C.EARLIER / "data/pi05_nominal/campaign6_valid"],
                    s=5, H=50, rows=2, n_expected=1500, max_env_steps=500,
                    policy="pi0.5 (lerobot/pi05_libero_finetuned_v044, LeRobot 0.7.0, bf16), earlier run "
                           "2026-11-17-actprobe"),
}
LW_TAGS = {   # feature-set tag -> (campaign, space); env6 = env-space without the gripper dimension
    "smolvla_lw": ("smolvla_lw", "env7"), "smolvla_lw_env6": ("smolvla_lw", "env6"),
    "pi05_lw": ("pi05_lw", "env7"), "pi05_lw_env6": ("pi05_lw", "env6"),
    "pi05_full": ("pi05_full", "env7"), "pi05_full_env6": ("pi05_full", "env6"),
    # overlap-restricted controls ("what if the VLA exposed only a short chunk"): TCE on overlap steps 0-7
    # (mse(prev[10:18], cur[0:8])) and ACM on the first 8 chunk steps; and TCE on overlap steps 8-39 (ACM unchanged)
    "smolvla_lw_ov8": ("smolvla_lw", "env7", "ov8"), "smolvla_lw_ov8_env6": ("smolvla_lw", "env6", "ov8"),
    "smolvla_lw_ovfar": ("smolvla_lw", "env7", "ovfar"),
}
VARIANTS = {None: dict(), "ov8": dict(tce_window=(0, 8), acm_steps=8), "ovfar": dict(tce_window=(8, 40))}
HARNESS = {   # known harness campaigns: tag stem -> directory
    "c3_smoke_A": "data/c3_smoke_A_nas16",
    "c3_smoke_B": "data/c3_smoke_B_nas8",
}
SPACES = {"env7": ("chunk_env", 7, "LIBERO env actions after the env post-processor (npz chunk_env), 7-D"),
          "raw10": ("chunk_unnorm", 10, "un-normalised policy output after the policy post-processor (npz "
                                        "chunk_unnorm), 10-D; NOT the normalised chunk_raw"),
          "env6": ("chunk_env", 6, "LIBERO env actions (npz chunk_env) WITHOUT the gripper dimension (dims 0-5 "
                                   "dropped before both features), 6-D")}
SPACE_DIMS = {"env7": None, "raw10": None, "env6": slice(0, 6)}


# ---------------------------------------------------------------------------------------------- pi0 released
def pi0_released():
    instr = C.task_instructions()
    eps = []
    for tid in range(10):
        p = C.OFFICIAL_DATA / "metrics_logs" / f"task_{tid}.jsonl"
        for row, e in enumerate(C.read_jsonl(p)):
            assert int(e["task_id"]) == tid
            assert C.norm_instr(e["task_description"]) == C.norm_instr(instr[f"task_{tid}"])
            e = dict(e)
            e.update(key=f"task_{tid}|ep{e['episode_id']}", init=int(e["episode_id"]), seed=0,
                     source="benchmarks/pi0_libero/data/metrics_logs (released with the paper)", loader_row=row)
            eps.append(e)
    meta = dict(policy="pi0 (openpi, released ActProbe features)", benchmark="LIBERO-10", H=50, s=5,
                action_space="LIBERO env actions, 7-D (delta EEF pos 3 + delta axis-angle 3 + gripper 1), "
                             "as dumped by the pi0 inference stack (extract_features.py docstring)",
                action_dim=7, max_env_steps=520, complete=True, length_env_recorded=False,
                origin=str(C.OFFICIAL_DATA / "metrics_logs"),
                note="steps copied verbatim (all 10 released features); TCE/ACM not recomputed (no raw chunks released). "
                     "init := episode_id (one episode per initial state), seed := 0. Env steps per episode are not "
                     "released: approximated as calls x s where needed.")
    return eps, meta


# ---------------------------------------------------------------------------------------------- server-A campaigns
def plan_keys(dirs):
    keys = set()
    for d in dirs:
        p = Path(d) / "plan.jsonl"
        if p.exists():
            keys |= {r["key"] for r in C.read_jsonl(p) if r.get("bench", "libero_10") == "libero_10"}
    return keys


def lw_records(tag):
    cfg = LW[tag]
    recs = []
    if "list" in cfg:          # assembled list (pi05_full): one record per key with _valid_dir = its source dir
        recs = [r for r in C.read_jsonl(cfg["list"]) if r.get("bench") == "libero_10"]
    for d in ([] if "list" in cfg else cfg["dirs"]):
        last = {}
        for r in C.read_jsonl(Path(d) / "episodes.jsonl"):
            if r.get("bench") != "libero_10":
                continue
            last[r["key"]] = dict(r, _valid_dir=str(d))
        recs += list(last.values())
    bad = [r["key"] for r in recs if str(r.get("gpu")) == "0"]
    assert not bad, f"{len(bad)} episodes with gpu == '0' in the valid sets: {bad[:3]}"
    assert all(str(r.get("gpu")) == "1" for r in recs), Counter(str(r.get("gpu")) for r in recs)
    assert len({r["key"] for r in recs}) == len(recs), "duplicate keys across valid sets"
    assert all(r.get("error") is None and r.get("success") is not None for r in recs)
    planned = plan_keys(cfg["dirs"])
    have = {r["key"] for r in recs}
    complete = bool(planned) and planned <= have and len(planned) == cfg["n_expected"]
    counts = dict(n=len(recs), n_planned=len(planned), n_expected=cfg["n_expected"], n_missing=len(planned - have),
                  complete=complete,
                  by_gpu=dict(Counter(str(r["gpu"]) for r in recs)),
                  by_source_dir=dict(Counter(r["source_dir"] for r in recs)),
                  by_valid_set=dict(Counter(Path(r["_valid_dir"]).name for r in recs)),
                  by_list_source=dict(Counter(r.get("_source", "-") for r in recs)),
                  by_seed=dict(sorted(Counter(int(r["seed"]) for r in recs).items())),
                  by_task_id=dict(sorted(Counter(int(r["task_id"]) for r in recs).items())),
                  success_ne_env_success=int(sum(bool(r["success"]) != bool(r["env_success"]) for r in recs)),
                  end_reason=dict(Counter(r["end_reason"] for r in recs)))
    return recs, counts


def _lw_one(args):
    r, s, H, rows, space, variant = args
    path = Path(r["_valid_dir"]) / r["file"]
    tgt = os.path.realpath(path)
    with np.load(path, allow_pickle=False) as z:
        m = json.loads(str(z["meta_json"]))
        ce = np.asarray(z["chunks_env"], np.float32)       # (K, rows, H, 7), row 0 = executed sample
        call_t = np.asarray(z["call_t"])
    assert m["key"] == r["key"] and int(m["replan"]) == s, r["key"]
    K = ce.shape[0]
    assert K == int(r["n_calls"]) and ce.shape[1:] == (rows, H, 7), (r["key"], ce.shape)
    assert np.array_equal(call_t, np.arange(K) * s), r["key"]
    c0 = ce[:, 0] if space == "env7" else ce[:, 0, :, :6]
    steps = features_from_chunks(list(c0), s, space, **VARIANTS[variant])
    return dict(key=r["key"], instruction=m["instruction"], steps=steps, K=K, target=tgt)


def lw_campaign(tag, workers=8):
    base, space, variant = (LW_TAGS[tag] + (None,))[:3]
    cfg = LW[base]
    recs, counts = lw_records(base)
    i2t = C.instruction_to_task()
    with ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(_lw_one, [(r, cfg["s"], cfg["H"], cfg["rows"], space, variant) for r in recs], chunksize=8))
    eps, tid_mismatch, src_mismatch = [], 0, 0
    for r, x in zip(recs, res):
        tid = int(i2t[C.norm_instr(x["instruction"])][5:])
        tid_mismatch += int(tid != int(r["task_id"]))
        src_mismatch += int(f"/{Path(r['source_dir']).name}/" not in x["target"])
        eps.append(dict(episode_id=int(r["seed"]) * 100 + int(r["init"]), task_id=tid,
                        task_description=C.task_instructions()[f"task_{tid}"], success=bool(r["success"]),
                        length=len(x["steps"]), steps=x["steps"], key=r["key"], init=int(r["init"]),
                        seed=int(r["seed"]), source=r["source_dir"], valid_set=Path(r["_valid_dir"]).name,
                        gpu=str(r["gpu"]), length_env=int(r["T"]), end_reason=r["end_reason"]))
    eps.sort(key=lambda e: (e["task_id"], e["seed"], e["init"]))
    counts.update(record_task_id_ne_instruction_task_id=tid_mismatch, symlink_target_not_in_source_dir=src_mismatch,
                  min_calls=int(min(e["length"] for e in eps)), n_below_5_calls=int(sum(e["length"] < 5 for e in eps)))
    meta = dict(policy=cfg["policy"], benchmark="LIBERO-10", H=cfg["H"], s=cfg["s"], executed_steps=cfg["s"],
                monitor_stride=0, action_dim=7 if space == "env7" else 6, space=space, channels=True,
                max_env_steps=cfg["max_env_steps"], complete=counts["complete"], length_env_recorded=True,
                n_planned=counts["n_planned"], n_present=counts["n"], variant=variant,
                **({} if variant is None else dict(tce_window=list(VARIANTS[variant]["tce_window"]),
                                                   acm_steps=VARIANTS[variant].get("acm_steps", cfg["s"]),
                                                   overlap=VARIANTS[variant]["tce_window"][1] - VARIANTS[variant]["tce_window"][0])),
                action_space="LIBERO env actions after the policy post-processor (npz field chunks_env, row 0 = "
                             "executed sample), " + ("7-D" if space == "env7" else "6-D: gripper dimension dropped"),
                origin=[str(d) for d in cfg["dirs"]], counts=counts,
                note="TCE/ACM recomputed with the official extract_features.compute_chunk_mse / compute_action_norm "
                     "on chunks_env[:, 0] (float16 stored, cast to float32). episode_id := seed*100 + init. "
                     "gpu taken from episodes.jsonl (never from the npz).")
    return eps, meta


def smolvla_lw(workers=8):
    return lw_campaign("smolvla_lw", workers)


def verify_lw(tag, eps, n=20, seed=0):
    """Compare our features with the earlier run's apdata.features.chunk_features (env space) on n episodes.
    chunk_features asserts 6 rows (SmolVLA layout); for other row counts row 0 is padded to 6 rows (only row 0
    enters tce / acm_exec)."""
    sys.dont_write_bytecode = True          # never write __pycache__ into the read-only earlier run
    if str(C.EARLIER / "src") not in sys.path:
        sys.path.insert(0, str(C.EARLIER / "src"))
    from apdata.features import chunk_features   # E/src/apdata/features.py
    base, space, variant = (LW_TAGS[tag] + (None,))[:3]
    cfg = LW[base]
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(eps), size=min(n, len(eps)), replace=False)
    recs = {r["key"]: r for r in lw_records(base)[0]}
    out = []
    for j in sorted(pick):
        e = eps[j]
        r = recs[e["key"]]
        with np.load(Path(r["_valid_dir"]) / r["file"], allow_pickle=False) as z:
            ce = np.asarray(z["chunks_env"], np.float32)
        if variant is not None:      # independent numpy reference for the overlap-restricted controls
            c0 = ce[:, 0, :, :6] if space == "env6" else ce[:, 0]
            wa, wb = VARIANTS[variant]["tce_window"]
            n_ = VARIANTS[variant].get("acm_steps", cfg["s"])
            sv = cfg["s"]
            rt = np.r_[0.0, [np.mean((c0[k - 1, sv + wa:sv + wb] - c0[k, wa:wb]) ** 2) for k in range(1, len(c0))]]
            ra = np.sqrt((c0[:, :n_] ** 2).mean((1, 2)))
            tce = np.array([s["chunk_mse"] for s in e["steps"]])
            acm = np.array([s["action_norm"] for s in e["steps"]])
            out.append(dict(key=e["key"], K=len(tce), tce_maxabs=float(np.abs(tce - rt).max()),
                            acm_maxabs=float(np.abs(acm - ra).max())))
            continue
        if ce.shape[1] != 6:
            ce = np.concatenate([ce, np.repeat(ce[:, :1], 6 - ce.shape[1], axis=1)], axis=1)
        if space == "env6":     # gripper zeroed in a 7-D copy: tce6 = tce7' * 7/6, acm6^2 = acm7'^2 * 7/6
            ce = ce.copy()
            ce[..., 6] = 0.0
        f = chunk_features(ce, r=cfg["s"])
        if space == "env6":
            f = dict(tce=f["tce"] * 7 / 6, acm_exec=np.sqrt(f["acm_exec"] ** 2 * 7 / 6))
        tce = np.array([s["chunk_mse"] for s in e["steps"]])
        acm = np.array([s["action_norm"] for s in e["steps"]])
        out.append(dict(key=e["key"], K=len(tce), tce_maxabs=float(np.abs(tce - f["tce"]).max()),
                        acm_maxabs=float(np.abs(acm - f["acm_exec"]).max())))
    return out


# ---------------------------------------------------------------------------------------------- harness adapter
def read_jsonl_tolerant(p):
    """Records of a jsonl that may be being appended to right now (an unparsable last line is skipped)."""
    out, bad = [], 0
    with open(p) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    return out, bad


def harness_records(root):
    root = Path(root)
    last, n_err = {}, 0
    rows, n_bad = read_jsonl_tolerant(root / "episodes.jsonl") if (root / "episodes.jsonl").exists() else ([], 0)
    for r in rows:
        last[r["key"]] = r
    recs = []
    for r in last.values():
        if r.get("error") is not None or r.get("success") is None:
            n_err += 1
            continue
        if str(r.get("host", "")) == os.environ.get("WM_FAULTY_GPU_HOST", "server-A"):  # [release] host name made configurable
            assert str(r.get("gpu_index", r.get("gpu"))) != "0", r["key"]      # the faulty-GPU rule
        recs.append(r)
    return recs, n_err, n_bad


def npz_path(root, key):
    return Path(root) / "episodes" / (key.replace("/", "__").replace("|", "__") + ".npz")


def harness_episode(args):
    """Detector stream = every recorded policy query in call order (executed and monitoring-only alike); detector
    stride = monitor_stride if > 0 else n_action_steps; call_t asserted = k * stride."""
    root, r, field, dims, space, vkw = args
    with np.load(npz_path(root, r["key"]), allow_pickle=False) as z:
        assert str(z["key"]) == r["key"]
        ch = np.asarray(z[field], np.float32)
        call_t = np.asarray(z["call_t"])
        executed = np.asarray(z["call_executed"], bool) if "call_executed" in z.files else np.ones(len(call_t), bool)
    if dims is not None:
        ch = ch[..., dims]
    na = int(r["n_action_steps"])
    ms = int(r.get("monitor_stride", 0) or 0)
    s = ms if ms > 0 else na
    K, H, d = ch.shape
    assert K == int(r["n_calls"]), (r["key"], ch.shape)
    assert np.array_equal(call_t, np.arange(K) * s), (r["key"], call_t[:6], s)
    if ms > 0:
        assert int(r["n_exec_calls"]) == int(executed.sum()) and int(r["n_shadow_calls"]) == int((~executed).sum())
    return dict(steps=features_from_chunks(list(ch), s, space, **vkw), H=H, s=s, na=na, ms=ms, K=K,
                n_exec=int(executed.sum()), D=d)


def plan_of(root):
    p = Path(root) / "plan.jsonl"
    return [r["key"] for r in C.read_jsonl(p)] if p.exists() else None


class SkipSpace(Exception):
    """A feature space that does not apply to this campaign (e.g. raw10 for a policy whose un-normalised output is
    already the 7-D env action)."""


def episodes_from_harness(root, space="env7", workers=8, variant=None):
    """Episodes + meta from one harness output directory or several (comma-separated / list; keys must not repeat
    across directories). Works on a campaign that is still being written (records present at read time; meta
    complete = all plan keys present, n_present / n_planned). variant: None or "ov8" (TCE on overlap positions 0-7,
    ACM on the first 8 chunk steps, as smolvla_lw_ov8)."""
    roots = [Path(x) for x in (root.split(",") if isinstance(root, str) else root)]
    roots = [x if x.is_absolute() else C.RUN / x for x in roots]
    field, D, desc = SPACES[space]
    recs, n_err, n_bad = [], 0, 0
    for rt in roots:
        rr, e1, b1 = harness_records(rt)
        recs += [dict(r, _root=str(rt)) for r in rr]
        n_err += e1
        n_bad += b1
    assert recs, f"no finished episodes in {roots}"
    assert len({r["key"] for r in recs}) == len(recs), "a key appears in more than one directory"
    if space == "raw10":
        with np.load(npz_path(recs[0]["_root"], recs[0]["key"]), allow_pickle=False) as z:
            cu, ce = np.asarray(z["chunk_unnorm"]), np.asarray(z["chunk_env"])
        if cu.shape[-1] != 10:
            same = cu.shape == ce.shape and np.array_equal(cu, ce)
            raise SkipSpace(f"chunk_unnorm is {cu.shape[-1]}-D" + (" and identical to chunk_env: the raw space IS the "
                                                                   "env space here" if same else ""))
    vkw = VARIANTS[variant]
    i2t = C.instruction_to_task()
    with ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(harness_episode, [(r["_root"], r, field, SPACE_DIMS[space], space, vkw) for r in recs]))
    for key in ["H", "s", "na", "ms", "D"]:
        assert len({x[key] for x in res}) == 1, (key, {x[key] for x in res})
    H, s, na, ms, Dd = res[0]["H"], res[0]["s"], res[0]["na"], res[0]["ms"], res[0]["D"]
    assert Dd == D
    eps, tid_mismatch = [], 0
    for r, x in zip(recs, res):
        tid = int(i2t[C.norm_instr(r["task_instruction"])][5:])       # mapping by instruction string
        tid_mismatch += int(tid != int(r["task_id"]))
        rt = Path(r["_root"])
        eps.append(dict(episode_id=int(r["seed"]) * 100 + int(r["init"]), task_id=tid,
                        task_description=C.task_instructions()[f"task_{tid}"], success=bool(r["success"]),
                        length=len(x["steps"]), steps=x["steps"], key=r["key"], init=int(r["init"]),
                        seed=int(r["seed"]), source=str(rt.relative_to(C.RUN)) if rt.is_relative_to(C.RUN)
                        else str(rt), gpu=str(r.get("gpu_index", r.get("gpu"))), host=r.get("host"),
                        length_env=int(r["n_env_steps"]), end_reason=r["end_reason"],
                        first_success_step=int(r.get("first_success_step", -1)), n_exec_calls=x["n_exec"],
                        n_shadow_calls=x["K"] - x["n_exec"], max_steps=int(r.get("max_steps", -1))))
    eps.sort(key=lambda e: (e["task_id"], e["seed"], e["init"]))
    plans = [plan_of(rt) for rt in roots]
    plan = None if any(p is None for p in plans) else [k for p in plans for k in p]
    have = {e["key"] for e in eps}
    n_planned = len(plan) if plan is not None else None
    complete = None if plan is None else set(plan) <= have
    r0 = recs[0]
    n_calls = sum(e["length"] for e in eps)
    n_exec = sum(e["n_exec_calls"] for e in eps)
    counts = dict(n=len(eps), n_planned=n_planned, n_missing=(len(set(plan) - have) if plan else None),
                  n_not_in_plan=(len(have - set(plan)) if plan else None), complete=complete,
                  n_error_records_skipped=n_err, n_unparsable_lines=n_bad,
                  by_task_id=dict(sorted(Counter(e["task_id"] for e in eps).items())),
                  by_seed=dict(sorted(Counter(e["seed"] for e in eps).items())),
                  by_end_reason=dict(Counter(e["end_reason"] for e in eps)),
                  by_host_gpu=dict(Counter(f"{e['host']}:{e['gpu']}" for e in eps)),
                  record_task_id_ne_instruction_task_id=tid_mismatch,
                  min_calls=int(min(e["length"] for e in eps)), n_below_5_calls=int(sum(e["length"] < 5 for e in eps)),
                  n_calls=n_calls, n_exec_calls=n_exec,
                  exec_vs_chunk_maxabs=float(max(float(r.get("exec_vs_chunk_maxabs", np.nan)) for r in recs)))
    meta = dict(policy=f"{r0.get('policy_type')} ({r0.get('policy_repo')} @ {str(r0.get('policy_revision'))[:12]}, "
                       f"{r0.get('dtype')}), harness record format of wm/rollout_lerobot.py",
                variant=variant, **({} if variant is None else dict(
                    tce_window=list(VARIANTS[variant]["tce_window"]), acm_steps=VARIANTS[variant].get("acm_steps"))),
                benchmark=str(r0.get("suite", "libero_10")).upper().replace("LIBERO_10", "LIBERO-10"),
                H=H, s=s, executed_steps=na, monitor_stride=ms, detector_stride=s,
                overlap=(H - s) if variant is None else (VARIANTS[variant]["tce_window"][1] - VARIANTS[variant]["tce_window"][0]),
                tce_defined=bool(H - s > 0), share_calls_executed=n_exec / n_calls,
                action_dim=D, action_space=desc, space=space, channels=True,
                max_env_steps=int(r0.get("max_steps", -1)), complete=complete, n_planned=n_planned,
                n_present=len(have & set(plan)) if plan is not None else len(eps), length_env_recorded=True,
                origin=",".join(str(x) for x in roots), counts=counts,
                note="Detector stream = every recorded policy query in call order (executed and monitoring-only "
                     f"alike), stride s = {s} env steps (monitor_stride {ms}, executed steps per chunk {na}); "
                     "TCE/ACM with the official extract_features.compute_chunk_mse / compute_action_norm "
                     f"({field}{', dims 0-5' if space == 'env6' else ''}); call_t asserted = k*s. "
                     + ("Completeness vs plan.jsonl." if plan is not None else "No plan.jsonl: completeness unknown."))
    return eps, meta


def verify_harness(root, eps, space, s, variant=None):
    """Cross-check: against [exp-c3]'s own per-episode features (wm/c3_smoke_summary.episode_features: per-call
    chunk_mse series over ALL recorded calls with replan = s) for env7 / raw10; for env6 and the overlap-restricted
    variants an independent numpy computation. The npz of each episode is found from its `source` directory."""
    sys.path.insert(0, str(C.REPO))
    from wm.c3_smoke_summary import episode_features
    out = []
    for e in eps:
        src = Path(e["source"])
        f = npz_path(src if src.is_absolute() else C.RUN / src, e["key"])
        tce = np.array([x["chunk_mse"] for x in e["steps"]])
        acm = np.array([x["action_norm"] for x in e["steps"]])
        if space == "env6" or variant is not None:
            z = np.load(f)
            ch = (z["chunk_env"] if space != "raw10" else z["chunk_unnorm"]).astype(np.float32)
            if space == "env6":
                ch = ch[..., :6]
            H = ch.shape[1]
            wa, wb = VARIANTS[variant]["tce_window"] if variant else (0, H - s)
            n_ = VARIANTS[variant].get("acm_steps", s) if variant else s
            rt = np.r_[0.0, [np.mean((ch[k - 1, s + wa:s + wb] - ch[k, wa:wb]) ** 2) for k in range(1, len(ch))]] \
                if H > s else np.zeros(len(ch))
            ra = np.sqrt((ch[:, :n_] ** 2).mean((1, 2)))
            out.append(dict(key=e["key"], series_maxabs=float(np.abs(tce - rt).max()),
                            acm_maxabs=float(np.abs(acm - ra).max()), against="numpy"))
            continue
        tag = {"env7": "env7", "raw10": "un10"}[space]
        ref = episode_features(f, s)
        out.append(dict(key=e["key"],
                        series_maxabs=float(np.abs(tce - np.array(ref[f"chunk_mse_{tag}_series"])).max()),
                        acm_mean_diff=float(abs(acm.mean() - ref[f"action_norm_{tag}"])), against="exp-c3"))
    return out


def verify_monitor(mon_dir, plain_dir):
    """The executed-only sub-stream of a monitoring run must give exactly the chunks of the plain run (same keys)."""
    mon_dir, plain_dir = (Path(d) if Path(d).is_absolute() else C.RUN / d for d in (mon_dir, plain_dir))
    rm, _, _ = harness_records(mon_dir)
    rp = {r["key"]: r for r in harness_records(plain_dir)[0]}
    out = []
    for r in rm:
        if r["key"] not in rp:
            continue
        zm, zp = np.load(npz_path(mon_dir, r["key"])), np.load(npz_path(plain_dir, r["key"]))
        ex = zm["call_executed"]
        row = dict(key=r["key"], n_calls_mon=int(len(ex)), n_exec_mon=int(ex.sum()), n_calls_plain=int(len(zp["call_t"])),
                   call_t_equal=bool(np.array_equal(zm["call_t"][ex], zp["call_t"])),
                   actions_identical=bool(np.array_equal(zm["action"], zp["action"])),
                   md5_equal=r.get("actions_md5") == rp[r["key"]].get("actions_md5"))
        for f in ["chunk_env", "chunk_unnorm", "chunk_raw"]:
            a, b = zm[f][ex], zp[f]
            row[f"{f}_identical"] = bool(a.shape == b.shape and np.array_equal(a, b))
            row[f"{f}_maxabs"] = float(np.abs(a - b).max()) if a.shape == b.shape else float("nan")
        out.append(row)
    return out


BUILDERS = {"pi0_released": pi0_released, **{t: (lambda t=t: lw_campaign(t)) for t in LW_TAGS}}
