"""[exp-E3] Screening runner of the own-rollout harness: one variant, development data only, fixed CPU budget.

  source env.sh; export CUDA_VISIBLE_DEVICES=""; nice -n 15 python -B scripts/e3_screen.py --variant NAME \
      [--dry --suites libero_10] [--commit HASH]

Protocol: cache/e3/protocol{_dry}/ (scripts/e3_protocol.py). The store's guard refuses every locked episode.
For each protocol (seen, unseen) and inner part j in {0, 1}: the variant is fitted on the campaign-1 development
episodes of the requested suites whose part != j (labels visible) and scores every development episode of part j
(campaign 1 and, for LIBERO-10, campaign 2; labels stripped before score()). Panel (src/method_own/metrics.py,
decision.py), per suite and as the mean over suites:
  run25 / run50     same-task at-risk AUROC (campaign 1), pairs inside one part; pooled q = .25 ('paper')
  far_sd / far_max  alarms at alpha = .15 (tau from one half's successes, alarms on the other half, inside a part)
  dec10 / lost10, dec5 / lost5   gate + per-task timer + alarm (seen) / pooled timer + alarm (unseen); parameters on
                    one half, evaluated on the other, both directions, inside a part
  frontier (DR-M5)  src/method_own/frontier.py: failing time saved vs realised loss over budgets 1-15 %, parameters on one
                    half, evaluated on the other; mean difference over realised loss 3-12 % and at 5 % / 10 % against
                    gate + timer + STAC-Single alarm (and against gate + timer); task bootstrap of the whole procedure.
                    The fixed-budget dec10 / dec5 stay as a second column.
  replicate panel (LIBERO-10, seen-protocol parts, exact-replicate set E of campaigns 1 + 2): matched pairs inside
                    a scene (within25 / within50), between-scene and all same-task pairs, within - between; for the
                    twin-scene rows (replicate_twin_*, a scene-level score) matched pairs are 'not defined'.
  paired intervals against STAC-Single (computed in the same run on the same episodes): run25 difference with
                    scene-within-task and task bootstrap; within25 difference (scene bootstrap); dec10 difference
                    (task bootstrap); the mean over suites per draw.
Budget: 60 CPU-minutes per variant (fits + scoring); over budget -> status over_budget, no panel.
Output: --dry -> results/method_own/dry/screen_dry.tsv + dry/rows/<variant>.json (first line / field PARTIAL);
        otherwise results/method_own/screen.tsv (+ rows/<variant>.json) and the leaderboard screen.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
import traceback
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import store as ST  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import decision as DC  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import valid as VD  # noqa: E402
from method_own import variants as VR  # noqa: E402

BUDGET_CPU_S = 3600.0
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
SHORT = {"libero_10": "L10", "libero_spatial": "spatial", "libero_goal": "goal", "libero_object": "object"}


class OverBudget(RuntimeError):
    pass


class Ctx:
    def __init__(self, protocol, part, twin):
        self.protocol, self.part = protocol, part
        self._twin = twin

    def hidden(self, uid):
        return ST.hidden(uid)

    def twin_outcomes(self, uid, m):
        return self._twin(uid, m)


def strip(e):
    return {k: v for k, v in e.items() if k != "label"}


def load_dev(pdir, suites):
    lock, devd = PR.load(pdir)
    ST.set_lock(lock["locked_uids"], name=f"seen_{PR.LOCK_FOLD}+unseen_{PR.LOCK_FOLD} test ({pdir.name})")
    rows = [r for r in devd["dev"] if r["suite"] in suites]
    eps = {r["uid"]: ST.episode(r["uid"]) for r in rows}
    return lock, devd, {r["uid"]: r for r in rows}, eps


def make_twin(eps, inE):
    by = defaultdict(list)
    for u, e in eps.items():
        if e["suite"] == "libero_10" and inE.get(u):
            by[e["scene"]].append(e)
    for g in by:
        by[g].sort(key=lambda e: e["seed"])

    def twin(uid, m):
        e = eps[uid]
        others = [x for x in by.get(e["scene"], []) if x["uid"] != uid]
        if not others:
            return math.nan, 0
        after = [x for x in others if x["seed"] > e["seed"]] + [x for x in others if x["seed"] < e["seed"]]
        use = after[:m]
        return float(np.mean([x["label"] for x in use])), len(use)
    return twin


def run_variant(name, rows, eps, suites, cpu0):
    """Fit / score for both protocols and parts. Returns {prot: {uid: score}}, infos."""
    inE, _ = RS.in_E([e for e in eps.values() if e["suite"] == "libero_10"])
    twin = make_twin(eps, inE)
    out, infos = {}, {}
    for prot in PR.PROTOCOLS:
        out[prot] = {}
        for j in (0, 1):
            fit = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] != j and r["campaign"] == 1]
            tgt = [eps[u] for u, r in rows.items() if r[f"part_{prot}"] == j]
            v = VR.make(name)
            ctx = Ctx(prot, j, twin)
            v.fit(fit, ctx)
            sc = v.score([strip(e) for e in tgt], ctx)
            for e, s in zip(tgt, sc):
                s = np.asarray(s, float)
                assert s.shape == (e["n_calls"],) and np.isfinite(s).all(), (name, prot, j, e["uid"])
                out[prot][e["uid"]] = s
            infos[f"{prot}_{j}"] = v.info
            if time.process_time() - cpu0 > BUDGET_CPU_S:
                raise OverBudget(f"{name}: {time.process_time() - cpu0:.0f} CPU-s after {prot} part {j}")
    return out, infos, inE


def rec_of(eps, ids):
    return {i: dict(task_id=eps[i]["task"], label=int(eps[i]["label"]), length=int(eps[i]["n_calls"])) for i in ids}


def panel(name, scores, ref, rows, eps, inE, suites, no_det=False, scene_score=False):
    """scores / ref: {prot: {uid: per-call}}; ref = STAC-Single (for the paired intervals)."""
    P = dict(suites={}, replicate={})
    for prot in PR.PROTOCOLS:
        for s in suites:
            ids = [u for u, r in rows.items() if r["suite"] == s and r["campaign"] == 1]
            if not ids:
                continue
            cell = {}
            parts = [[u for u in ids if rows[u][f"part_{prot}"] == j] for j in (0, 1)]
            halves = [([u for u in p if rows[u][f"half_{prot}"] == 0], [u for u in p if rows[u][f"half_{prot}"] == 1])
                      for p in parts]
            scene_task = {eps[u]["scene"]: eps[u]["task"] for u in ids}
            bt = MO.Boot(scene_task)
            if not no_det:
                for q in MO.QS:
                    bl_v, (up, pp) = MO.pair_sums([([scores[prot][u] for u in p], [eps[u] for u in p]) for p in parts], q)
                    bl_r, _ = MO.pair_sums([([ref[prot][u] for u in p], [eps[u] for u in p]) for p in parts], q)
                    sv, sr = MO.stat(bl_v, "all", bt), MO.stat(bl_r, "all", bt)
                    k = f"run{int(round(q * 100))}"
                    cell[k] = sv["value"]
                    cell[f"{k}_pairs"] = sv["pairs"]
                    if q == 0.25:
                        cell["paper"] = 100 * up / pp if pp else math.nan
                        cell["_boot_run25"] = sv["boot_task"] - sr["boot_task"]
                        cell["_boot_run25_scene"] = sv["boot_scene"] - sr["boot_scene"]
                        cell["d_run25"] = sv["value"] - sr["value"]
                hp = []
                for (A, B) in halves:
                    a_ = ([scores[prot][u] for u in A], [eps[u] for u in A])
                    b_ = ([scores[prot][u] for u in B], [eps[u] for u in B])
                    hp += [(a_, b_), (b_, a_)]
                cell.update(MO.alarms(hp))
            ids_all = [u for p in parts for u in p]
            rec = rec_of(eps, ids_all)
            dv = DC.decision(prot, halves, rec, scores[prot], with_det=not no_det)
            dr = DC.decision(prot, halves, rec, ref[prot], with_det=True)
            tasks = sorted(set(dv["task_dec10"]) | set(dr["task_dec10"]))
            rng = np.random.default_rng(MO.BOOT_SEED + SUITES.index(s) + (0 if prot == "seen" else 50))
            draws = rng.integers(0, len(tasks), (MO.N_BOOT, len(tasks)))
            bv, br = DC.boot_dec(dv["task_dec10"], dr["task_dec10"], draws)
            for B in (5, 10):
                cell[f"dec{B}"] = dv[f"dec{B}"]
                cell[f"lost{B}"] = dv[f"lost{B}"]
                cell[f"params{B}"] = dv[f"params{B}"]
            cell["d_dec10"] = dv["dec10"] - dr["dec10"]
            cell["_boot_dec10"] = bv - br
            cell["ref_dec10"], cell["ref_lost10"] = dr["dec10"], dr["lost10"]
            # DR-M5 frontier (budgets 1-15 %), against gate + timer + STAC-Single alarm and against gate + timer
            fc = FR.cell(prot, halves, rec, scores[prot], ref[prot], not no_det,
                         MO.BOOT_SEED + 7 + SUITES.index(s) + (0 if prot == "seen" else 50))
            fs = FR.summary(fc["Cv"], fc["Cr"])
            fg = FR.summary(fc["Cv"], fc["Cg"])
            cell["fr_primary"], cell["fr_at5"], cell["fr_at10"] = fs["primary"], fs["at5"], fs["at10"]
            cell["fr_level"] = fs["level_mean"]
            cell["fr_vs_gt_primary"] = fg["primary"]
            cell["fr_coverage"] = fc["coverage"]
            cell["fr_points"] = fc["points_v"]
            cell["_Cd"] = fc["Cv"] - fc["Cr"]
            cell["_Cdg"] = fc["Cv"] - fc["Cg"]
            cell["n_eps"] = len(ids_all)
            cell["n_fail"] = int(sum(eps[u]["label"] for u in ids_all))
            P["suites"].setdefault(prot, {})[s] = cell
    # replicate panel (LIBERO-10, seen parts)
    if "libero_10" in suites and not no_det:
        prot = "seen"
        ids = [u for u, r in rows.items() if r["suite"] == "libero_10" and inE.get(u)]
        parts = [[u for u in ids if rows[u]["part_seen"] == j] for j in (0, 1)]
        scene_task = {eps[u]["scene"]: eps[u]["task"] for u in ids}
        bt = MO.Boot(scene_task)
        rp = {}
        for q in MO.QS:
            bl_v, _ = MO.pair_sums([([scores[prot][u] for u in p], [eps[u] for u in p]) for p in parts], q)
            bl_r, _ = MO.pair_sums([([ref[prot][u] for u in p], [eps[u] for u in p]) for p in parts], q)
            k = int(round(q * 100))
            for which in (("all", "between") if scene_score else ("all", "within", "between")):
                sv, sr = MO.stat(bl_v, which, bt), MO.stat(bl_r, which, bt)
                rp[f"{which}{k}"] = sv["value"]
                rp[f"{which}{k}_pairs"] = sv["pairs"]
                rp[f"{which}{k}_ci"] = MO.interval(sv["boot_scene"])
                rp[f"d_{which}{k}"] = sv["value"] - sr["value"]
                rp[f"d_{which}{k}_ci"] = MO.interval(sv["boot_scene"] - sr["boot_scene"])
                if which == "within":
                    rp[f"_bw{k}"] = sv["boot_scene"]
                if which == "between" and not scene_score:
                    rp[f"w_minus_b{k}"] = rp[f"within{k}"] - rp[f"between{k}"]
                    rp[f"w_minus_b{k}_ci"] = MO.interval(rp.pop(f"_bw{k}") - sv["boot_scene"])
        if scene_score:
            for k in (25, 50):
                rp[f"within{k}"] = "not defined"
                rp[f"w_minus_b{k}"] = "not defined"
        rp["n_eps_E"] = len(ids)
        rp["n_scenes"] = len(scene_task)
        P["replicate"] = rp
    # means over suites + intervals
    P["mean"] = {}
    for prot, d in P["suites"].items():
        m = {}
        for k in ("run25", "run50", "paper", "far_sd", "far_max", "dec5", "lost5", "dec10", "lost10", "d_run25",
                  "d_dec10", "ref_dec10", "ref_lost10"):
            vals = [c[k] for c in d.values() if k in c]
            if vals:
                m[k] = float(np.mean(vals))
        for k in ("_boot_run25", "_boot_run25_scene", "_boot_dec10"):
            arrs = [c[k] for c in d.values() if k in c]
            if arrs:
                m[k[1:] + "_ci"] = MO.interval(np.mean(np.stack(arrs), 0))
        for key, nm in (("_Cd", "fr"), ("_Cdg", "fr_vs_gt")):
            arrs = [c[key] for c in d.values() if key in c]
            if arrs:
                Dm = np.mean(np.stack(arrs), 0)                  # (draws + 1, grid): mean over suites per draw
                sm = FR.summary(Dm, np.zeros_like(Dm))
                m[f"{nm}_primary"], m[f"{nm}_primary_ci"] = sm["primary"], sm["primary_ci"]
                m[f"{nm}_at5"], m[f"{nm}_at5_ci"] = sm["at5"], sm["at5_ci"]
                m[f"{nm}_at10"], m[f"{nm}_at10_ci"] = sm["at10"], sm["at10_ci"]
        lv = [c["fr_level"] for c in d.values() if "fr_level" in c]
        if lv:
            m["fr_level"] = float(np.mean(lv))
        P["mean"][prot] = m
        for c in d.values():
            for k in ("_boot_run25", "_boot_run25_scene", "_boot_dec10"):
                if k in c:
                    c[k[1:] + "_ci"] = MO.interval(c.pop(k))
            for key, nm in (("_Cd", "fr"), ("_Cdg", "fr_vs_gt")):
                if key in c:
                    sm = FR.summary(c.pop(key), 0.0)
                    c[f"{nm}_primary_ci"], c[f"{nm}_at10_ci"] = sm["primary_ci"], sm["at10_ci"]
    return P


COLS = ["variant", "direction", "kind", "privileged", "commit", "date", "status", "data", "suites", "cpu_seconds",
        "wall_seconds"]
for _p in ("seen", "unseen"):
    COLS += [f"mean_{_p}_{k}" for k in ("run25", "run50", "paper", "dec10", "lost10", "dec5", "lost5", "far_sd",
                                         "far_max", "d_run25")]
    COLS += [f"mean_{_p}_d_run25_lo", f"mean_{_p}_d_run25_hi", f"mean_{_p}_d_run25_scene_lo", f"mean_{_p}_d_run25_scene_hi",
             f"mean_{_p}_d_dec10", f"mean_{_p}_d_dec10_lo", f"mean_{_p}_d_dec10_hi"]
    COLS += [f"mean_{_p}_fr_level", f"mean_{_p}_fr_primary", f"mean_{_p}_fr_primary_lo", f"mean_{_p}_fr_primary_hi",
             f"mean_{_p}_fr_at5", f"mean_{_p}_fr_at10", f"mean_{_p}_fr_at10_lo", f"mean_{_p}_fr_at10_hi",
             f"mean_{_p}_fr_vs_gt_primary", f"mean_{_p}_fr_vs_gt_primary_lo", f"mean_{_p}_fr_vs_gt_primary_hi"]
    COLS += [f"{SHORT[s]}_{_p}_{k}" for s in SUITES for k in ("run25", "run50", "dec10", "lost10", "fr_primary")]
COLS += ["rep_within25", "rep_within25_lo", "rep_within25_hi", "rep_d_within25", "rep_d_within25_lo", "rep_d_within25_hi",
         "rep_within50", "rep_between25", "rep_all25", "rep_w_minus_b25", "rep_w_minus_b25_lo", "rep_w_minus_b25_hi",
         "info"]


def flat(name, meta, P, infos):
    r = {k: "" for k in COLS}
    r.update(meta)
    for prot, m in P.get("mean", {}).items():
        for k in ("run25", "run50", "paper", "dec10", "lost10", "dec5", "lost5", "far_sd", "far_max", "d_run25", "d_dec10"):
            if k in m:
                r[f"mean_{prot}_{k}"] = round(m[k], 3)
        if "boot_run25_ci" in m:
            r[f"mean_{prot}_d_run25_lo"], r[f"mean_{prot}_d_run25_hi"] = [round(x, 3) for x in m["boot_run25_ci"]]
            r[f"mean_{prot}_d_run25_scene_lo"], r[f"mean_{prot}_d_run25_scene_hi"] = [round(x, 3) for x in m["boot_run25_scene_ci"]]
        if "boot_dec10_ci" in m:
            r[f"mean_{prot}_d_dec10_lo"], r[f"mean_{prot}_d_dec10_hi"] = [round(x, 3) for x in m["boot_dec10_ci"]]
        for k in ("fr_level", "fr_primary", "fr_at5", "fr_at10", "fr_vs_gt_primary"):
            if k in m:
                r[f"mean_{prot}_{k}"] = round(m[k], 3)
        for k in ("fr_primary", "fr_at10", "fr_vs_gt_primary"):
            if k + "_ci" in m:
                r[f"mean_{prot}_{k}_lo"], r[f"mean_{prot}_{k}_hi"] = [round(x, 3) for x in m[k + "_ci"]]
    for prot, d in P.get("suites", {}).items():
        for s, c in d.items():
            for k in ("run25", "run50", "dec10", "lost10", "fr_primary"):
                if k in c:
                    r[f"{SHORT[s]}_{prot}_{k}"] = round(c[k], 3)
    rp = P.get("replicate", {})
    if rp and rp.get("within25") == "not defined":
        for k in ("rep_within25", "rep_within25_lo", "rep_within25_hi", "rep_d_within25", "rep_d_within25_lo",
                  "rep_d_within25_hi", "rep_within50", "rep_w_minus_b25", "rep_w_minus_b25_lo", "rep_w_minus_b25_hi"):
            r[k] = "not defined"
        r["rep_between25"] = round(rp["between25"], 3)
        r["rep_all25"] = round(rp["all25"], 3)
    elif rp:
        r["rep_within25"] = round(rp["within25"], 3)
        r["rep_within25_lo"], r["rep_within25_hi"] = [round(x, 3) for x in rp["within25_ci"]]
        r["rep_d_within25"] = round(rp["d_within25"], 3)
        r["rep_d_within25_lo"], r["rep_d_within25_hi"] = [round(x, 3) for x in rp["d_within25_ci"]]
        r["rep_within50"] = round(rp["within50"], 3)
        r["rep_between25"] = round(rp["between25"], 3)
        r["rep_all25"] = round(rp["all25"], 3)
        r["rep_w_minus_b25"] = round(rp["w_minus_b25"], 3)
        r["rep_w_minus_b25_lo"], r["rep_w_minus_b25_hi"] = [round(x, 3) for x in rp["w_minus_b25_ci"]]
    r["info"] = json.dumps(infos, default=str)[:2000]
    return r


def append_tsv(path, row, partial_line=None):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        if new and partial_line:
            f.write(partial_line + "\n")
        w = csv.DictWriter(f, fieldnames=COLS, delimiter="\t", extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--suites", default=",".join(SUITES))
    ap.add_argument("--commit", default="none")
    ap.add_argument("--tsv", default=None, help="tsv file name inside the output directory (default screen[_dry].tsv)")
    a = ap.parse_args()
    suites = [s for s in a.suites.split(",") if s]
    have = sum(VD.valid_info(c)["present"] for c in (1, 2))
    tot = sum(VD.valid_info(c)["planned"] for c in (1, 2))
    partial = have < tot
    if partial and not a.dry:
        raise SystemExit("valid sets incomplete: screening on partial data only with --dry (outputs under dry/)")
    pdir = RUN / ("cache/e3/protocol_dry" if a.dry else "cache/e3/protocol")
    odir = RUN / ("results/method_own/dry" if a.dry else "results/method_own")
    (odir / "rows").mkdir(parents=True, exist_ok=True)
    names = [a.variant] if a.variant in VR.REGISTRY else \
        {"refs": [n for n, d in VR.REGISTRY.items() if d["kind"] == "reference"]}.get(a.variant, a.variant.split(","))
    lock, devd, rows, eps = load_dev(pdir, suites)
    pinfo = devd["info"]                      # the keys the protocol (and the feature store) were built from
    if pinfo["n_keys_present"] < pinfo["planned"] and not a.dry:
        raise SystemExit("protocol built on incomplete data: rebuild with scripts/e3_protocol.py on complete sets")
    pl = (f"PARTIAL DATA — {pinfo['n_keys_present']} of {pinfo['planned']} keys"
          if pinfo["n_keys_present"] < pinfo["planned"] else None)
    denied0 = ST.denied_count()
    ref, _, _ = run_variant("stac_single", rows, eps, suites, time.process_time())   # reference for paired intervals
    for name in names:
        spec = VR.REGISTRY[name]
        meta = dict(variant=name, direction=spec["direction"], kind=spec["kind"], privileged=int(spec["privileged"]),
                    commit=a.commit, date=time.strftime("%Y-%m-%d %H:%M"), data=pl or "complete", suites=",".join(suites))
        if name.startswith("replicate_twin") and suites != ["libero_10"]:
            print(f"{name}: LIBERO-10 replicates only -> run with --suites libero_10")
            continue
        cpu0, w0 = time.process_time(), time.time()
        status, P, infos, err = "ok", {}, {}, None
        try:
            sc, infos, inE = run_variant(name, rows, eps, suites, cpu0)
            P = panel(name, sc, ref, rows, eps, inE, suites, no_det=getattr(VR.REGISTRY[name]["cls"], "no_detector", False),
                      scene_score=name.startswith("replicate_twin"))
        except OverBudget as ex:
            status, err = "over_budget", str(ex)
        except Exception as ex:  # noqa: BLE001
            status, err = "error", "".join(traceback.format_exception(type(ex), ex, ex.__traceback__))[-3000:]
        cpu, wall = time.process_time() - cpu0, time.time() - w0
        if status == "ok" and cpu > BUDGET_CPU_S:
            status = "over_budget"
        meta.update(status=status, cpu_seconds=round(cpu, 1), wall_seconds=round(wall, 1))
        if name == "lookup" and status == "ok":
            for prot, d in P["suites"].items():
                for s, c in d.items():
                    assert abs(c["run25"] - 50.0) < 1e-9 and abs(c["run50"] - 50.0) < 1e-9, (prot, s, c["run25"])
            print("lookup check: same-task AUROC = 50.0 in every suite / protocol / window")
        row = flat(name, meta, P, infos)
        js = dict(meta=meta, panel=P, infos=infos, error=err, partial=pl, lock_denied_during_run=ST.denied_count() - denied0,
                  protocol=dict(dir=str(pdir.relative_to(RUN)), keys_md5=devd["info"]["keys_md5"]))
        (odir / "rows" / f"{name}.json").write_text(json.dumps(js, indent=1, default=lambda x: x.tolist()
                                                              if isinstance(x, np.ndarray) else str(x)) + "\n")
        append_tsv(odir / (a.tsv or ("screen_dry.tsv" if a.dry else "screen.tsv")), row, pl)
        msg = f"{name}: {status} cpu {cpu:.0f}s wall {wall:.0f}s"
        if status == "ok":
            for prot, m in P["mean"].items():
                msg += f" | {prot} run25 {m.get('run25', float('nan')):.1f} (d {m.get('d_run25', float('nan')):+.1f}) " \
                       f"dec10 {m.get('dec10', float('nan')):.1f} lost10 {m.get('lost10', float('nan')):.1f}"
                msg += f" frontier d {m.get('fr_primary', float('nan')):+.1f}"
            if P.get("replicate"):
                msg += f" | within25 {P['replicate']['within25']}"
        else:
            msg += f" | {err[-400:] if err else ''}"
        print(msg, flush=True)
    assert ST.denied_count() == denied0, "a screening run requested a locked episode"


if __name__ == "__main__":
    main()
