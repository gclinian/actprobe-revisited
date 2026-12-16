"""Self-tests of the one-update monitor U (phase 2, addendum B1 and B7; EXPLORATORY) and the time-order check.

  # B1 time order on a sample of episodes of both campaigns (CPU, read-only)
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/ou_selftest.py timeorder --n-per-campaign 20 --out-json <dir>/timeorder.json
  # model tests on the real inputs (GPU picked by tools/gpu_status.sh; about 2,000 MiB)
  $COMP_PY -B complementarity/scripts/ou_selftest.py model --trained <pt>[,<pt>...] --out-json <dir>/selftest.json
  # evaluation code on synthetic scores only (CPU)
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/ou_selftest.py evalsynth --out-json <dir>/selftest_eval.json
  # X2c label schemes of the shuffled-label diagnosis (CPU; NOT pre-specified)
  CUDA_VISIBLE_DEVICES="" $COMP_PY -B complementarity/scripts/ou_selftest.py labels --out-json <dir>/selftest_labels.json

Model tests (no test-scene AUROC, pair value, log loss or contrast of U is computed anywhere here):
  params       U = MonitorLSTM with the M7 slots, 954,241 parameters, state dict identical in names and shapes to a
               trained phase-1 M7.
  equiv        (a, B7) eval mode, V0 in the fresh slot: fresh score == stale score, max |diff| <= 1e-6, all 3,000
               episodes, c = 13 and 25; random initialisation, a trained phase-1 M7 network (same architecture) and
               the trained U given with --trained.
  stepped      (b) stale stream stepped one call at a time == one-shot MonitorLSTM forward on the same M6-style inputs.
  perturb      (c) the fresh output of call t depends on no frame other than V0 and V_t; the stale stream reads no
               current frame; inputs of later calls change nothing at earlier calls.
  grad_last    (d) variant 'last': d loss / d (fresh input) is exactly 0 at every call except c-1 (and there only for
               episodes with L >= c); variant 'every': nonzero at every call.
  no_test      (e, B7) train / val / test cells disjoint for every fold; labels handed to the fit are NaN on every test
               episode; fitting with every test-scene input set to NaN gives finite parameters, statistics and
               validation loss; a split whose fit indices include a test cell is refused.
  determinism  (f) the same (seed, fold, c, configuration) trained twice: identical weights and scores.
  shuffle      (g) the shuffled fit labels equal those of the phase-1 shuffled-label runs for the same (fold, seed):
               y_fit_sha against the model files of rq3/runs/negctl_M6M7.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):     # shared servers: cap BLAS threads
    os.environ.setdefault(_v, "4")

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

from comp import rq3_data as RD

HERE = Path(__file__).resolve().parent


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def write_json(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))


# ================================================================================================================
# B1 time order
def cmd_timeorder(a):
    """Read-only check on a sample of episode files of campaign1_valid and campaign2_valid:
      call_t[i] = 10 i (one policy call every 10 env steps);
      A_t (dataset) == chunks_env[t, 0] flattened; its first k = min(10, T - call_t) steps == the recorded executed
        actions action[call_t : call_t + k]; steps k..49 are the plan as issued (compared with what was executed later);
      P_t (dataset) == call_state[t]; for t >= 1 call_state[t] == the observation returned by env.step(action[call_t-1])
        (eef[call_t-1], axis-angle of eef_quat[call_t-1], grip[call_t-1]); it differs from the state after the call's
        own first action (eef[call_t]);
      V_t: the feature and frame files carry call_t equal to the episode's; the renderer reproduced, together with the
        frames, the proprioception the policy received (frames/manifest.jsonl: pos / grip / rot errors, no anchoring)."""
    from comp import data as CD
    from comp.render import quat2axisangle
    rng = np.random.default_rng(20261216)
    root = CD.audit_root() / "data" / "smolvla_nominal"
    work = RD.work_dir()
    d = RD.load_dataset()
    kix = d.key_index()
    man = {}
    with open(work / "frames" / "manifest.jsonl") as f:
        for line in f:
            r = json.loads(line)
            man[r["key"]] = r
    out = dict(sample_seed=20261216, campaigns={}, episodes=[])
    for camp in ("campaign1_valid", "campaign2_valid"):
        meta = json.loads((root / camp / "meta.json").read_text())
        recs = []
        with open(root / camp / "episodes.jsonl") as f:
            for line in f:
                r = json.loads(line)
                if not r.get("error") and r["key"] in kix:
                    recs.append(r)
        pick = rng.choice(len(recs), size=min(a.n_per_campaign, len(recs)), replace=False)
        out["campaigns"][camp] = dict(n_listed_in_dataset=len(recs), n_sampled=len(pick), replan=meta.get("replan"),
                                      settle_steps=meta.get("settle_steps"), row_layout_0=str(meta.get("row_layout"))[:60],
                                      seeds=meta.get("seeds"))
        for j in sorted(pick.tolist()):
            r = recs[j]
            i = kix[r["key"]]
            with np.load(root / camp / r["file"], allow_pickle=False) as z:
                ct, act, ch, cs = z["call_t"], z["action"], z["chunks_env"], z["call_state"]
                eef, grip, quat = z["eef"], z["grip"], z["eef_quat"]
                em = json.loads(str(z["meta_json"]))
            n, T = len(ct), len(act)
            m = min(n, RD.T_MAX)
            e = dict(key=r["key"], campaign=camp, n_calls=n, T=T, success=bool(r["success"]),
                     replan=em.get("replan"), step_alignment=em.get("step_alignment"),
                     call_t_every_10=bool(np.array_equal(ct, 10 * np.arange(n))))
            # A: executed head and planned tail
            head, k_list, tail_vs_exec = 0.0, [], []
            for t in range(n):
                k = int(min(10, T - ct[t]))
                k_list.append(k)
                head = max(head, float(np.abs(ch[t, 0, :k].astype(np.float64) - act[ct[t]:ct[t] + k]).max()))
                k2 = int(min(50, T - ct[t]))
                if k2 > 10:   # the plan's steps 10.. vs the actions executed at those steps (issued by later calls)
                    tail_vs_exec.append(float(np.abs(ch[t, 0, 10:k2].astype(np.float64) - act[ct[t] + 10:ct[t] + k2]).max()))
            e.update(A_head_vs_executed_maxdiff=head, executed_steps_per_call=sorted(set(k_list)),
                     n_calls_with_10_executed=int(sum(k == 10 for k in k_list)),
                     A_tail_vs_later_executed_maxdiff_min=float(min(tail_vs_exec)) if tail_vs_exec else None,
                     A_tail_vs_later_executed_maxdiff_median=float(np.median(tail_vs_exec)) if tail_vs_exec else None,
                     n_calls_tail_equal_to_later_executed=int(sum(x <= 1e-3 for x in tail_vs_exec)),
                     dataset_A_equal=bool(np.array_equal(d.A[i, :m], ch[:m, 0].reshape(m, -1).astype(np.float16))),
                     dataset_P_equal=bool(np.array_equal(d.P[i, :m], cs[:m].astype(np.float32))))
            # P: the observation of the step before the call
            pe, ge, re_, after = 0.0, 0.0, 0.0, []
            for t in range(1, n):
                s = ct[t] - 1
                pe = max(pe, float(np.abs(cs[t, :3] - eef[s]).max()))
                ge = max(ge, float(np.abs(cs[t, 6:8] - grip[s]).max()))
                re_ = max(re_, float(np.abs(cs[t, 3:6] - quat2axisangle(quat[s].astype(np.float64))).max()))
                if ct[t] < T:
                    after.append(float(np.abs(cs[t, :3] - eef[ct[t]]).max()))
            e.update(P_vs_obs_before_call_pos_maxdiff=pe, P_vs_obs_before_call_grip_maxdiff=ge,
                     P_vs_obs_before_call_axisangle_maxdiff=re_,
                     P_vs_state_after_first_action_pos_median=float(np.median(after)) if after else None)
            # V: feature / frame files of the same calls, renderer reproduction of the policy's proprioception
            stem = RD.episode_stem(r["key"])
            with np.load(work / "feats" / "dinov3_vitb16" / f"{stem}.npz", allow_pickle=False) as z:
                fct = z["call_t"]
                fci = z["call_idx"]
            with np.load(work / "frames" / f"{stem}.npz", allow_pickle=False) as z:
                rct = z["call_t"]
            mr = man[r["key"]]
            e.update(V_feat_call_t_equal=bool(np.array_equal(fct, ct[:m]) and np.array_equal(fci, np.arange(m))),
                     V_frame_call_t_equal=bool(np.array_equal(rct, ct[:m])),
                     V_render_pos_err_max=mr["pos_err_max"], V_render_grip_err_max=mr["grip_err_max"],
                     V_render_rot_err_max=mr["rot_err_max"], V_render_n_anchored=mr["n_anchored"],
                     V_render_sample_substeps=mr.get("sample_substeps"))
            out["episodes"].append(e)
    E = out["episodes"]
    # whole-population facts from the manifest (all 3,000 episodes)
    allm = [man[k] for k in d.keys]
    s = dict(
        n_episodes=len(E),
        n_campaign1=sum(x["campaign"] == "campaign1_valid" for x in E),
        n_campaign2=sum(x["campaign"] == "campaign2_valid" for x in E),
        n_calls_checked=int(sum(x["n_calls"] for x in E)),
        call_t_every_10_all=all(x["call_t_every_10"] for x in E),
        replan_10_all=all(x["replan"] == 10 for x in E),
        A_head_vs_executed_maxdiff=max(x["A_head_vs_executed_maxdiff"] for x in E),
        executed_steps_per_call=sorted({k for x in E for k in x["executed_steps_per_call"]}),
        A_tail_vs_later_executed_maxdiff_min=min(x["A_tail_vs_later_executed_maxdiff_min"] for x in E
                                                 if x["A_tail_vs_later_executed_maxdiff_min"] is not None),
        A_tail_vs_later_executed_median_of_medians=float(np.median([x["A_tail_vs_later_executed_maxdiff_median"]
                                                                    for x in E if x["A_tail_vs_later_executed_maxdiff_median"] is not None])),
        n_calls_tail_equal_to_later_executed=int(sum(x["n_calls_tail_equal_to_later_executed"] for x in E)),
        dataset_A_equal_all=all(x["dataset_A_equal"] for x in E),
        dataset_P_equal_all=all(x["dataset_P_equal"] for x in E),
        P_vs_obs_before_call_pos_maxdiff=max(x["P_vs_obs_before_call_pos_maxdiff"] for x in E),
        P_vs_obs_before_call_grip_maxdiff=max(x["P_vs_obs_before_call_grip_maxdiff"] for x in E),
        P_vs_obs_before_call_axisangle_maxdiff=max(x["P_vs_obs_before_call_axisangle_maxdiff"] for x in E),
        P_vs_state_after_first_action_pos_median=float(np.median([x["P_vs_state_after_first_action_pos_median"]
                                                                  for x in E if x["P_vs_state_after_first_action_pos_median"] is not None])),
        V_feat_call_t_equal_all=all(x["V_feat_call_t_equal"] for x in E),
        V_frame_call_t_equal_all=all(x["V_frame_call_t_equal"] for x in E),
        V_render_pos_err_max_sample=max(x["V_render_pos_err_max"] for x in E),
        manifest_all3000_pos_err_max=max(m_["pos_err_max"] for m_ in allm),
        manifest_all3000_grip_err_max=max(m_["grip_err_max"] for m_ in allm),
        manifest_all3000_rot_err_max=max(m_["rot_err_max"] for m_ in allm),
        manifest_all3000_n_anchored=int(sum(m_["n_anchored"] for m_ in allm)),
        manifest_all3000_sample_substeps=sorted({x for m_ in allm for x in (m_.get("sample_substeps") or [])}),
    )
    s["pass"] = bool(s["call_t_every_10_all"] and s["replan_10_all"] and s["A_head_vs_executed_maxdiff"] <= 1e-3
                     and s["dataset_A_equal_all"] and s["dataset_P_equal_all"]
                     and s["P_vs_obs_before_call_pos_maxdiff"] == 0.0 and s["P_vs_obs_before_call_grip_maxdiff"] == 0.0
                     and s["P_vs_obs_before_call_axisangle_maxdiff"] <= 1e-5
                     and s["V_feat_call_t_equal_all"] and s["V_frame_call_t_equal_all"]
                     and s["manifest_all3000_pos_err_max"] <= 1e-4 and s["manifest_all3000_n_anchored"] == 0)
    out["summary"] = s
    log(json.dumps(s, indent=1))
    write_json(a.out_json, out)
    if not s["pass"]:
        sys.exit("time-order check FAILED")


# ================================================================================================================
# model tests
def cmd_model(a):
    import torch
    from comp import one_update as OU, rq3_train as RT
    from comp.rq3_models import MonitorLSTM, arch_signature, n_params
    RT.setup_torch(a.threads)
    device = "cuda" if (torch.cuda.is_available() and os.environ.get("CUDA_VISIBLE_DEVICES")) else "cpu"
    if torch.cuda.is_available() and not os.environ.get("CUDA_VISIBLE_DEVICES"):
        sys.exit("CUDA_VISIBLE_DEVICES is not set (use \"\" for CPU)")
    t00 = time.time()
    d = RD.load_dataset(None, RD.vis_path("dinov3_vitb16"), mmap_vis=False)
    dd = RT.DevData(d, device, True)
    sp0 = RD.make_split(d, 0)
    res = dict(device=device, gpu=torch.cuda.get_device_name(0) if device == "cuda" else None, tests={})
    T = res["tests"]
    rq3_md = RD.default_root() / "runs" / "main" / "models"
    # a trained phase-1 M7 network (same architecture): the selected configuration of c = 25, fold 0, seed 0
    cfg7, _, _ = RT.select_config(rq3_md, "lstm", "M7", 25, 0, 0)
    p7 = rq3_md / f"{RT.model_id('lstm', 'M7', 25, 0, 0, cfg7)}.pt"

    def rand_model(c=25, variant="every", seed=0):
        torch.manual_seed(seed)
        m = OU.new_model(d.n_tasks).to(device)
        m.set_stats(OU.ou_stats(dd, sp0.train, c, variant))
        return m.eval()

    models = [("random init (stats from fold-0 training episodes)", rand_model())]
    models.append((f"trained phase-1 M7 network ({p7.stem})", OU.load_model(p7, device)[0]))
    for p in strs(a.trained):
        models.append((f"trained U ({Path(p).stem})", OU.load_model(p, device)[0]))

    # params -------------------------------------------------------------------------------------------------
    ck = torch.load(p7, map_location="cpu", weights_only=False)
    m7 = MonitorLSTM(ck["dims"], ck["n_tasks"])
    u = OU.new_model(d.n_tasks)
    T["params"] = dict(n_params_U=n_params(u), expected=OU.N_PARAMS, same_state_dict_as_phase1_M7=
                       arch_signature(u) == arch_signature(m7), slots=u.slots,
                       pass_=bool(n_params(u) == OU.N_PARAMS and arch_signature(u) == arch_signature(m7)))
    log(T["params"])

    # (a) equivalence and (b) stepped == one-shot --------------------------------------------------------------
    allidx = np.arange(d.N)
    eq_rows, st_rows = [], []
    for name, m in models:
        for c in (13, 25):
            st, fr = OU.score_ou(m, dd, allidx, c, mode="v0")
            ok = np.isfinite(st)
            assert np.array_equal(ok, np.isfinite(fr))
            mx_s = float(np.abs(fr[ok] - st[ok]).max())
            # logits and one-shot forward
            mxl, mx1, mx1s = 0.0, 0.0, 0.0
            with torch.no_grad():
                for s in range(0, d.N, 512):
                    ii = torch.as_tensor(allidx[s:s + 512], device=device)
                    x, fv, sh, mk = OU.inputs(dd, ii, c, "v0")
                    sl, fl = OU.forward_ou(m, x, fv, sh)
                    one = m(x, sh)                       # one-shot MonitorLSTM forward, M6-style inputs
                    mk = mk > 0
                    mxl = max(mxl, float((fl - sl).abs()[mk].max()))
                    mx1 = max(mx1, float((one - sl).abs()[mk].max()))
                    mx1s = max(mx1s, float((torch.sigmoid(one) - torch.sigmoid(sl)).abs()[mk].max()))
            eq_rows.append(dict(model=name, c=c, max_abs_diff_score=mx_s, max_abs_diff_logit=mxl, n_values=int(ok.sum()),
                                pass_=bool(mx_s <= 1e-6)))
            st_rows.append(dict(model=name, c=c, max_abs_diff_logit=mx1, max_abs_diff_score=mx1s,
                                pass_=bool(mx1s <= 1e-6)))
            log(eq_rows[-1])
            log(st_rows[-1])
    T["equiv"] = dict(rows=eq_rows, criterion="eval mode, V0 in the fresh slot: max |fresh - stale| of the score <= 1e-6",
                      pass_=all(r["pass_"] for r in eq_rows))
    T["stepped"] = dict(rows=st_rows, criterion="stale stream (stepped) vs one-shot MonitorLSTM forward on the same "
                                                "M6-style inputs: max |diff| of the score <= 1e-6 (logit diff reported)",
                        pass_=all(r["pass_"] for r in st_rows))

    # (c) perturbation ------------------------------------------------------------------------------------------
    g = torch.Generator(device="cpu").manual_seed(7)
    pr_rows = []
    for name, m in models[:2]:
        c = 25
        tr25 = sp0.train[np.minimum(d.n_calls[sp0.train], 25) >= 25]          # training episodes only
        ii = torch.as_tensor(tr25[:64], device=device)
        with torch.no_grad():
            x, fv, sh, mk = OU.inputs(dd, ii, c)
            s0, f0 = OU.forward_ou(m, x, fv, sh)
            for s_ in (1, 12, 24):
                fv2 = fv.clone().float()
                fv2[:, s_] += 3.0 * torch.randn(fv2[:, s_].shape, generator=g).to(device)
                s1, f1 = OU.forward_ou(m, x, fv2, sh)
                other = [t for t in range(c) if t != s_]
                pr_rows.append(dict(model=name, test=f"fresh-slot frame of call {s_} perturbed",
                                    stale_max_change=float((s1 - s0).abs().max()),
                                    fresh_other_calls_max_change=float((f1[:, other] - f0[:, other]).abs().max()),
                                    fresh_same_call_max_change=float((f1[:, s_] - f0[:, s_]).abs().max())))
            # current frames (calls >= 1) of the data perturbed: stale inputs must not change at all
            Vsave = dd.V
            dd.V = Vsave.clone()
            dd.V[ii, 1:] += (3.0 * torch.randn(dd.V[ii, 1:].shape, generator=g, dtype=torch.float32)).to(device, dd.V.dtype)
            x2, fv2, sh2, _ = OU.inputs(dd, ii, c)
            s2, f2 = OU.forward_ou(m, x2, fv2, sh2)
            stale_inputs_same = all(bool(torch.equal(x[k], x2[k])) for k in x)
            dd.V = Vsave
            pr_rows.append(dict(model=name, test="frames of calls 1..24 perturbed in the data",
                                stale_inputs_identical=stale_inputs_same, stale_max_change=float((s2 - s0).abs().max()),
                                fresh_call0_max_change=float((f2[:, 0] - f0[:, 0]).abs().max()),
                                fresh_calls_1_on_min_change=float((f2[:, 1:] - f0[:, 1:]).abs().amax(0).min())))
            # later calls' A and P perturbed: nothing at earlier calls changes
            for s_ in (5, 15):
                x3 = {k: v.clone().float() for k, v in x.items()}
                for k in ("A", "P"):
                    x3[k][:, s_ + 1:] += 3.0 * torch.randn(x3[k][:, s_ + 1:].shape, generator=g).to(device)
                fv3 = fv.clone().float()
                fv3[:, s_ + 1:] += 3.0
                s3, f3 = OU.forward_ou(m, x3, fv3, sh)
                pr_rows.append(dict(model=name, test=f"A, P and fresh frames of calls > {s_} perturbed",
                                    stale_calls_upto_max_change=float((s3[:, :s_ + 1] - s0[:, :s_ + 1]).abs().max()),
                                    fresh_calls_upto_max_change=float((f3[:, :s_ + 1] - f0[:, :s_ + 1]).abs().max()),
                                    later_calls_min_change=float((s3[:, s_ + 1:] - s0[:, s_ + 1:]).abs().amax(0).min())))
            # V0 perturbed: both branches change (sanity)
            x4 = {k: v.clone().float() for k, v in x.items()}
            x4["V0"] += 3.0
            x4["Vt"] += 3.0
            s4, f4 = OU.forward_ou(m, x4, fv, sh)
            pr_rows.append(dict(model=name, test="V0 perturbed (both slots of the stale stream)",
                                stale_min_change=float((s4 - s0).abs().amax(1).min()),
                                fresh_min_change=float((f4 - f0).abs().amax(1).min())))
    ok_c = True
    for r in pr_rows:
        if "fresh-slot frame" in r["test"]:
            ok_c &= r["stale_max_change"] == 0.0 and r["fresh_other_calls_max_change"] <= 1e-6 \
                and r["fresh_same_call_max_change"] > 1e-4
        elif "in the data" in r["test"]:
            ok_c &= r["stale_inputs_identical"] and r["stale_max_change"] == 0.0 and r["fresh_call0_max_change"] == 0.0 \
                and r["fresh_calls_1_on_min_change"] > 0
        elif "later" in r["test"] or ">" in r["test"]:
            ok_c &= r["stale_calls_upto_max_change"] <= 1e-6 and r["fresh_calls_upto_max_change"] <= 1e-6 \
                and r["later_calls_min_change"] > 0
        else:
            ok_c &= r["stale_min_change"] > 0 and r["fresh_min_change"] > 0
    T["perturb"] = dict(rows=pr_rows, pass_=bool(ok_c))
    log(T["perturb"])

    # (d) gradient wrt the fresh input ---------------------------------------------------------------------------
    gr_rows = []
    m = models[1][1]
    for c in (13, 25):
        Ltr = np.minimum(d.n_calls[sp0.train], 25)                              # training episodes only
        ii = torch.as_tensor(np.concatenate([sp0.train[Ltr >= c][:48], sp0.train[Ltr < c][:16]]), device=device)
        y = torch.as_tensor(d.fail[ii.cpu().numpy()], dtype=torch.float32, device=device)
        for variant in ("last", "every"):
            x, fv, sh, mk = OU.inputs(dd, ii, c)
            fvg = fv.clone().float().requires_grad_(True)
            # eval mode (no dropout); cuDNN refuses an RNN backward in eval mode, so the native kernel is used here
            with torch.backends.cudnn.flags(enabled=False):
                st, fr = OU.forward_ou(m, x, fvg, sh)
                ws, wf = OU.loss_weights(variant, dd.L[ii], c)
                s_, n_ = OU.loss_sums(st, fr, y, ws, wf)
                (s_ / n_).backward()
            gn = fvg.grad.abs().sum(-1)                            # (B, c)
            has = (dd.L[ii] >= c)
            per_call = gn.sum(0).cpu().numpy()
            gr_rows.append(dict(variant=variant, c=c, n_episodes=len(ii), n_with_L_ge_c=int(has.sum()),
                                grad_abs_sum_calls_before_last=float(per_call[:c - 1].sum()),
                                grad_abs_sum_last_call=float(per_call[c - 1]),
                                grad_last_call_episodes_L_lt_c=float(gn[~has, c - 1].sum()),
                                n_calls_with_zero_grad=int((per_call == 0).sum())))
    ok_d = all((r["grad_abs_sum_calls_before_last"] == 0.0 and r["grad_abs_sum_last_call"] > 0
                and r["grad_last_call_episodes_L_lt_c"] == 0.0) if r["variant"] == "last"
               else r["n_calls_with_zero_grad"] == 0 for r in gr_rows)
    T["grad_last"] = dict(rows=gr_rows, note="labels used only as BCE targets of a gradient test, no fitting, no score",
                          pass_=bool(ok_d))
    log(T["grad_last"])

    # (e) no test labels, no test scenes -------------------------------------------------------------------------
    rows = []
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        cells = [set(sp.train_cells.tolist()), set(sp.val_cells.tolist()), set(sp.test_cells.tolist())]
        y0 = RD.fit_labels(d, sp)
        y1 = RD.fit_labels(d, sp, shuffle=True, seed=0)
        refused = False
        try:
            sp.assert_fit_indices(np.concatenate([sp.train, sp.test[:1]]), d.cell_id)
        except AssertionError:
            refused = True
        rows.append(dict(fold=f, n_train_cells=len(cells[0]), n_val_cells=len(cells[1]), n_test_cells=len(cells[2]),
                         disjoint=not (cells[0] & cells[1] or cells[0] & cells[2] or cells[1] & cells[2]),
                         union_500=len(cells[0] | cells[1] | cells[2]) == 500,
                         test_labels_nan=bool(np.isnan(y0[sp.test]).all() and np.isnan(y1[sp.test]).all()),
                         fit_labels_finite=bool(np.isfinite(y0[sp.train]).all() and np.isfinite(y0[sp.val]).all()),
                         fit_labels_true=bool(np.array_equal(y0[sp.train], d.fail[sp.train])),
                         test_cell_in_fit_refused=refused))
    # fit with every test-scene input NaN (fold 0, both variants, 2 epochs)
    ddn = RT.DevData(d, device, True)
    te = torch.as_tensor(sp0.test, device=device)
    ddn.A[te] = float("nan")
    ddn.P[te] = float("nan")
    ddn.V[te] = float("nan")
    nan_rows = []
    for variant in ("every", "last"):
        mdl, info = OU.fit_ou(ddn, d, sp0, RD.fit_labels(d, sp0), variant, 25, 1e-3, 1e-4, 0, max_epochs=2)
        finite = all(bool(torch.isfinite(p).all()) for p in mdl.state_dict().values())
        nan_rows.append(dict(variant=variant, params_and_stats_finite=finite, val_loss=info["val_loss"],
                             val_loss_finite=bool(np.isfinite(info["val_loss"]))))
    del ddn
    try:
        bad = RD.fit_labels(d, sp0)
        bad[sp0.test] = d.fail[sp0.test]
        OU.fit_ou(dd, d, sp0, bad, "every", 25, 1e-3, 1e-4, 0, max_epochs=1)
        refused_labels = False
    except AssertionError:
        refused_labels = True
    T["no_test"] = dict(folds=rows, nan_test_inputs_fit=nan_rows, unhidden_test_labels_refused=refused_labels,
                        pass_=bool(all(all(v for k, v in r.items() if k not in ("fold",) and not k.startswith("n_"))
                                       for r in rows) and all(r["params_and_stats_finite"] and r["val_loss_finite"]
                                                              for r in nan_rows) and refused_labels))
    log(T["no_test"])

    # (f) determinism -------------------------------------------------------------------------------------------
    y = RD.fit_labels(d, sp0)
    runs = []
    for rep in range(2):
        mdl, info = OU.fit_ou(dd, d, sp0, y, "every", 25, 1e-3, 1e-4, 0, max_epochs=a.det_epochs)
        stv, frv = OU.score_ou(mdl, dd, allidx, 25)
        runs.append(({k: v.detach().cpu().clone() for k, v in mdl.state_dict().items()}, stv, frv, info["val_loss"]))
    mdl2, _ = OU.fit_ou(dd, d, sp0, y, "every", 25, 1e-3, 1e-4, 1, max_epochs=a.det_epochs)
    same_w = all(torch.equal(runs[0][0][k], runs[1][0][k]) for k in runs[0][0])
    same_s = bool(np.array_equal(runs[0][1], runs[1][1], equal_nan=True) and
                  np.array_equal(runs[0][2], runs[1][2], equal_nan=True))
    diff_seed = not all(torch.equal(runs[0][0][k], mdl2.state_dict()[k].cpu()) for k in runs[0][0])
    T["determinism"] = dict(epochs=a.det_epochs, identical_weights=same_w, identical_scores=same_s,
                            val_losses=[runs[0][3], runs[1][3]], other_seed_differs=diff_seed,
                            pass_=bool(same_w and same_s and diff_seed))
    log(T["determinism"])

    # (g) shuffled labels == phase-1 permutation -------------------------------------------------------------------
    sys.path.insert(0, str(HERE))
    from ou_run import y_sha
    neg = RD.default_root() / "runs" / "negctl_M6M7" / "models"
    rows = []
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        for s in range(3):
            ours = y_sha(RD.fit_labels(d, sp, shuffle=True, seed=s))
            theirs = {RT.read_meta(p)["y_fit_sha"] for p in neg.glob(f"lstm-M[67]-c13-f{f}-s{s}-*.npz")}
            yt = RD.fit_labels(d, sp, shuffle=True, seed=s)
            fit = np.concatenate([sp.train, sp.val])
            base = [int(d.fail[fit][d.task_id[fit] == t].sum()) for t in range(d.n_tasks)]
            shuf = [int(yt[fit][d.task_id[fit] == t].sum()) for t in range(d.n_tasks)]
            rows.append(dict(fold=f, seed=s, n_phase1_models=len(list(neg.glob(f"lstm-M[67]-c13-f{f}-s{s}-*.npz"))),
                             phase1_distinct_label_sets=len(theirs),
                same_as_phase1=theirs == {ours}, task_failure_counts_kept=base == shuf,
                changed_vs_true=bool((yt[fit] != d.fail[fit]).any())))
    T["shuffle"] = dict(rows=rows, pass_=all(r["same_as_phase1"] and r["task_failure_counts_kept"] and r["changed_vs_true"]
                                             for r in rows))
    log(T["shuffle"])
    res["pass"] = all(v["pass_"] for v in T.values())
    res["seconds"] = time.time() - t00
    log(f"ALL PASS: {res['pass']} ({res['seconds']:.0f} s)")
    write_json(a.out_json, res)
    if not res["pass"]:
        sys.exit(1)


def strs(s):
    return [x for x in str(s or "").split(",") if x]


# ================================================================================================================
# evaluation code on synthetic scores
def cmd_evalsynth(a):
    """The evaluation functions of ou_eval.py on SYNTHETIC scores (known answers). The real pair structure is used,
    the scores are invented: no model output enters."""
    import shutil
    import tempfile
    import pandas as pd
    sys.path.insert(0, str(HERE))
    import ou_eval as OE
    from comp import one_update as OU, pairs as CP, rq3_train as RT
    d = RD.load_dataset()
    rng = np.random.default_rng(0)
    res = {}
    keys = d.keys
    y = d.fail.astype(float)
    S = 3
    for c in (13, 25):
        pr = OE.WithinScene(c)
        # 1) identical scores -> difference 0 with a degenerate interval; AUROC equals comp.pairs.evaluate
        uR = rng.random((S, d.N))
        r1, M1 = OE.auroc_row(pr, OE.seed_dicts(keys, uR), "x")
        ref = CP.evaluate(OE.seed_dicts(keys, uR), c, OE.TOL)
        dr = OE.contrast_row(pr, M1, M1, "x - x")
        # 2) oracle vs constant: AUROC 1 and 0.5, difference 0.5 exactly
        uF = np.tile(y, (S, 1))
        uC = np.full((S, d.N), 0.5)
        r2, M2 = OE.auroc_row(pr, OE.seed_dicts(keys, uF), "oracle")
        r3, M3 = OE.auroc_row(pr, OE.seed_dicts(keys, uC), "const")
        d2 = OE.contrast_row(pr, M2, M3, "oracle - const")
        # 3) ties within 1e-6 count 0.5
        uT = uC + 1e-7 * y
        r4, _ = OE.auroc_row(pr, OE.seed_dicts(keys, uT), "tie")
        # 4) calibration: constant 0.5 vs 0.95 / 0.05 oracle -> log-loss improvement log 2 - (-log 0.95)
        running = np.minimum(d.n_calls, RD.T_MAX) >= c
        uO = np.tile(0.05 + 0.9 * y, (S, 1))
        cal = pd.DataFrame(OE.calibration_rows(uC, uO, y, d.cell_id, running)).set_index("item")
        ll_expect = np.log(2) + np.log(0.95)
        br_expect = 0.25 - 0.05 ** 2
        # 5) episode bootstrap of a constant: degenerate interval
        eb = OE.episode_bootstrap(np.full(int(running.sum()), 0.3), d.cell_id[running])
        # 6) |uF - uR| distribution
        ab = pd.DataFrame(OE.absdiff_rows(uC, uC + 0.02, running))
        # 7) B9 reading
        v = [OE.verdict_b9(0.01, 0.08, True), OE.verdict_b9(-0.01, 0.05, True), OE.verdict_b9(-0.02, 0.02, True),
             OE.verdict_b9(0.01, 0.08, False), OE.verdict_b9(-0.02, 0.02, False)]
        try:
            OE.verdict_b9(-0.02, 0.02, None)
            v.append("ACCEPTED None")
        except ValueError:
            v.append("refused None")
        res[f"c{c}"] = dict(
            n_pairs=pr.P.n_pairs, n_cells=pr.P.n_cells,
            random_auroc_equals_comp_pairs=abs(r1["point"] - ref.point) < 1e-15 and
            r1["init_lo"] == ref.lo("init") and r1["task_hi"] == ref.hi("task"),
            self_difference_zero=dr["point"] == 0 and dr["init_lo"] == 0 and dr["init_hi"] == 0,
            oracle_auroc=r2["point"], const_auroc=r3["point"], oracle_minus_const=d2["point"],
            oracle_minus_const_ci=[d2["init_lo"], d2["init_hi"]], tie_auroc=r4["point"],
            ll_improvement=float(cal.loc["log loss improvement uR - uF", "point"]), ll_expected=float(ll_expect),
            brier_improvement=float(cal.loc["Brier improvement uR - uF", "point"]), brier_expected=float(br_expect),
            n_running=int(running.sum()), ll_n=int(cal.loc["log loss improvement uR - uF", "n_episodes"]),
            const_bootstrap=[eb.point, eb.lo("init"), eb.hi("init"), eb.lo("task"), eb.hi("task")],
            absdiff_median=float(ab.iloc[0]["median"]), verdicts=v)
        r = res[f"c{c}"]
        r["pass_"] = bool(r["random_auroc_equals_comp_pairs"] and r["self_difference_zero"] and r["oracle_auroc"] == 1.0
                          and r["const_auroc"] == 0.5 and r["oracle_minus_const"] == 0.5
                          and np.allclose(r["oracle_minus_const_ci"], 0.5, atol=1e-12) and r["tie_auroc"] == 0.5
                          and abs(r["ll_improvement"] - ll_expect) < 1e-12 and abs(r["brier_improvement"] - br_expect)
                          < 1e-12 and r["ll_n"] == r["n_running"]
                          and np.allclose(r["const_bootstrap"], 0.3, atol=1e-12) and abs(r["absdiff_median"] - 0.02) < 1e-9
                          and v[0].startswith("supports") and v[1].startswith("insufficient")
                          and v[2].startswith("limited gain (< delta); only") and v[3].startswith("not judged")
                          and v[4].startswith("not judged") and v[5] == "refused None"
                          and all("[B7:" in x for x in v[:5]))
    # 8) current scores on hand-made per-call arrays
    st = np.array([[0.1, 0.9, 0.2, 0.3], [0.5, 0.4, np.nan, np.nan]])
    fr = np.array([[0.1, 0.8, 0.95, 0.05], [0.5, 0.6, np.nan, np.nan]])
    cs = OU.current_scores(st, fr, 4)
    cs3 = OU.current_scores(st, fr, 2)
    res["current_scores"] = dict(
        uR=cs["uR"].tolist(), uF=cs["uF"].tolist(), rR=cs["rR"].tolist(), rF=cs["rF"].tolist(),
        c2=dict(uR=cs3["uR"].tolist(), uF=cs3["uF"].tolist(), rR=cs3["rR"].tolist(), rF=cs3["rF"].tolist()))
    res["current_scores"]["pass_"] = bool(
        cs["uR"][0] == 0.3 and cs["uF"][0] == 0.05 and cs["rR"][0] == 0.9 and cs["rF"][0] == 0.9
        and np.isnan(cs["uR"][1]) and np.isnan(cs["rF"][1]) and cs3["uF"].tolist() == [0.8, 0.6]
        and cs3["rF"].tolist() == [0.8, 0.6] and cs3["rR"].tolist() == [0.9, 0.5])
    # 9) selection and assembly on fake model files (scratch directory under COMP_WORK/ou)
    (RD.work_dir() / "ou" / "scratch").mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="evalsynth_", dir=RD.work_dir() / "ou" / "scratch"))
    try:
        md = tmp / "models"
        md.mkdir()
        c = 25
        seeds = [0, 1]
        sha = RD.keys_sha(d.keys)
        want = {}
        for f in range(RD.N_FOLDS):
            sp = RD.make_split(d, f)
            for s in seeds:
                vl = rng.random(4)
                want[(f, s)] = RT.grid_configs()[int(np.argmin(vl))]["cfg"]
                for gi, g in enumerate(RT.grid_configs()):
                    val = 100 * f + 10 * s + gi            # encodes (fold, seed, cfg) in every score
                    stv = np.full((d.N, c), val / 1000.0, np.float32)
                    frv = stv + 1e-4
                    Lc = np.minimum(d.L, c)
                    for i in np.flatnonzero(Lc < c):
                        stv[i, Lc[i]:] = np.nan
                        frv[i, Lc[i]:] = np.nan
                    meta = dict(variant="every", c=c, fold=f, seed=s, cfg=g["cfg"], val_loss=float(vl[gi]),
                                train_time_s=1.0, epochs_run=3, best_epoch=1)
                    np.savez(md / f"{OU.model_id('every', c, f, s, g['cfg'])}.npz", meta=np.array(json.dumps(meta)),
                             stale=stv, fresh=frv, part=sp.part(d.N), keys_sha=np.array(sha))
        o = OE.collect(md, "every", c, seeds, d.keys, d.n_calls)
        ok = True
        for f in range(RD.N_FOLDS):
            for si, s in enumerate(seeds):
                ok &= o["config"][f, si] == want[(f, s)]
        gi_of = {g["cfg"]: i for i, g in enumerate(RT.grid_configs())}
        has = np.minimum(d.n_calls, 25) >= c
        exp = np.array([[(100 * d.fold[i] + 10 * s + gi_of[want[(int(d.fold[i]), s)]]) / 1000.0 for i in range(d.N)]
                        for s in seeds])
        ok_tf = bool(np.array_equal(o["test_fold"], d.fold))
        ok_vals = bool(np.allclose(o["uR"][:, has], exp[:, has].astype(np.float32), atol=0, rtol=0) and
                       np.allclose(o["uF"][:, has], (exp[:, has].astype(np.float32) + np.float32(1e-4)), atol=1e-7))
        res["assembly"] = dict(selection_is_argmin=bool(ok), test_fold_equals_dataset_fold=ok_tf,
                               test_fold_model_values=ok_vals, nan_where_fewer_than_c=bool(np.isnan(o["uR"][:, ~has]).all()),
                               pass_=bool(ok and ok_tf and ok_vals and np.isnan(o["uR"][:, ~has]).all()))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # 10) pairing plug-in (comp.pairing): within-scene through the adapter == comp.pairs; cross / same-task counts
    #     add up; identical synthetic scores give a zero difference
    try:
        ext = {}
        for c in (13, 25):
            uR = rng.random((S, d.N))
            pw, px, ps = OE.ExternalPairing(c, "within"), OE.ExternalPairing(c, "cross"), OE.ExternalPairing(c, "same_task")
            rw, _ = OE.auroc_row(pw, OE.seed_dicts(keys, uR), "x")
            ref = CP.evaluate(OE.seed_dicts(keys, uR), c, OE.TOL)
            rx, Mx = OE.auroc_row(px, OE.seed_dicts(keys, uR), "x")
            dz = OE.contrast_row(px, Mx, Mx, "x - x")
            ext[f"c{c}"] = dict(n_within=pw.P.n_pairs, n_cross=px.P.n_pairs, n_same_task=ps.P.n_pairs,
                                within_point_equals_comp_pairs=abs(rw["point"] - ref.point) < 1e-12,
                                within_init_ci_equals_comp_pairs=bool(np.allclose([rw["init_lo"], rw["init_hi"]],
                                                                                  [ref.lo("init"), ref.hi("init")],
                                                                                  atol=1e-12)),
                                cross_auroc_random=rx["point"], cross_self_difference=[dz["point"], dz["init_lo"],
                                                                                       dz["init_hi"]])
            e_ = ext[f"c{c}"]
            e_["pass_"] = bool(e_["n_within"] + e_["n_cross"] == e_["n_same_task"] and
                               e_["within_point_equals_comp_pairs"] and e_["within_init_ci_equals_comp_pairs"] and
                               e_["cross_self_difference"] == [0.0, 0.0, 0.0])
        res["external_pairing"] = dict(available=True, **ext, pass_=all(v["pass_"] for v in ext.values()))
    except NotImplementedError as e:
        res["external_pairing"] = dict(available=False, message=str(e), pass_=True)
    # 11) end to end: report, negctl and summary on SYNTHETIC score files (random scores, fixed seed) in a scratch
    #     root, so that every function of the report path runs before any real score exists
    res["end_to_end"] = e2e_synthetic(OE, CP, RD, d, keys, y)
    res["pass"] = all(v["pass_"] for v in res.values())
    log(json.dumps(res, indent=1, default=str))
    write_json(a.out_json, res)
    if not res["pass"]:
        sys.exit(1)


def e2e_synthetic(OE, CP, RD, d, keys, y) -> dict:
    """ou_eval.py report / negctl / summary end to end on synthetic score files (default_rng(20261216)). Known answers:
    variant 'every' has uF = uR at c = 13 (Delta-Update exactly 0 with a [0, 0] interval) and independent random
    scores at c = 25 (AUROC equals comp.pairs.evaluate; Delta-Update equals comp.pairs.bootstrap of the pair-value
    difference); donor files that copy uF give a donor change of exactly 0; an 'lr' file (one seed) is handled; the
    B9 reading appears on the main row only and carries the B7 condition; report refuses a missing --b7."""
    import argparse as _ap
    import shutil
    import tempfile
    import pandas as pd
    rng = np.random.default_rng(20261216)
    (RD.work_dir() / "ou" / "scratch").mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="e2e_", dir=RD.work_dir() / "ou" / "scratch"))
    out = tmp / "out"
    out.mkdir()
    S = 3
    ref = {}
    try:
        for run in ("synth", "synthneg"):
            for v in ("every", "last", "lr"):
                for c in (13, 25):
                    has = np.minimum(d.n_calls, RD.T_MAX) >= c
                    s_ = 1 if v == "lr" else S
                    uR = rng.random((s_, d.N))
                    uF = uR.copy() if (v == "every" and c == 13) else rng.random((s_, d.N))
                    arr = dict(keys=keys, test_fold=d.fold, seeds=np.arange(s_), n_calls=d.n_calls,
                               uR=np.where(has, uR, np.nan), uF=np.where(has, uF, np.nan))
                    if v != "lr":
                        arr["rR"] = np.where(has, np.maximum(uR, rng.random((s_, d.N))), np.nan)
                        arr["rF"] = np.where(has, np.maximum(uF, rng.random((s_, d.N))), np.nan)
                    p = tmp / "scores" / run / f"ou-{v}-c{c}.npz"
                    p.parent.mkdir(parents=True, exist_ok=True)
                    np.savez(p, **arr)
                    ref[(run, v, c)] = arr
                    if run == "synth" and v == "every" and c == 25:
                        dd = tmp / "runs" / run / "donor"
                        dd.mkdir(parents=True, exist_ok=True)
                        for r in range(2):
                            np.savez(dd / f"ou-every-c25-r{r:02d}.npz", uF=arr["uF"], donor=np.arange(d.N),
                                     n_without_donor=np.array(0), keys=keys, seeds=np.arange(S))
        (out / "b7_checks.json").write_text(json.dumps(dict(all_pass=True, note="synthetic")))
        base = dict(root=str(tmp), rq3_root=str(RD.default_root()), dataset=str(RD.default_root() / "dataset.npz"),
                    repo=os.environ.get("COMP_REPO", str(HERE.parents[1])), seeds="0,1,2", out=str(out))
        refused = False
        try:
            OE.cmd_report(_ap.Namespace(**base, run="synth", variants="every", cutoffs="25", pairings="within", b7=None))
        except SystemExit:
            refused = True
        OE.cmd_report(_ap.Namespace(**base, run="synth", variants="every,last,lr", cutoffs="13,25",
                                    pairings="within,cross,same_task", b7="pass"))
        OE.cmd_negctl(_ap.Namespace(**base, run="synthneg", variants="every", cutoffs="25", pairings="within", b7=None))
        A = pd.read_csv(out / "one_update_scores_synth.csv")
        C = pd.read_csv(out / "one_update_paired_ci_synth.csv")
        T = pd.read_csv(out / "one_update_per_task_synth.csv")
        L = pd.read_csv(out / "one_update_calibration_synth.csv")
        X = pd.read_csv(out / "one_update_absdiff_synth.csv")
        Dn = pd.read_csv(out / "one_update_donor_synth.csv")
        M4 = pd.read_csv(out / "one_update_m4_reproduction_synth.csv")
        N = pd.read_csv(out / "one_update_negctl_synthneg.csv")
        e25 = ref[("synth", "every", 25)]
        ev = CP.evaluate(OE.seed_dicts(keys, e25["uF"]), 25, OE.TOL)
        a_uF = A[(A.variant == "every") & (A.c == 25) & (A.pairing == "within") & (A.item == "uF")].iloc[0]
        P25 = CP.build_pairs(25)
        MF = CP.pair_value_matrix(OE.seed_dicts(keys, e25["uF"]), P25, OE.TOL)
        MR = CP.pair_value_matrix(OE.seed_dicts(keys, e25["uR"]), P25, OE.TOL)
        bd = CP.bootstrap(MF.mean(0) - MR.mean(0), P25)
        du = "Delta-Update = uF - uR"
        cm = C[(C.variant == "every") & (C.c == 25) & (C.pairing == "within") & (C.item == du)].iloc[0]
        c13 = C[(C.variant == "every") & (C.c == 13) & (C.item == du)]
        lr = C[C.variant == "lr"]
        mains = C[C.status == "main"]
        r = dict(
            refuses_missing_b7=refused,
            auroc_equals_comp_pairs=bool(abs(a_uF.point - ev.point) < 1e-15 and a_uF.init_lo == ev.lo("init")),
            delta_equals_comp_pairs_bootstrap=bool(abs(cm.point - bd.point) < 1e-12 and
                                                   abs(cm.init_lo - bd.lo("init")) < 1e-12 and
                                                   abs(cm.task_hi - bd.hi("task")) < 1e-12),
            delta_vs_comp_pairs=[float(cm.point), bd.point, float(cm.init_lo), bd.lo("init"), float(cm.task_hi),
                                 bd.hi("task")],
            identical_scores_zero_delta_all_pairings=bool((c13.point == 0).all() and (c13.init_lo == 0).all()
                                                          and (c13.init_hi == 0).all() and len(c13) == 3),
            n_main_rows=int(len(mains)), main_reading_has_b7=bool(mains.b9_reading.str.contains(r"\[B7:").all()),
            other_rows_no_reading=bool((C[C.status != "main"].b9_reading == "-").all()),
            lr_rows=int(len(lr)), lr_items=sorted(lr.item.unique().tolist()),
            per_task_tasks=int(T[(T.variant == "every") & (T.c == 25) & (T.pairing == "within") & (T.item == du)]
                               .task.nunique()),
            calibration_rows=int(len(L)), absdiff_rows=int(len(X)),
            donor_delta=[float(Dn.iloc[0].point), float(Dn.iloc[0].init_lo), float(Dn.iloc[0].init_hi)],
            m4_reproduction_pass=bool(M4.pass_.all()), m4_recomputed=M4.auroc_recomputed.tolist(),
            reference_rows_m6_m7=int((A.status == OE.NOT_PRESPEC).sum()),
            negctl_has_check=bool((N.item == "B7 shuffled-label check").any()),
            negctl_two_sided_cols=bool("two_sided_uF_ci_contains_05" in N.columns))
        r["pass_"] = bool(r["refuses_missing_b7"] and r["auroc_equals_comp_pairs"] and
                          r["delta_equals_comp_pairs_bootstrap"] and r["identical_scores_zero_delta_all_pairings"] and
                          r["n_main_rows"] == 1 and r["main_reading_has_b7"] and r["other_rows_no_reading"] and
                          r["lr_rows"] == 6 and r["lr_items"] == [du] and r["per_task_tasks"] == 10 and
                          r["calibration_rows"] > 0 and r["absdiff_rows"] > 0 and r["donor_delta"] == [0.0, 0.0, 0.0]
                          and r["m4_reproduction_pass"] and r["reference_rows_m6_m7"] > 0 and r["negctl_has_check"]
                          and r["negctl_two_sided_cols"])
        return r
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ================================================================================================================
# X2c fit-label schemes (NOT pre-specified; diagnosis of the failed B7 shuffled-label check)
def cmd_labels(a):
    """Tests of comp.one_update.make_fit_labels on the real dataset (labels only, no model, no score):
    bern_no_outcome_arg  draw_bernoulli_labels has no parameter that could carry an outcome, and make_fit_labels
                         passes it only (p_task, task ids, fit indices, N, fold, seed);
    bern_invariant       the Bernoulli labels are identical when the true outcomes of the fit episodes are replaced by
                         another vector with the same per-task failure counts (a within-task permutation): the true
                         outcome of an episode cannot enter its own label;
    bern_rates           over the seeds 3-12 the per-task mean of the drawn labels is close to p_task (|diff| < 0.05)
                         and the within-task correlation of drawn and true labels is small (reported);
    global_rates         the global permutation keeps the number of failures of the fold but changes the per-task
                         failure rates (max |change| > 0.05 in every fold and seed) and shrinks their spread;
    task_identical       shuffle_task == comp.rq3_data.fit_labels(shuffle=True) and true == fit_labels() bit for bit;
    test_hidden          every scheme: NaN on every test episode, finite on every fit episode, all folds and seeds;
    fingerprints_differ  the label fingerprints of the four schemes differ for every (fold, seed)."""
    import inspect
    from comp import one_update as OU
    d = RD.load_dataset()
    seeds = list(range(3, 13))
    sha = lambda y: hashlib.sha1(np.nan_to_num(y, nan=-1.0).astype(np.int8).tobytes()).hexdigest()
    T = {}
    params = list(inspect.signature(OU.draw_bernoulli_labels).parameters)
    src = inspect.getsource(OU.make_fit_labels)
    call = [ln.strip() for ln in src.splitlines() if "draw_bernoulli_labels(" in ln]
    T["bern_no_outcome_arg"] = dict(params=params, call=call,
                                    pass_=bool(params == ["p_task", "task_id", "fit_idx", "n", "fold", "seed"]
                                               and len(call) == 1 and "fail" not in call[0].split("(", 1)[1]))
    inv, rate_err, corr, g_change, g_spread, ident, hidden, fp = [], [], [], [], [], [], [], []
    rng_alt = np.random.default_rng(20261220)
    for f in range(RD.N_FOLDS):
        sp = RD.make_split(d, f)
        fit = np.sort(np.concatenate([sp.train, sp.val]))
        true_rate = OU.task_fail_rates(d.fail.astype(float), d.task_id, fit, d.n_tasks)
        # an alternative outcome vector: fit outcomes permuted within task (same counts per task)
        alt = d.fail.astype(float).copy()
        for t in range(d.n_tasks):
            idx = fit[d.task_id[fit] == t]
            alt[idx] = alt[rng_alt.permutation(idx)]
        assert not np.array_equal(alt, d.fail.astype(float))
        d_alt = RD.Data(**{**vars(d), "fail": alt.astype(d.fail.dtype)})
        Yb = []
        for s in seeds:
            yb, ib = OU.make_fit_labels(d, sp, "bernoulli_task", s)
            yb2, _ = OU.make_fit_labels(d_alt, sp, "bernoulli_task", s)
            inv.append(bool(np.array_equal(np.nan_to_num(yb, nan=-1), np.nan_to_num(yb2, nan=-1))))
            Yb.append(yb)
            yt, _ = OU.make_fit_labels(d, sp, "true", s)
            ys, _ = OU.make_fit_labels(d, sp, "shuffle_task", s)
            yg, ig = OU.make_fit_labels(d, sp, "shuffle_global", s)
            ident.append(bool(np.array_equal(np.nan_to_num(ys, nan=-1),
                                             np.nan_to_num(RD.fit_labels(d, sp, shuffle=True, seed=s), nan=-1))
                              and np.array_equal(np.nan_to_num(yt, nan=-1), np.nan_to_num(RD.fit_labels(d, sp), nan=-1))))
            for y in (yt, ys, yb, yg):
                hidden.append(bool(np.isnan(y[sp.test]).all() and np.isfinite(y[fit]).all()))
            fp.append(len({sha(yt), sha(ys), sha(yb), sha(yg)}) == 4)
            gr = np.array(ig["fit_task_rate"])
            g_change.append(float(np.abs(gr - true_rate).max()))
            g_spread.append((float(np.std(true_rate)), float(np.std(gr)),
                             bool(np.nansum(yg[fit]) == np.nansum(d.fail[fit]))))
            for t in range(d.n_tasks):
                idx = fit[d.task_id[fit] == t]
                if d.fail[idx].std() > 0 and yb[idx].std() > 0:
                    corr.append(float(np.corrcoef(yb[idx], d.fail[idx])[0, 1]))
        mean_rate = np.mean([[np.mean(y[fit[d.task_id[fit] == t]]) for t in range(d.n_tasks)] for y in Yb], 0)
        rate_err.append(float(np.abs(mean_rate - true_rate).max()))
    T["bern_invariant"] = dict(n=len(inv), n_identical=int(sum(inv)), pass_=bool(all(inv)))
    T["bern_rates"] = dict(max_abs_mean_rate_minus_p_task=max(rate_err), within_task_corr_mean=float(np.mean(corr)),
                           within_task_corr_sd=float(np.std(corr)), within_task_corr_maxabs=float(np.max(np.abs(corr))),
                           n_corr=len(corr), pass_=bool(max(rate_err) < 0.05))
    T["global_rates"] = dict(min_over_fold_seed_of_max_abs_task_rate_change=min(g_change),
                             sd_true_task_rates_mean=float(np.mean([x[0] for x in g_spread])),
                             sd_global_task_rates_mean=float(np.mean([x[1] for x in g_spread])),
                             n_failures_kept=bool(all(x[2] for x in g_spread)),
                             pass_=bool(min(g_change) > 0.05 and all(x[2] for x in g_spread)
                                        and all(x[1] < x[0] for x in g_spread)))
    T["task_identical"] = dict(n=len(ident), pass_=bool(all(ident)))
    T["test_hidden"] = dict(n=len(hidden), pass_=bool(all(hidden)))
    T["fingerprints_differ"] = dict(n=len(fp), pass_=bool(all(fp)))
    res = dict(tests=T, pass_=bool(all(v["pass_"] for v in T.values())), seeds=seeds,
               status="not pre-specified; diagnosis after the result (X2c)")
    log(json.dumps(res, indent=1, default=str))
    write_json(a.out_json, res)
    if not res["pass_"]:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["timeorder", "model", "evalsynth", "labels"])
    ap.add_argument("--n-per-campaign", type=int, default=20)
    ap.add_argument("--trained", default="", help="comma-separated .pt files of trained U models")
    ap.add_argument("--det-epochs", type=int, default=3)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out-json", required=True)
    a = ap.parse_args()
    {"timeorder": cmd_timeorder, "model": cmd_model, "evalsynth": cmd_evalsynth, "labels": cmd_labels}[a.cmd](a)


if __name__ == "__main__":
    main()
