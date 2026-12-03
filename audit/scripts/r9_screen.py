"""[exp-R9S] Round-9 screen (prediction Q54) on the own-rollout development protocol (rule DR-E1), CPU only.

Imports the harness (scripts/e3_screen.py: load_dev, make_twin, Ctx, panel, COLS, flat; src/method_own/*) without
modifying it; the new variants live in src/method_own/variants_r9.py. Lock guard: e3_screen.load_dev sets the store's
lock from cache/e3/protocol/lock.json; every mode asserts that no locked episode was requested. No evaluation entry
point (e3_eval*.py, --token) is used.

Modes
  --repro            fit stac_single and all_gbt with the HARNESS function e3_screen.run_variant and score them with
                     e3_screen.panel; compare every number with results/method_own/rows/<name>.json (the screen at
                     0b97224); fit them again with this driver's run_variant and compare the scores bit for bit;
                     save the scores as the reference rows of this screen (scratch/r9/scores/<name>.pkl).
  --fit NAME [--seed S] [--tag T]
                     fit / score one variant (both protocols, both inner parts; fit = part != j, campaign(s) of the
                     variant's fit_campaigns, default campaign 1 as the harness), save scratch/r9/scores/<tag>.pkl.
                     Variants with uses_labels = False (D19) are fitted on LABEL-STRIPPED fit episodes. CPU budget
                     3,600 CPU-s per fit job (a variant's seeds are summed in the panel).
  --panel            build the panel of every saved score file against STAC-Single and all_gbt; write
                     results/method_own/r9_screen.tsv (columns of screen.tsv), rows/r9_<name>.json, r9_screen.md.

Panel = e3_screen.panel's definitions (same pair sums, alarms, decision rule, DR-M5 frontier, replicate panel) with
two changes, both in this file only: (1) four-suite TASK- and SCENE-level intervals of the same-task AUROC use
INDEPENDENT draws per suite (rep_common.boot_weights(gt, 2000, IND_SEED + suite index), IND_SEED = 20761121 =
scripts/boot_run.py's 'fresh' run 0); the registered coupled draws (metrics.Boot, one seed for all suites) are kept
next to them and printed for the reference rows; decision-value and frontier draws were already per suite in the
harness and are unchanged; the replicate panel is one suite (unchanged). (2) every difference is also taken against
all_gbt (same draws), and the frontier is also traced against gate + timer + all_gbt alarm.
Seed-mean rows (d18_gru_*): every statistic and every bootstrap replicate averaged over the three seeds' panels
(per draw), as e3_eval's seed-mean rows.
"""
from __future__ import annotations

import os

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_screen as E  # noqa: E402  (import only; main() is behind the __main__ guard)
import rep_common as RC  # noqa: E402
from method_own import decision as DC  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import variants as VR  # noqa: E402
from method_own import variants_r9 as V9  # noqa: E402

PDIR = RUN / "cache/e3/protocol"
SC = RUN / "scratch/r9/scores"
OD = RUN / "results/method_own"
IND_SEED = 20261121 + 500000
SUITES = E.SUITES
BUDGET = 3600.0


class Ctx(E.Ctx):
    def __init__(self, protocol, part, twin, inE):
        super().__init__(protocol, part, twin)
        self.inE = inE


def load():
    lock, devd, rows, eps = E.load_dev(PDIR, SUITES)
    assert ST.lock_size() == len(lock["locked_uids"]) == 2160
    assert devd["info"]["n_keys_present"] == devd["info"]["planned"]
    inE, _ = RS.in_E([e for e in eps.values() if e["suite"] == "libero_10"])
    return lock, devd, rows, eps, inE


def run_variant(name, rows, eps, inE, cpu0, seeds=None, strip_fit=False):
    """= e3_screen.run_variant, plus: the variant's fit_campaigns, ctx.inE, optional seed override, label-stripped fit."""
    twin = E.make_twin(eps, inE)
    out, infos = {}, {}
    for prot in PR.PROTOCOLS:
        out[prot] = {}
        for j in (0, 1):
            v = VR.make(name)
            if seeds is not None:
                v.seeds = tuple(seeds)
            camps = getattr(v, "fit_campaigns", (1,))
            fit = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] != j and r["campaign"] in camps]
            tgt = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] == j]
            ctx = Ctx(prot, j, twin, inE)
            v.fit([E.strip(e) for e in fit] if strip_fit else fit, ctx)
            sc = v.score([E.strip(e) for e in tgt], ctx)
            for e, s in zip(tgt, sc):
                s = np.asarray(s, float)
                assert s.shape == (e["n_calls"],) and np.isfinite(s).all(), (name, prot, j, e["uid"])
                out[prot][e["uid"]] = s
            infos[f"{prot}_{j}"] = v.info
            if time.process_time() - cpu0 > BUDGET:
                raise E.OverBudget(f"{name}: {time.process_time() - cpu0:.0f} CPU-s after {prot} part {j}")
    return out, infos


def save(tag, d):
    SC.mkdir(parents=True, exist_ok=True)
    with open(SC / f"{tag}.pkl", "wb") as fh:
        pickle.dump(d, fh)


def loadsc(tag):
    with open(SC / f"{tag}.pkl", "rb") as fh:
        return pickle.load(fh)


# ---------------------------------------------------------------------------------------------- repro
def _cmp(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                out["missing"].append(f"{path}/{k}")
            else:
                _cmp(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            out["missing"].append(f"{path} len {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            _cmp(x, y, f"{path}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        out["n"] += 1
        if not (math.isnan(a) and math.isnan(b)):
            d = abs(float(a) - float(b))
            if d > out["max"]:
                out["max"], out["where"] = d, path
    else:
        out["other"] += 1
        if str(a) != str(b):
            out["str_diff"].append(path)


def repro():
    lock, devd, rows, eps, inE = load()
    d0 = ST.denied_count()
    res = {}
    t0 = time.process_time()
    ref, _, _ = E.run_variant("stac_single", rows, eps, SUITES, time.process_time())
    for name in ("stac_single", "all_gbt"):
        c0, w0 = time.process_time(), time.time()
        sc_h, inf_h, inE_h = E.run_variant(name, rows, eps, SUITES, c0)
        cpu_h = time.process_time() - c0
        P = E.panel(name, sc_h, ref, rows, eps, inE_h, SUITES)
        Pj = json.loads(json.dumps(P, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else str(x)))
        old = json.loads((OD / "rows" / f"{name}.json").read_text())
        cmp = dict(n=0, max=0.0, where=None, missing=[], other=0, str_diff=[])
        _cmp(Pj, old["panel"], "panel", cmp)
        ic = dict(n=0, max=0.0, where=None, missing=[], other=0, str_diff=[])
        _cmp(json.loads(json.dumps(inf_h, default=str)), old["infos"], "infos", ic)
        c1 = time.process_time()
        sc_m, inf_m = run_variant(name, rows, eps, inE, c1)
        cpu_m = time.process_time() - c1
        same = all(np.array_equal(sc_m[p][u], sc_h[p][u]) for p in sc_h for u in sc_h[p]) and \
            all(set(sc_m[p]) == set(sc_h[p]) for p in sc_h)
        res[name] = dict(panel_numbers=cmp["n"], panel_max_abs_diff=cmp["max"], where=cmp["where"],
                         missing=cmp["missing"][:20], str_diff=cmp["str_diff"][:20], infos_max_abs_diff=ic["max"],
                         infos_missing=ic["missing"][:10], scores_identical_driver_vs_harness=bool(same),
                         old_protocol_keys_md5=old["protocol"]["keys_md5"], keys_md5=devd["info"]["keys_md5"],
                         old_commit=old["meta"]["commit"], cpu_harness=round(cpu_h, 1), cpu_driver=round(cpu_m, 1))
        save(name, dict(scores=sc_m, infos=inf_m, cpu=cpu_m, wall=time.time() - w0, status="ok", err=None,
                        denied=ST.denied_count() - d0, name=name, seeds=None, strip_fit=False))
        print(name, json.dumps(res[name]), flush=True)
    res["lock_denied"] = ST.denied_count() - d0
    res["date"] = time.strftime("%Y-%m-%d %H:%M:%S")
    res["cpu_total"] = round(time.process_time() - t0, 1)
    (RUN / "scratch/r9/repro.json").write_text(json.dumps(res, indent=1))
    assert res["lock_denied"] == 0


def fit_one(name, seed, tag):
    lock, devd, rows, eps, inE = load()
    d0 = ST.denied_count()
    v = VR.make(name)
    strip_fit = getattr(v, "uses_labels", True) is False
    seeds = (seed,) if seed is not None else None
    c0, w0 = time.process_time(), time.time()
    status, err, sc, infos = "ok", None, None, None
    try:
        sc, infos = run_variant(name, rows, eps, inE, c0, seeds=seeds, strip_fit=strip_fit)
    except E.OverBudget as ex:
        status, err = "over_budget", str(ex)
    except Exception as ex:  # noqa: BLE001
        status, err = "error", "".join(traceback.format_exception(type(ex), ex, ex.__traceback__))[-3000:]
    cpu, wall = time.process_time() - c0, time.time() - w0
    if status == "ok" and cpu > BUDGET:
        status = "over_budget"
    dn = ST.denied_count() - d0
    save(tag, dict(scores=sc, infos=infos, cpu=cpu, wall=wall, status=status, err=err, denied=dn, name=name,
                   seeds=seeds, strip_fit=strip_fit, date=time.strftime("%Y-%m-%d %H:%M:%S")))
    print(f"{tag}: {status} cpu {cpu:.0f}s wall {wall:.0f}s strip_fit={strip_fit} denied={dn} info={json.dumps(infos, default=str)[:600]}"
          + (f"\n{err}" if err else ""), flush=True)
    assert dn == 0, "a screening run requested a locked episode"


# ---------------------------------------------------------------------------------------------- panel
class IndBoot(MO.Boot):
    def __init__(self, scene_task, si):
        super().__init__(scene_task)
        gt = np.array([self.tix[scene_task[g]] for g in self.scenes])
        W = RC.boot_weights(gt, MO.N_BOOT, IND_SEED + si)
        self.Wi, self.Wt = W["init"], W["task"]


class Cells:
    """Fixed per-(protocol, suite) structures: ids, parts, halves, both bootstraps, decision / frontier draws."""

    def __init__(self, rows, eps, inE):
        self.rows, self.eps, self.c = rows, eps, {}
        for prot in PR.PROTOCOLS:
            for si, s in enumerate(SUITES):
                ids = [u for u, r in rows.items() if r["suite"] == s and r["campaign"] == 1]
                parts = [[u for u in ids if rows[u][f"part_{prot}"] == j] for j in (0, 1)]
                halves = [([u for u in p if rows[u][f"half_{prot}"] == 0], [u for u in p if rows[u][f"half_{prot}"] == 1])
                          for p in parts]
                scene_task = {eps[u]["scene"]: eps[u]["task"] for u in ids}
                ids_all = [u for p in parts for u in p]
                rec = E.rec_of(eps, ids_all)
                tasks = sorted({rec[i]["task_id"] for i in ids_all})
                rng = np.random.default_rng(MO.BOOT_SEED + si + (0 if prot == "seen" else 50))
                ddraws = rng.integers(0, len(tasks), (MO.N_BOOT, len(tasks)))
                W = FR.draws_matrix(len(tasks), MO.BOOT_SEED + 7 + si + (0 if prot == "seen" else 50))
                self.c[(prot, s)] = dict(ids=ids, parts=parts, halves=halves, scene_task=scene_task, rec=rec,
                                         tasks=tasks, ddraws=ddraws, W=W, bi=IndBoot(scene_task, si),
                                         bc=MO.Boot(scene_task), ids_all=ids_all)
        ids = [u for u, r in rows.items() if r["suite"] == "libero_10" and inE.get(u)]
        self.rep = dict(parts=[[u for u in ids if rows[u]["part_seen"] == j] for j in (0, 1)],
                        bt=MO.Boot({eps[u]["scene"]: eps[u]["task"] for u in ids}), n=len(ids),
                        n_scenes=len({eps[u]["scene"] for u in ids}))
        g = {}
        for prot in PR.PROTOCOLS:
            for s in SUITES:
                c = self.c[(prot, s)]
                g[(prot, s)] = FR.rule_curves(FR.tables(prot, c["halves"], c["rec"], None, False, c["tasks"]), c["W"])[0]
        self.Cg = g


def raw_panel(scores, C):
    """All per-cell statistics and bootstrap arrays of one score set (no differences yet)."""
    eps = C.eps
    out = {}
    for (prot, s), c in C.c.items():
        d = {}
        for q in MO.QS:
            bl, (up, pp) = MO.pair_sums([([scores[prot][u] for u in p], [eps[u] for u in p]) for p in c["parts"]], q)
            si_, sc_ = MO.stat(bl, "all", c["bi"]), MO.stat(bl, "all", c["bc"])
            k = f"run{int(round(q * 100))}"
            d[k], d[k + "_pairs"] = si_["value"], si_["pairs"]
            d[k + "_bt_i"], d[k + "_bs_i"] = si_["boot_task"], si_["boot_scene"]
            d[k + "_bt_c"], d[k + "_bs_c"] = sc_["boot_task"], sc_["boot_scene"]
            if q == 0.25:
                d["paper"] = 100 * up / pp if pp else math.nan
        hp = []
        for (A, B) in c["halves"]:
            a_ = ([scores[prot][u] for u in A], [eps[u] for u in A])
            b_ = ([scores[prot][u] for u in B], [eps[u] for u in B])
            hp += [(a_, b_), (b_, a_)]
        al = MO.alarms(hp)
        d["far_sd"], d["far_max"] = al["far_sd"], al["far_max"]
        dv = DC.decision(prot, c["halves"], c["rec"], scores[prot], with_det=True)
        assert sorted(dv["task_dec10"]) == c["tasks"]
        for B in (5, 10):
            d[f"dec{B}"], d[f"lost{B}"] = dv[f"dec{B}"], dv[f"lost{B}"]
        d["params10"] = dv["params10"]
        d["bdec10"] = DC.boot_dec(dv["task_dec10"], dv["task_dec10"], c["ddraws"])[0]
        d["Cv"] = FR.rule_curves(FR.tables(prot, c["halves"], c["rec"], scores[prot], True, c["tasks"]), c["W"])[0]
        d["n_eps"] = len(c["ids_all"])
        d["n_fail"] = int(sum(eps[u]["label"] for u in c["ids_all"]))
        out[(prot, s)] = d
    rp = {}
    for q in MO.QS:
        bl, _ = MO.pair_sums([([scores["seen"][u] for u in p], [eps[u] for u in p]) for p in C.rep["parts"]], q)
        k = int(round(q * 100))
        for which in ("all", "within", "between"):
            st = MO.stat(bl, which, C.rep["bt"])
            rp[f"{which}{k}"], rp[f"{which}{k}_pairs"], rp[f"{which}{k}_b"] = st["value"], st["pairs"], st["boot_scene"]
    out["rep"] = rp
    return out


def avg_raw(raws):
    if len(raws) == 1:
        return raws[0]
    out = {}
    for key in raws[0]:
        out[key] = {}
        for k, v in raws[0][key].items():
            if isinstance(v, (int, float, np.ndarray)) and not isinstance(v, bool):
                out[key][k] = np.mean([r[key][k] for r in raws], 0)
            else:
                out[key][k] = v
    return out


def iv(x):
    return [float(a) for a in MO.interval(x)]


def summarize(A, S, G, C):
    """A: raw panel of the variant; S: of STAC-Single; G: of all_gbt. Returns (P in e3_screen format, extra dict)."""
    P = dict(suites={}, replicate={}, mean={})
    X = {}
    for prot in PR.PROTOCOLS:
        P["suites"][prot] = {}
        cells = {s: A[(prot, s)] for s in SUITES}
        for s in SUITES:
            a, r = A[(prot, s)], S[(prot, s)]
            fs = FR.summary(a["Cv"], r["Cv"])
            P["suites"][prot][s] = dict(run25=a["run25"], run50=a["run50"], dec10=a["dec10"], lost10=a["lost10"],
                                        fr_primary=fs["primary"])
        m = {k: float(np.mean([c[k] for c in cells.values()])) for k in
             ("run25", "run50", "paper", "far_sd", "far_max", "dec5", "lost5", "dec10", "lost10")}
        x = {}
        for nm, R in (("stac", S), ("gbt", G)):
            for q in (25, 50):
                x[f"d_run{q}_{nm}"] = float(np.mean([A[(prot, s)][f"run{q}"] - R[(prot, s)][f"run{q}"] for s in SUITES]))
                for lev, kk in (("task", "bt"), ("scene", "bs")):
                    for dr, suf in (("ind", "i"), ("cpl", "c")):
                        arr = np.mean([A[(prot, s)][f"run{q}_{kk}_{suf}"] - R[(prot, s)][f"run{q}_{kk}_{suf}"]
                                       for s in SUITES], 0)
                        x[f"d_run{q}_{nm}_{lev}_{dr}"] = iv(arr)
            x[f"d_dec10_{nm}"] = float(np.mean([A[(prot, s)]["dec10"] - R[(prot, s)]["dec10"] for s in SUITES]))
            x[f"d_dec10_{nm}_ci"] = iv(np.mean([A[(prot, s)]["bdec10"] - R[(prot, s)]["bdec10"] for s in SUITES], 0))
            x[f"ref_lost10_{nm}"] = float(np.mean([R[(prot, s)]["lost10"] for s in SUITES]))
            x[f"ref_dec10_{nm}"] = float(np.mean([R[(prot, s)]["dec10"] for s in SUITES]))
            Dm = np.mean([A[(prot, s)]["Cv"] - R[(prot, s)]["Cv"] for s in SUITES], 0)
            sm = FR.summary(Dm, np.zeros_like(Dm))
            for k in ("primary", "at5", "at10"):
                x[f"fr_{k}_{nm}"] = sm[k]
                x[f"fr_{k}_{nm}_ci"] = [float(v) for v in sm[k + "_ci"]]
        for q in (25, 50):
            x[f"level_run{q}_task_ind"] = iv(np.mean([A[(prot, s)][f"run{q}_bt_i"] for s in SUITES], 0))
            x[f"level_run{q}_task_cpl"] = iv(np.mean([A[(prot, s)][f"run{q}_bt_c"] for s in SUITES], 0))
        Dg = np.mean([A[(prot, s)]["Cv"] - C.Cg[(prot, s)] for s in SUITES], 0)
        sg = FR.summary(Dg, np.zeros_like(Dg))
        m.update(d_run25=x["d_run25_stac"], d_dec10=x["d_dec10_stac"],
                 boot_run25_ci=tuple(x["d_run25_stac_task_ind"]), boot_run25_scene_ci=tuple(x["d_run25_stac_scene_ind"]),
                 boot_dec10_ci=tuple(x["d_dec10_stac_ci"]), fr_level=float(np.mean([A[(prot, s)]["Cv"][0].mean()
                                                                                       for s in SUITES])),
                 fr_primary=x["fr_primary_stac"], fr_primary_ci=tuple(x["fr_primary_stac_ci"]), fr_at5=x["fr_at5_stac"],
                 fr_at10=x["fr_at10_stac"], fr_at10_ci=tuple(x["fr_at10_stac_ci"]), fr_vs_gt_primary=sg["primary"],
                 fr_vs_gt_primary_ci=sg["primary_ci"])
        P["mean"][prot] = m
        x["per_suite"] = {s: dict(run25=A[(prot, s)]["run25"], run50=A[(prot, s)]["run50"],
                                  d_run25_stac=A[(prot, s)]["run25"] - S[(prot, s)]["run25"],
                                  d_run25_gbt=A[(prot, s)]["run25"] - G[(prot, s)]["run25"],
                                  far_sd=A[(prot, s)]["far_sd"], dec10=A[(prot, s)]["dec10"],
                                  lost10=A[(prot, s)]["lost10"]) for s in SUITES}
        X[prot] = x
    ra, rs, rg = A["rep"], S["rep"], G["rep"]
    rp = dict(within25=ra["within25"], within25_ci=MO.interval(ra["within25_b"]),
              d_within25=ra["within25"] - rs["within25"], d_within25_ci=MO.interval(ra["within25_b"] - rs["within25_b"]),
              within50=ra["within50"], between25=ra["between25"], all25=ra["all25"],
              w_minus_b25=ra["within25"] - ra["between25"], w_minus_b25_ci=MO.interval(ra["within25_b"] - ra["between25_b"]))
    P["replicate"] = rp
    X["rep"] = dict(d_within25_gbt=ra["within25"] - rg["within25"],
                    d_within25_gbt_ci=iv(ra["within25_b"] - rg["within25_b"]),
                    within25_pairs=ra["within25_pairs"], n_eps_E=C.rep["n"], n_scenes=C.rep["n_scenes"])
    return P, X


ROWS = [  # (row name, direction, kind, list of score tags averaged per draw (seed mean) or ensembled, mode)
    ("stac_single", "ref", "reference", ["stac_single"], "one"),
    ("all_gbt", "ref", "reference", ["all_gbt"], "one"),
    ("d19_rangenorm_cum", "D19", "variant", ["d19_rangenorm_cum"], "one"),
    ("d19_rangenorm_ema", "D19", "variant", ["d19_rangenorm_ema"], "one"),
    ("d19_pos_cum", "D19", "variant", ["d19_pos_cum"], "one"),
    ("d19_or_rank", "D19", "variant", ["d19_or_rank"], "one"),
    ("d18_gru_task", "D18", "variant (seed mean)", [f"d18_gru_task_seed{s}" for s in range(3)], "seedmean"),
    ("d18_gru_task_ens", "D18", "variant (seed ensemble)", [f"d18_gru_task_seed{s}" for s in range(3)], "ens"),
    ("d18_gru_scene", "D18", "variant (seed mean)", [f"d18_gru_scene_seed{s}" for s in range(3)], "seedmean"),
    ("d18_gru_scene_ens", "D18", "variant (seed ensemble)", [f"d18_gru_scene_seed{s}" for s in range(3)], "ens"),
    ("d18_stack", "D18", "variant", ["d18_stack"], "one"),
    ("d9_gbt_hsmean32", "D9", "variant", ["d9_gbt_hsmean32"], "one"),
    ("d9_logit_hsmean32", "D9", "variant", ["d9_logit_hsmean32"], "one"),
    ("sanity_lookup", "sanity", "sanity", ["lookup"], "one"),
    ("sanity_d18_gru_task_shuffled", "sanity", "sanity", ["sanity_d18_gru_task_shuffled"], "one"),
]
for _s in range(3):
    ROWS.append((f"d18_gru_task_seed{_s}", "D18", "single seed", [f"d18_gru_task_seed{_s}"], "one"))
    ROWS.append((f"d18_gru_scene_seed{_s}", "D18", "single seed", [f"d18_gru_scene_seed{_s}"], "one"))


ROWS_B = [  # Q55 (rounds after fc82dc2): appended to r9_screen.tsv by --panel-b
    ("d18b_gru_task", "D18b", "variant (seed mean)", [f"d18b_gru_task_seed{s}" for s in range(3)], "seedmean"),
    ("d18b_gru_task_ens", "D18b", "variant (seed ensemble)", [f"d18b_gru_task_seed{s}" for s in range(3)], "ens"),
    ("d18b_gru_task_rep", "D18b", "variant (seed mean)", [f"d18b_gru_task_rep_seed{s}" for s in range(3)], "seedmean"),
    ("d18b_gru_task_rep_ens", "D18b", "variant (seed ensemble)", [f"d18b_gru_task_rep_seed{s}" for s in range(3)], "ens"),
    ("d18b_gru_scene", "D18b", "variant (seed mean)", [f"d18b_gru_scene_seed{s}" for s in range(3)], "seedmean"),
    ("d18b_gru_scene_ens", "D18b", "variant (seed ensemble)", [f"d18b_gru_scene_seed{s}" for s in range(3)], "ens"),
    ("d18b_stack", "D18b", "variant", ["d18b_stack"], "one"),
    ("control_d18b_gru_task_shuffled", "control", "control (seed mean)",
     [f"control_d18b_gru_task_shuffled_seed{s}" for s in range(3)], "seedmean"),
]
for _n in ("d18b_gru_task", "d18b_gru_task_rep", "d18b_gru_scene", "control_d18b_gru_task_shuffled"):
    for _s in range(3):
        ROWS_B.append((f"{_n}_seed{_s}", "D18b" if not _n.startswith("control") else "control", "single seed",
                       [f"{_n}_seed{_s}"], "one"))


EXTRA_DIFFS = [("d18b_gru_scene", "d18b_gru_task_rep"), ("d18b_gru_scene_ens", "d18b_gru_task_rep_ens"),
               ("d18b_gru_task_rep", "d18b_gru_task"), ("d18b_gru_task_rep_ens", "d18b_gru_task_ens")]


def f1(x, nd=1, sign=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def fci(c, nd=1):
    return f"[{c[0]:+.{nd}f}, {c[1]:+.{nd}f}]"


def panel_all(rowlist=None, append=False, tsv_name="r9_screen.tsv", pkl_name="panel.pkl"):
    rowlist = ROWS if rowlist is None else rowlist
    t0 = time.time()
    lock, devd, rows, eps, inE = load()
    d0 = ST.denied_count()
    C = Cells(rows, eps, inE)
    raw = {}
    loaded = {}

    def get(tag):
        if tag not in loaded:
            p = SC / f"{tag}.pkl"
            loaded[tag] = loadsc(tag) if p.exists() else None
        return loaded[tag]

    def rawof(tag):
        if tag not in raw:
            raw[tag] = raw_panel(get(tag)["scores"], C)
        return raw[tag]
    S, G = rawof("stac_single"), rawof("all_gbt")
    out_rows, details, Araw = [], {}, {}
    for name, direction, kind, tags, mode in rowlist:
        ds = [get(t) for t in tags]
        meta = dict(variant=name, direction=direction, kind=kind, privileged=0, commit=ARGS.commit,
                    date=time.strftime("%Y-%m-%d %H:%M"), data="complete", suites=",".join(SUITES))
        if any(d is None for d in ds):
            meta.update(status="not run", cpu_seconds="", wall_seconds="")
            out_rows.append(E.flat(name, meta, {}, {}))
            details[name] = dict(meta=meta)
            continue
        st = "ok" if all(d["status"] == "ok" for d in ds) else ",".join(sorted({d["status"] for d in ds}))
        cpu = sum(d["cpu"] for d in ds)
        if st == "ok" and cpu > BUDGET:
            st = "over_budget"
        meta.update(status=st, cpu_seconds=round(cpu, 1), wall_seconds=round(sum(d["wall"] for d in ds), 1))
        infos = {t: d["infos"] for t, d in zip(tags, ds)}
        if st != "ok" and not all(d["scores"] is not None for d in ds):
            out_rows.append(E.flat(name, meta, {}, infos))
            details[name] = dict(meta=meta, errors=[d["err"] for d in ds])
            continue
        if mode == "seedmean":
            A = avg_raw([rawof(t) for t in tags])
        elif mode == "ens":
            ens = {p: {u: np.mean([d["scores"][p][u] for d in ds], 0) for u in ds[0]["scores"][p]} for p in PR.PROTOCOLS}
            A = raw_panel(ens, C)
        else:
            A = rawof(tags[0])
        P, X = summarize(A, S, G, C)
        Araw[name] = A
        out_rows.append(E.flat(name, meta, P, infos))
        details[name] = dict(meta=meta, panel=P, extra=X, infos=infos,
                             strip_fit=[d.get("strip_fit") for d in ds], denied=[d.get("denied") for d in ds],
                             params10={f"{p}|{s}": A[(p, s)]["params10"] for (p, s) in C.c})
        if name == "sanity_lookup":
            ok = all(abs(A[(p, s)][k] - 50.0) < 1e-9 for (p, s) in C.c for k in ("run25", "run50"))
            details[name]["lookup_50_check"] = ok
            print("lookup check (same-task AUROC = 50.0 in every suite / protocol / window):", ok)
    # row-vs-row differences on the same draws (Q55 (c)): same-task q.25 / q.50 with independent draws, frontier
    for a_, b_ in EXTRA_DIFFS:
        if a_ in Araw and b_ in Araw:
            A, B = Araw[a_], Araw[b_]
            dd = {}
            for prot in PR.PROTOCOLS:
                x = {}
                for q in (25, 50):
                    x[f"d_run{q}"] = float(np.mean([A[(prot, s)][f"run{q}"] - B[(prot, s)][f"run{q}"] for s in SUITES]))
                    for lev, kk in (("task", "bt"), ("scene", "bs")):
                        x[f"d_run{q}_{lev}_ind"] = iv(np.mean([A[(prot, s)][f"run{q}_{kk}_i"] - B[(prot, s)][f"run{q}_{kk}_i"]
                                                               for s in SUITES], 0))
                Dm = np.mean([A[(prot, s)]["Cv"] - B[(prot, s)]["Cv"] for s in SUITES], 0)
                sm = FR.summary(Dm, np.zeros_like(Dm))
                x["fr_primary"], x["fr_primary_ci"] = sm["primary"], list(sm["primary_ci"])
                x["d_dec10"] = float(np.mean([A[(prot, s)]["dec10"] - B[(prot, s)]["dec10"] for s in SUITES]))
                x["d_dec10_ci"] = iv(np.mean([A[(prot, s)]["bdec10"] - B[(prot, s)]["bdec10"] for s in SUITES], 0))
                dd[prot] = x
            rw = A["rep"]["within25"] - B["rep"]["within25"]
            dd["rep_d_within25"], dd["rep_d_within25_ci"] = rw, iv(A["rep"]["within25_b"] - B["rep"]["within25_b"])
            details[a_].setdefault("vs_rows", {})[b_] = dd
    # reproduction of the harness panel through this panel's COUPLED draws (reference rows)
    chk = {}
    for name in [n for n in ("stac_single", "all_gbt") if n in details]:
        old = json.loads((OD / "rows" / f"{name}.json").read_text())["panel"]
        X = details[name]["extra"]
        P = details[name]["panel"]
        dd = []
        for prot in PR.PROTOCOLS:
            om = old["mean"][prot]
            dd += [abs(P["mean"][prot][k] - om[k]) for k in ("run25", "run50", "paper", "dec10", "lost10", "dec5", "lost5",
                                                              "far_sd", "far_max", "d_run25", "d_dec10", "fr_primary",
                                                              "fr_vs_gt_primary", "fr_level")]
            dd += [abs(a - b) for a, b in zip(X[prot]["d_run25_stac_task_cpl"], om["boot_run25_ci"])]
            dd += [abs(a - b) for a, b in zip(X[prot]["d_run25_stac_scene_cpl"], om["boot_run25_scene_ci"])]
            dd += [abs(a - b) for a, b in zip(X[prot]["d_dec10_stac_ci"], om["boot_dec10_ci"])]
            dd += [abs(a - b) for a, b in zip(P["mean"][prot]["fr_primary_ci"], om["fr_primary_ci"])]
        orp = old["replicate"]
        dd += [abs(P["replicate"][k] - orp[k]) for k in ("within25", "d_within25", "within50", "between25", "all25",
                                                          "w_minus_b25")]
        chk[name] = dict(max_abs_diff_vs_harness_json=float(max(dd)), n=len(dd))
    # write
    tsv = OD / tsv_name
    with open(tsv, "a" if append else "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=E.COLS, delimiter="\t", extrasaction="ignore")
        if not append:
            w.writeheader()
        for r in out_rows:
            w.writerow(r)
    (OD / "rows").mkdir(exist_ok=True)
    for name, d in details.items():
        (OD / "rows" / f"r9_{name}.json").write_text(json.dumps(d, indent=1, default=lambda x: x.tolist()
                                                                 if isinstance(x, np.ndarray) else str(x)) + "\n")
    res = dict(details=details, panel_check=chk, denied=ST.denied_count() - d0, seconds=round(time.time() - t0, 1))
    with open(RUN / "scratch/r9" / pkl_name, "wb") as fh:
        pickle.dump(res, fh)
    print(json.dumps(chk, indent=1))
    print(f"panel written ({time.time() - t0:.0f} s); lock denied {res['denied']}")
    assert res["denied"] == 0


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--repro", action="store_true")
    ap.add_argument("--fit", default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--panel", action="store_true")
    ap.add_argument("--panel-b", action="store_true", help="Q55 rows: appended to r9_screen.tsv, scratch/r9/panel_b.pkl")
    ap.add_argument("--commit", default="none")
    ARGS = ap.parse_args()
    if ARGS.repro:
        repro()
    elif ARGS.fit:
        tag = ARGS.tag or (ARGS.fit + (f"_seed{ARGS.seed}" if ARGS.seed is not None else ""))
        fit_one(ARGS.fit, ARGS.seed, tag)
    elif ARGS.panel:
        panel_all()
    elif ARGS.panel_b:
        panel_all(ROWS_B, append=True, pkl_name="panel_b.pkl")


ARGS = None
if __name__ == "__main__":
    main()
