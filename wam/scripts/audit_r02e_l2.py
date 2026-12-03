"""L2 (audit pass 2B part 3): own re-derivation of P17 - arm B's detectors applied unchanged to arm A's stream.
Own loading, z-scoring, windows, thresholds and alarm counting; only the official ActProbeNet class is reused
(via scripts/audit_r02c_h2.py). One thread. Never reads data/c3_campA_nas16_mon8_s1.
Usage: audit_r02e_l2.py stats | armB | stac | bundled | all"""
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import importlib.util, sys, json, glob, math
import numpy as np

W = _WM_REPO
spec = importlib.util.spec_from_file_location("h2", W + "/scripts/audit_r02c_h2.py")
h2 = importlib.util.module_from_spec(spec)
argv = sys.argv; sys.argv = ["x", "none"]; spec.loader.exec_module(h2); sys.argv = argv
import torch
torch.set_num_threads(1)
RUN = h2.RUN
OUT = {}


def early_cut(E):
    return h2.window(E)  # first min(L, ceil(0.25 * longest episode of the task in E)) calls


def stats():
    """(a) feature statistics of successes: per-episode mean TCE over calls k>=1 and mean ACM over all calls,
    whole episode and early window; median over successes; arm A / arm B."""
    res = {}
    for tag in ("c3A_env7", "c3B_env7"):
        eps, _ = h2.load(tag)
        E = list(eps.values()); cut = early_cut(E)
        S = [e for e in E if e["y"] == 0]
        def med(f): return float(np.median([f(e) for e in S]))
        res[tag] = dict(n=len(E), fail=sum(e["y"] for e in E), n_succ=len(S),
                        tce_whole=med(lambda e: e["raw"][1:, 1].mean()),
                        tce_early=med(lambda e: e["raw"][1:cut[id(e)], 1].mean()),
                        acm_whole=med(lambda e: e["raw"][:, 0].mean()),
                        acm_early=med(lambda e: e["raw"][:cut[id(e)], 0].mean()))
    a, b = res["c3A_env7"], res["c3B_env7"]
    res["ratio"] = {k: a[k] / b[k] for k in ("tce_whole", "tce_early", "acm_whole", "acm_early")}
    print("STATS", json.dumps(res, default=float), flush=True)
    OUT["stats"] = res


def tau_from_val(vs, ve):
    """fcp tau(alpha 0.15) of the window maxima of the validation successes; window from test+val task maxima is
    the pipeline's definition - here computed from the val (and test) episode lists of the source fold."""
    return vs, ve


@torch.no_grad()
def armB():
    """(b), (c): the 15 arm-B models, own norm, own alpha-0.15 tau from their val fold (taskmax window over the
    fold's test+val episodes), applied to all arm-A episodes."""
    epsA, embA = h2.load("c3A_env7")
    EA = list(epsA.values()); cutA = early_cut(EA)
    keysA = list(epsA.keys())
    epsB, embB = h2.load("c3B_env7")
    arrA = np.concatenate([e["raw"] for e in EA], 0)
    dmu, dsd = arrA.mean(0).astype(np.float32), (arrA.std(0) + 1e-8).astype(np.float32)
    rows = []
    for mp in sorted(glob.glob(f"{RUN}/data/an/pred/c3B_env7/B/seen/fold*/actprobe/seed*/model.pt")):
        fold_dir = mp.split("/actprobe/")[0]
        P = json.load(open(fold_dir + "/partition.json"))
        ck = torch.load(mp, map_location="cpu", weights_only=False)
        m = h2.ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        mu, sd = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        # own tau from own inference on the source fold's val episodes
        te = [epsB[k] for k in P["test"]]; va = [epsB[k] for k in P["val"]]
        tm = {}
        for e in te + va:
            tm[e["task"]] = max(tm.get(e["task"], 0), e["L"])
        sv = h2.scores(m, va, embB, mu, sd)
        vmax = [float(np.max(s[:min(e["L"], math.ceil(0.25 * tm[e["task"]]))])) for e, s in zip(va, sv) if e["y"] == 0]
        tau = h2.fcp_tau(vmax)
        # stored val scores agree with own inference?
        stored = np.load(mp.replace("model.pt", "val_scores.npz"))
        vep = json.load(open(mp.replace("model.pt", "val_episodes.json")))
        dmax = max(float(np.max(np.abs(stored[f"episode_{i}"] - s))) for i, s in enumerate(sv))
        assert [x["audit_id"] for x in vep] == P["val"]
        r = dict(model="/".join(mp.split("/")[-4:-1]).replace("actprobe/", ""), tau=tau, val_store_maxdiff=dmax)
        for norm, (m_, s_) in (("src", (mu, sd)), ("dst", (dmu, dsd))):
            S = h2.scores(m, EA, embA, m_, s_)
            win_al = [bool(np.max(s[:cutA[id(e)]]) >= tau) for e, s in zip(EA, S)]
            any_al = [bool(np.max(s[:e["L"]]) >= tau) for e, s in zip(EA, S)]
            first = [int(np.argmax(s[:e["L"]] >= tau)) * 8 if np.any(s[:e["L"]] >= tau) else None for e, s in zip(EA, S)]
            y = np.array([e["y"] for e in EA])
            r[norm] = dict(succ_win=float(np.mean([a for a, yy in zip(win_al, y) if yy == 0])),
                           succ_any=float(np.mean([a for a, yy in zip(any_al, y) if yy == 0])),
                           fail_alarmed={keysA[i]: first[i] for i in np.flatnonzero(y == 1)})
        rows.append(r)
        print("MODEL", r["model"], round(tau, 6), "valdiff", dmax, "src", round(r["src"]["succ_win"], 4), round(r["src"]["succ_any"], 4),
              sum(v is not None for v in r["src"]["fail_alarmed"].values()), flush=True)
    OUT["armB"] = rows
    for norm in ("src", "dst"):
        sw = np.array([r[norm]["succ_win"] for r in rows]); sa = np.array([r[norm]["succ_any"] for r in rows])
        fk = list(rows[0][norm]["fail_alarmed"].keys())
        per_fail = {k: [r[norm]["fail_alarmed"][k] for r in rows] for k in fk}
        n_models = {k: sum(v is not None for v in vs) for k, vs in per_fail.items()}
        med_first = {k: (float(np.median([v if v is not None else np.inf for v in vs]))) for k, vs in per_fail.items()}
        fin = [v for v in med_first.values() if np.isfinite(v)]
        print("ARMB", norm, json.dumps(dict(succ_win=(sw.mean(), sw.std()), succ_any=(sa.mean(), sa.std()),
                                             n_models_per_failure=n_models,
                                             failures_ge1=sum(v >= 1 for v in n_models.values()),
                                             failures_ge14=sum(v >= 14 for v in n_models.values()),
                                             failures_majority=sum(v >= 8 for v in n_models.values()),
                                             median_first_step_over_alarmed=float(np.median(fin)) if fin else None,
                                             n_alarmed_median=len(fin),
                                             per_model_fail_alarmed=[sum(v is not None for v in r[norm]["fail_alarmed"].values()) for r in rows]),
                                        default=float), flush=True)


def stac():
    """STAC-Single (cumulative TCE) with arm B's threshold = median over the 5 protocol-B seen folds of the fcp tau
    of the val successes' window maxima (own cumsum from arm-B features); applied to arm A."""
    epsA, _ = h2.load("c3A_env7"); EA = list(epsA.values()); cutA = early_cut(EA); keysA = list(epsA.keys())
    epsB, _ = h2.load("c3B_env7")
    taus = []
    for fold in sorted(glob.glob(f"{RUN}/data/an/pred/c3B_env7/B/seen/fold*")):
        P = json.load(open(fold + "/partition.json"))
        te = [epsB[k] for k in P["test"]]; va = [epsB[k] for k in P["val"]]
        tm = {}
        for e in te + va:
            tm[e["task"]] = max(tm.get(e["task"], 0), e["L"])
        vmax = [float(np.max(np.cumsum(e["raw"][:, 1])[:min(e["L"], math.ceil(0.25 * tm[e["task"]]))])) for e in va if e["y"] == 0]
        taus.append(h2.fcp_tau(vmax))
    tau = float(np.median(taus))
    y = np.array([e["y"] for e in EA])
    cs = [np.cumsum(e["raw"][:, 1]) for e in EA]
    win = np.array([np.max(c[:cutA[id(e)]]) >= tau for c, e in zip(cs, EA)])
    anya = np.array([np.max(c) >= tau for c in cs])
    first = {keysA[i]: int(np.argmax(cs[i] >= tau)) * 8 if anya[i] else None for i in np.flatnonzero(y == 1)}
    out = dict(fold_taus=taus, tau=tau, succ_win=float(win[y == 0].mean()), succ_any=float(anya[y == 0].mean()),
               fail_alarmed=int(anya[y == 1].sum()), n_fail=int(y.sum()), first_steps=first)
    print("STAC", json.dumps(out, default=float), flush=True)
    OUT["stac"] = out


def bundled():
    """Shipped pi0 detector (3 bundled checkpoints, own tau from the released partition) on arm A: share of successes
    alarmed (window / any), failures alarmed (per checkpoint and by >= 2 of 3), src and dst norm."""
    epsA, embA = h2.load("c3A_env7"); EA = list(epsA.values()); cutA = early_cut(EA); keysA = list(epsA.keys())
    pi0, pemb = h2.load("pi0_released")
    arr = np.concatenate([e["raw"] for e in EA], 0)
    dmu, dsd = arr.mean(0).astype(np.float32), (arr.std(0) + 1e-8).astype(np.float32)
    y = np.array([e["y"] for e in EA])
    res = []
    for r in (1, 2, 3):
        ck = torch.load(f"{W}/artifacts/table1/pi0_libero/allseen_run_{r}.pt", map_location="cpu", weights_only=True)
        m = h2.ActProbeNet(); m.load_state_dict(ck["model_state_dict"]); m.eval()
        smu, ssd = np.array(ck["norm_mean"], np.float32), np.array(ck["norm_std"], np.float32)
        tau = h2.own_tau(m, smu, ssd, f"{W}/artifacts/table1/partitions/pi0_libero/allseen_run_{r}.json", pi0, pemb)
        row = dict(tau=tau)
        for norm, (mu, sd) in (("src", (smu, ssd)), ("dst", (dmu, dsd))):
            S = h2.scores(m, EA, embA, mu, sd)
            win = np.array([np.max(s[:cutA[id(e)]]) >= tau for e, s in zip(EA, S)])
            anya = np.array([np.max(s[:e["L"]]) >= tau for e, s in zip(EA, S)])
            row[norm] = dict(succ_win=float(win[y == 0].mean()), succ_any=float(anya[y == 0].mean()),
                             fail_any=[keysA[i] for i in np.flatnonzero((y == 1) & anya)])
        res.append(row)
        print("BUNDLED ckpt", r, round(tau, 6), {n: (round(row[n]["succ_win"], 4), round(row[n]["succ_any"], 4), len(row[n]["fail_any"])) for n in ("src", "dst")}, flush=True)
    for norm in ("src", "dst"):
        sw = np.array([x[norm]["succ_win"] for x in res]); sa = np.array([x[norm]["succ_any"] for x in res])
        from collections import Counter
        c = Counter(k for x in res for k in x[norm]["fail_any"])
        print("BUNDLED", norm, json.dumps(dict(succ_win=(sw.mean(), sw.std()), succ_any=(sa.mean(), sa.std()),
                                                fail_ge1=len(c), fail_ge2=sum(v >= 2 for v in c.values()), fail_all3=sum(v == 3 for v in c.values()),
                                                per_ckpt=[len(x[norm]["fail_any"]) for x in res]), default=float), flush=True)
    OUT["bundled"] = res


if __name__ == "__main__":
    w = sys.argv[1]
    for name, f in (("stats", stats), ("armB", armB), ("stac", stac), ("bundled", bundled)):
        if w in (name, "all"):
            f()
    json.dump(OUT, open(W + f"/scripts/audit_r02e_l2_out_{w}.json", "w"), default=float, indent=1)
