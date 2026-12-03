"""[exp-E3] Harness verification: the own-rollout harness (src/method_own) against the existing audited scripts on the
SAME valid keys.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_verify.py --ref scratch/g0b/out/dry4/root [--out DIR]

REF = a G0B overlay root (scripts/g0b_valid.py; its own-audit and replicate steps were run there by the real
pipelines, ownaudit_*.py and rep_*.py, on the valid sets with the GPU-0 refusal hook on). Checks:
  V1  per-call features of the feature store == REF's ownaudit_dataset arrays (audit_calls.npz: tce, stac_energy,
      samp_var, stac_multi, acm, instr_gap) and REF's rep_dataset arrays (results/rep/calls.npz, campaign 2).
  V2  fold construction (src/method_own/folds.py) == REF's ownaudit_folds.py fold files.
  V3  STAC-Single same-task at-risk AUROC (q = .25, .50; and pooled q = .25) on every own-audit setting / protocol:
      src/method_own/metrics (store features, own folds) == scripts/cv_metrics.bench_rows (the own-audit metric code)
      run on REF's baseline score files (ownaudit_baselines.py output) with cv_lib pointed at REF.
  V4  exact-replicate set E == REF's results/rep/episodes.csv in_E; matched-pair share of STAC-Single (q = .25, .50,
      all failure types; point, pairs, scene and task intervals): src/method_own/metrics == REF's
      results/rep/A4_matched_pairs.csv (rep_analysis.py output) on REF's episode set; and == rep_analysis.pair_stats
      called directly on store data.
  V5  within / between-scene split: src/method_own/metrics contrasts all / within / between == rep_decomp.Decomp
      (contrasts a / b / c, point and both intervals) called directly on the same store data.
Out: <out>/e3_harness_verification.md (+ json). PARTIAL line when the valid sets are incomplete.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
from method_own import store as ST  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import folds as FO  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import valid as VD  # noqa: E402

FEATS = ["tce", "stac_energy", "samp_var", "stac_multi", "acm", "instr_gap"]
REPORT = []
RES = {}


def say(s=""):
    REPORT.append(s)
    print(s, flush=True)


def stac(e):
    return np.cumsum(e["tce"])


# ------------------------------------------------------------------------------------------------ V1
def v1(ref):
    out = {}
    d = ref / "results/own/audit/dataset"
    tab = json.loads((d / "audit_eps.json").read_text())
    if isinstance(tab, dict):          # G0B dry runs wrap json outputs: {"_PARTIAL_DATA": ..., "_wrapped": [...]}
        tab = tab["_wrapped"]
    z = np.load(d / "audit_calls.npz")
    off = z["call_off"]
    mx = defaultdict(float)
    n = 0
    for i, r in enumerate(tab):
        e = ST.episode(r["audit_id"])
        lo, hi = int(off[i]), int(off[i + 1])
        for f in FEATS:
            mx[f] = max(mx[f], float(np.max(np.abs(z[f"{f}_e"][lo:hi] - e[f]))))
        assert e["label"] == r["label"] and e["n_calls"] == r["length"]
        n += 1
    out["c1"] = dict(n=n, maxdiff=dict(mx))
    zr = np.load(ref / "results/rep/calls.npz")
    mx2 = defaultdict(float)
    n2 = 0
    for i, k in enumerate(zr["keys"]):
        k = str(k)
        if "|seed0|" in k or "|seed1|" in k:
            continue
        e = ST.episode(k)
        lo, hi = int(zr["off"][i]), int(zr["off"][i + 1])
        for f in FEATS:
            if f in zr.files:
                mx2[f] = max(mx2[f], float(np.max(np.abs(zr[f][lo:hi] - e[f]))))
        n2 += 1
    out["c2"] = dict(n=n2, maxdiff=dict(mx2))
    return out


# ------------------------------------------------------------------------------------------------ V2/V3
def prepare_ref(ref):
    """Copy REF's own-audit folds and the stac_single / task_prior baseline files into scratch/e3/ref_copy/<name>,
    removing the G0B dry-run banner ({"_PARTIAL_DATA": ..., "_wrapped": ...}) from json files (cv_lib reads plain
    json). The copy is refreshed on every call."""
    import shutil
    src = ref / "results/own/audit"
    dst = RUN / "scratch/e3/ref_copy" / (ref.parent.name + "_" + ref.name)
    if dst.exists():
        shutil.rmtree(dst)
    files = list((src / "folds").rglob("*.json")) + [q for d in ["stac_single", "task_prior"]
                                                      for q in (src / "baselines").glob(f"*/*/{d}/*")]
    for p in files:
        o = dst / p.relative_to(src)
        o.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".json":
            j = json.loads(p.read_text())
            if isinstance(j, dict) and "_PARTIAL_DATA" in j:
                j = j["_wrapped"] if "_wrapped" in j else {k: v for k, v in j.items() if k != "_PARTIAL_DATA"}
            o.write_text(json.dumps(j))
        else:
            shutil.copy2(p, o)
    (dst / "COPIED_FROM.txt").write_text(f"copy of {src} (folds, baselines stac_single / task_prior), banner removed\n")
    return dst


def v3(ref):
    import cv_lib as L
    import ownaudit_lib as OL
    import cv_metrics as M
    aud = prepare_ref(ref)      # unwrapped copy of ref/results/own/audit (folds, baselines)
    L.CV = aud
    sets = json.loads((aud / "folds/settings.json").read_text())["settings"]
    print("REF settings", sets, flush=True)
    L.BENCHMARKS = sets
    L.UNSEEN_GROUPS = {b: 5 for b in sets}
    L.PROBES = []
    L.BASELINES = ["stac_single", "task_prior"]
    L.WINDOWS = ["q025", "q050"]
    L.PER_TASK_EMB = set(sets)
    L.cut_for = OL.cut_for
    L.meta.cache_clear()
    out = {}
    rows_ref = {}
    for b in sets:
        rows, _, missing = M.bench_rows(b)
        for r in rows:
            if r["fold"] == "ALL" and r["detector"] in ("stac_single", "task_prior"):
                rows_ref[(b, r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"])] = r
    # own: folds from the store's campaign-1 table, scores from the store's features
    recs = VD.records(1)
    E = {r["uid"]: dict(suite=r["bench"], task=r["task"], init=int(r["init"]), seed=int(r["seed"]),
                        label=int(not r["success"]), group=f"{r['task']}|init{r['init']}") for r in recs}
    per_suite, _ = FO.all_folds(E)
    out["folds"] = FO.check_against_audit(per_suite, aud / "folds")
    cmp_rows = []
    for b in sets:
        suites = [b] if b != "all40" else list(per_suite)
        for prot in ("seen", "unseen"):
            for det in ("stac_single", "task_prior"):
                units = []
                for k in range(5):
                    ids = sorted(i for s in suites for i in per_suite[s][f"{prot}_{k}"]["test"])
                    tr = [i for s in suites for i in per_suite[s][f"{prot}_{k}"]["train"]]
                    eps = [ST.episode(i) for i in ids]
                    if det == "stac_single":
                        sc = [stac(e) for e in eps]
                    else:
                        nf, nn = Counter(), Counter()
                        for i in tr:
                            nn[E[i]["task"]] += 1
                            nf[E[i]["task"]] += E[i]["label"]
                        gr = sum(nf.values()) / max(sum(nn.values()), 1)
                        sc = [np.full(e["length"], (nf[e["task"]] + 1) / (nn[e["task"]] + 2) if nn[e["task"]] else gr)
                              for e in eps]
                    units.append((sc, eps))
                for q, w in ((0.25, "q025"), (0.50, "q050")):
                    bl, (up, pp) = MO.pair_sums(units, q)
                    mine = MO.stat(bl, "all")
                    r = rows_ref.get((b, prot, det, w, "atrisk", "within"))
                    cmp_rows.append(dict(setting=b, protocol=prot, detector=det, window=w, metric="same-task at-risk",
                                         mine=mine["value"], ref=100 * r["auroc"] if r else math.nan,
                                         pairs_mine=mine["pairs"], pairs_ref=r["n_pairs"] if r else -1))
                    if q == 0.25:
                        rp = rows_ref.get((b, prot, det, w, "all", "pooled"))
                        cmp_rows.append(dict(setting=b, protocol=prot, detector=det, window=w, metric="pooled (paper)",
                                             mine=100 * up / pp if pp else math.nan, ref=100 * rp["auroc"] if rp else math.nan,
                                             pairs_mine=int(pp), pairs_ref=rp["n_pairs"] if rp else -1))
    out["rows"] = cmp_rows
    return out


# ------------------------------------------------------------------------------------------------ V4/V5
Row = namedtuple("Row", "uid task init seed fail n_calls type t_event campaign")


class FakeD:
    """Duck-typed rep_analysis.Data built from the feature store (SmolVLA, LIBERO-10)."""

    def __init__(self, eps, inE, n_boot=2000):
        import rep_common as RC
        self.policy, self.name, self.replan, self.limit_calls, self.B = "smolvla", "SmolVLA", 10, 50, n_boot
        self.tasks = sorted({e["task"] for e in eps})
        self.tix = {t: i for i, t in enumerate(self.tasks)}
        self.inits = sorted({(e["task"], int(e["init"])) for e in eps})
        self.gix = {g: i for i, g in enumerate(self.inits)}
        self.g_task = np.array([self.tix[t] for t, _ in self.inits])
        self.E = defaultdict(dict)
        self.series = {}
        for e in eps:
            pv = ST.privileged(e["uid"])["label"]
            r = Row(e["uid"], e["task"], int(e["init"]), e["seed"], e["label"], e["n_calls"], pv["type"],
                    pv.get("t_event"), e["campaign"])
            if inE[e["uid"]]:
                self.E[(e["task"], int(e["init"]))][e["uid"]] = r
            self.series[e["uid"]] = dict(tce=e["tce"], stac_single=np.cumsum(e["tce"]),
                                         stac_energy=np.cumsum(e["stac_energy"]), samp_var=e["samp_var"],
                                         samp_var_cum=np.cumsum(e["samp_var"]))
        self.n = np.array([len(self.E.get(g, {})) for g in self.inits])
        self.k = np.array([sum(r.fail for r in self.E.get(g, {}).values()) for g in self.inits])
        self.W = RC.boot_weights(self.g_task, n_boot, 20261118)
        self.avail = ["stac_single", "tce", "stac_energy", "samp_var", "samp_var_cum"]

    def wsets(self):
        return {"init": self.W["init"], "task": self.W["task"]}


def l10_eps(keys=None):
    idx, _ = ST.index()
    eps = [ST.episode(r["uid"]) for r in idx if r["suite"] == "libero_10" and (keys is None or r["uid"] in keys)]
    return eps


def mine_rep(eps, inE, q, which="within"):
    c = max(1, math.ceil(q * 50))
    E = [e for e in eps if inE[e["uid"]]]
    units = [([stac(e) for e in E], E)]
    bl, _ = MO.pair_sums(units, q)
    scene_task = {f"{t}|init{i}": t for t, i in sorted({(e["task"], int(e["init"])) for e in eps})}
    bt = MO.Boot(scene_task)
    return MO.stat(bl, which, bt), c


def v4(ref):
    import rep_analysis as RA
    out = {}
    rows = list(csv.DictReader(l for l in open(ref / "results/rep/episodes.csv") if not l.startswith("#")))
    keys = {r["key"] for r in rows}
    ref_inE = {r["key"]: int(r["in_E"]) == 1 for r in rows}
    eps = l10_eps(keys)
    inE, tw = RS.in_E(eps)
    out["n_ref_eps"] = len(rows)
    out["n_store_eps_on_ref_keys"] = len(eps)
    out["in_E_disagree"] = sum(inE[k] != ref_inE[k] for k in ref_inE if k in inE)
    a4 = {}
    for r in csv.DictReader(l for l in open(ref / "results/rep/A4_matched_pairs.csv") if not l.startswith("#")):
        if r["detector"] == "stac_single" and r["fail_type"] == "ALL" and r["pairs"] == "E":
            a4[r["window"]] = r
    D = FakeD(eps, inE)
    P = RA.build_pairs(D, "E")
    ps = {(r["detector"], r["window"], r["fail_type"]): r for r in RA.pair_stats(D, P, D.wsets())}
    cmpr = []
    for q in (0.25, 0.50):
        w = f"q={q:.2f}"
        m, c = mine_rep(eps, inE, q)
        lo_s, hi_s = MO.interval(m["boot_scene"])
        lo_t, hi_t = MO.interval(m["boot_task"])
        r = a4.get(w)
        d = ps[("stac_single", w, "ALL")]
        cmpr.append(dict(window=w, mine=m["value"], mine_pairs=m["pairs"], mine_scene=(lo_s, hi_s), mine_task=(lo_t, hi_t),
                         ref_csv=100 * float(r["share"]), ref_csv_pairs=int(r["n_pairs"]),
                         ref_csv_scene=(100 * float(r["init_lo"]), 100 * float(r["init_hi"])),
                         ref_csv_task=(100 * float(r["task_lo"]), 100 * float(r["task_hi"])),
                         direct=100 * d["share"], direct_pairs=d["n_pairs"],
                         direct_scene=(100 * d["init_lo"], 100 * d["init_hi"])))
    out["pairs"] = cmpr
    return out


def v5(eps_all=None):
    import rep_decomp as RD
    eps = l10_eps()
    inE, tw = RS.in_E(eps)
    D = FakeD(eps, inE)
    out = []
    for q in (0.25, 0.50):
        c = max(1, math.ceil(q * 50))
        dec = RD.Decomp(D, c)
        score = {u: float(np.max(D.series[u]["stac_single"][:c])) for u in D.series}
        res = dec.stats([dec.sums(score, 0)])
        for which, con in (("all", "a"), ("within", "b"), ("between", "c")):
            m, _ = mine_rep(eps, inE, q, which)
            out.append(dict(q=q, contrast=con, mine=m["value"], ref=100 * res[con]["point"],
                            mine_scene=MO.interval(m["boot_scene"]), ref_scene=MO.interval(100 * res[con]["init"]),
                            mine_task=MO.interval(m["boot_task"]), ref_task=MO.interval(100 * res[con]["task"]),
                            pairs_mine=m["pairs"], pairs_ref=res[con]["pairs"]))
    return out, dict(n_eps=len(eps), n_E=sum(inE.values()), exact_twin_scenes=sum(bool(v) for v in tw.values()),
                     scenes=len(tw))


def close(a, b, tol=1e-9):
    if isinstance(a, (tuple, list)):
        return all(close(x, y, tol) for x, y in zip(a, b))
    return (math.isnan(a) and math.isnan(b)) or abs(a - b) <= tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=str(RUN / "scratch/g0b/out/dry4/root"))
    ap.add_argument("--out", default=str(RUN / "results/method_own/dry"))
    a = ap.parse_args()
    ref = Path(a.ref)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    have = sum(VD.valid_info(c)["present"] for c in (1, 2))
    tot = sum(VD.valid_info(c)["planned"] for c in (1, 2))
    if have < tot:
        say(f"PARTIAL DATA — {have} of {tot} keys")
        say()
    say("# Harness verification of the own-rollout screening harness ([exp-E3], scripts/e3_verify.py)")
    say()
    ov = ref / "G0B_OVERLAY.json"
    what = (f"G0B overlay root (built {json.loads(ov.read_text()).get('built')}, mode {json.loads(ov.read_text()).get('mode')})"
            if ov.exists() else "the run directory after the G0B rebuild (results/own: "
            + " ".join((ref / "results/own/REBUILT_FROM_VALID.txt").read_text().splitlines()[1:2]) + "; results/rep: "
            + " ".join((ref / "results/rep/REBUILT_FROM_VALID.txt").read_text().splitlines()[1:2]) + ")")
    say(f"Reference: {ref} = {what}, in which the real own-audit / replicate pipelines ran on the valid sets. Store: "
        f"cache/e3 (scripts/e3_features.py). Tolerance for 'equal': |diff| <= 1e-9 (points of AUROC x 100).")
    say()
    r1 = v1(ref)
    RES["V1"] = r1
    say(f"**V1 features.** Campaign 1: {r1['c1']['n']} episodes vs REF audit_calls.npz, max |diff| "
        + ", ".join(f"{k} {v:.1e}" for k, v in r1["c1"]["maxdiff"].items())
        + f". Campaign 2: {r1['c2']['n']} episodes vs REF results/rep/calls.npz, max |diff| "
        + ", ".join(f"{k} {v:.1e}" for k, v in r1["c2"]["maxdiff"].items()) + ".")
    say()
    r3 = v3(ref)
    RES["V3"] = r3
    nf = sum(len(d) for d in r3["folds"].values())
    neq = sum(v == "equal" for d in r3["folds"].values() for v in d.values())
    say(f"**V2 folds.** {neq} of {nf} own-audit fold files equal (train / val / test id lists) to REF's ownaudit_folds.py output.")
    say()
    ok3 = sum(close(r["mine"], r["ref"]) and r["pairs_mine"] == r["pairs_ref"] for r in r3["rows"])
    say(f"**V3 same-task / pooled AUROC (cv_metrics.bench_rows on REF's ownaudit_baselines scores vs this harness).** "
        f"{ok3} of {len(r3['rows'])} numbers equal (value and pair count).")
    say()
    say("| setting | protocol | detector | window | metric | harness | cv_metrics (REF) | pairs harness | pairs REF | equal |")
    say("|---|---|---|---|---|---|---|---|---|---|")
    for r in r3["rows"]:
        say(f"| {r['setting']} | {r['protocol']} | {r['detector']} | {r['window']} | {r['metric']} | {r['mine']:.4f} | "
            f"{r['ref']:.4f} | {r['pairs_mine']} | {r['pairs_ref']} | {'yes' if close(r['mine'], r['ref']) and r['pairs_mine'] == r['pairs_ref'] else 'NO'} |")
    say()
    r4 = v4(ref)
    RES["V4"] = r4
    say(f"**V4 replicate set and matched pairs.** REF episode table {r4['n_ref_eps']} LIBERO-10 episodes (store has "
        f"{r4['n_store_eps_on_ref_keys']} of them); in_E disagreements: {r4['in_E_disagree']}.")
    say()
    say("| window | harness share | pairs | scene interval | task interval | REF A4 csv share | pairs | scene interval | task interval | rep_analysis.pair_stats direct | pairs | equal (all) |")
    say("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in r4["pairs"]:
        eq = close(r["mine"], r["ref_csv"]) and r["mine_pairs"] == r["ref_csv_pairs"] and close(r["mine_scene"], r["ref_csv_scene"]) \
            and close(r["mine_task"], r["ref_csv_task"]) and close(r["mine"], r["direct"]) and r["mine_pairs"] == r["direct_pairs"]
        say(f"| {r['window']} | {r['mine']:.4f} | {r['mine_pairs']} | [{r['mine_scene'][0]:.3f}, {r['mine_scene'][1]:.3f}] | "
            f"[{r['mine_task'][0]:.3f}, {r['mine_task'][1]:.3f}] | {r['ref_csv']:.4f} | {r['ref_csv_pairs']} | "
            f"[{r['ref_csv_scene'][0]:.3f}, {r['ref_csv_scene'][1]:.3f}] | [{r['ref_csv_task'][0]:.3f}, {r['ref_csv_task'][1]:.3f}] | "
            f"{r['direct']:.4f} | {r['direct_pairs']} | {'yes' if eq else 'NO'} |")
    say()
    r5, info5 = v5()
    RES["V5"] = r5
    say(f"**V5 scene decomposition (STAC-Single; all current store data: {info5['n_eps']} LIBERO-10 episodes, "
        f"{info5['n_E']} in E, {info5['exact_twin_scenes']} of {info5['scenes']} scenes with an exact seed-1 twin) — "
        "harness vs rep_decomp.Decomp called on the same data.**")
    say()
    say("| q | contrast | harness | rep_decomp | pairs harness | pairs rep_decomp | scene interval harness | rep_decomp | task interval harness | rep_decomp | equal |")
    say("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in r5:
        eq = close(r["mine"], r["ref"]) and close(r["mine_scene"], r["ref_scene"], 1e-7) and close(r["mine_task"], r["ref_task"], 1e-7) \
            and r["pairs_mine"] == int(r["pairs_ref"])
        say(f"| {r['q']:.2f} | {r['contrast']} | {r['mine']:.4f} | {r['ref']:.4f} | {r['pairs_mine']} | {int(r['pairs_ref'])} | "
            f"[{r['mine_scene'][0]:.3f}, {r['mine_scene'][1]:.3f}] | [{r['ref_scene'][0]:.3f}, {r['ref_scene'][1]:.3f}] | "
            f"[{r['mine_task'][0]:.3f}, {r['mine_task'][1]:.3f}] | [{r['ref_task'][0]:.3f}, {r['ref_task'][1]:.3f}] | {'yes' if eq else 'NO'} |")
    say()
    say(f"({time.time() - t0:.0f} s)")
    (out / "e3_harness_verification.md").write_text("\n".join(REPORT) + "\n")
    (out / "e3_harness_verification.json").write_text(json.dumps(RES, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
