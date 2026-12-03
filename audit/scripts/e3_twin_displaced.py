"""[exp-E3] Q45: rehearsal in an imperfect twin (PRIVILEGED: needs a simulator copy of the scene). Existing valid
data only, CPU.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_twin_displaced.py --commit HASH

Evaluated (original-scene) episodes: LIBERO-10 development episodes (protocol cache/e3/protocol, guard on) of
campaign1_valid / campaign2_valid in the exact-replicate set E with noise seeds 1-5 (seed 1 only where it is an exact
twin of seed 0; seed 0 excluded: the displaced rollouts of campaign 4 use its noise).
Twin outcomes (failure yes / no only; no episode file is opened):
  exact  campaign 1 seed 0 of the same scene (an exact replicate, not among the evaluated episodes; = the rollout the
         displaced twins were made from, same noise)
  1 mm / 3 mm  campaign 4, perturb_mm 1 / 3, noise seed 0: records with gpu == "1" only; asserted that every planned
         key of these two levels has a GPU-1 record (no GPU-0 record is used)
  10 mm  campaign 4, perturb_mm 10, GPU-1 records only (a SUBSET of the scenes: half of the level is being re-run)
  3 mm, m = 2  campaign 4 seed 0 + campaign 8 seed 2 (perturb_rep_l10, all GPU 1, the same displaced scene: dxdy
         equal to campaign 4 asserted); evaluated episodes then exclude seed 2 (campaign 8 seed 2 shares its noise with
         campaign 2 seed 2). m = 3 would need campaign 8 seed 3, which has no finished episode yet.
Rows: twin score alone (failure fraction of the m twin rollouts, constant over the episode) and added to STAC-Single
(exact STAC offset + beta * fraction, beta from a logistic fit on the other part = replicate_twin_m1_stac), on the
same episodes per comparison block; same-task still-running AUROC q = .25 (pairs inside one part), difference to
STAC-Single with scene-within-task and task bootstrap intervals (src/method_own/metrics.py).
Decision value (DR-M5 frontier, src/method_own/frontier.py; rehearsal free): rule = start gate 'do not attempt if
the rehearsal failed' (m = 2: if both failed) + gate + timer + STAC-Single alarm, against gate + timer + STAC-Single
alarm alone; refused episodes have abort time 0 (their failing time saved in full, a refused success lost);
'fixed' = the start gate always on; 'optional' = on / off chosen with the other parameters on the selection half.
Out: results/method_own/twin_displaced.md / .tsv / .json
"""
from __future__ import annotations

import argparse
import csv
import functools
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_screen as SC  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import variants as VR  # noqa: E402

NOM = RUN / "data/smolvla_nominal"


def twin_outcomes():
    """{level: {(task, init): fail}} for c4 GPU-1 records; c8 3 mm seed 2; asserts."""
    plan = [json.loads(l) for l in open(NOM / "campaign4/plan.jsonl") if l.strip()]
    planned = defaultdict(set)
    for p in plan:
        planned[float(p["perturb_mm"])].add(p["key"])
    out = defaultdict(dict)
    got = defaultdict(set)
    for line in open(NOM / "campaign4/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        if str(r.get("gpu")) != "1":
            continue                       # GPU-0 record: discarded before any other field is used
        assert not r.get("error") and r["success"] is not None and int(r["seed"]) == 0, r["key"]
        lv = float(r["perturb_mm"])
        out[lv][(r["task"], int(r["init"]))] = int(not r["success"])
        got[lv].add(r["key"])
    for lv in (1.0, 3.0):
        assert planned[lv] and planned[lv] <= got[lv], f"level {lv} mm: {len(planned[lv] - got[lv])} planned keys without a GPU-1 record"
        assert got[lv] <= planned[lv] and len(got[lv]) == 500, (lv, len(got[lv]))
    c8 = {}
    for line in open(NOM / "campaign8/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        assert str(r.get("gpu")) == "1" and not r.get("error") and r["success"] is not None, r["key"]
        assert float(r["perturb_mm"]) == 3.0 and r.get("dxdy_equal_c4") is True, r["key"]
        c8[(r["task"], int(r["init"]), int(r["seed"]))] = int(not r["success"])
    return out, c8, {lv: len(v) for lv, v in got.items()}, Counter(s for _, _, s in c8)


class Fixed(VR.Variant):
    """Score = a given per-episode constant (failure fraction of the twin rollouts)."""

    def __init__(self, frac):
        self.frac = frac

    def score(self, eps, ctx):
        return [np.full(e["n_calls"], self.frac[e["uid"]]) for e in eps]


class Added(VR.ReplicateTwin):
    with_stac = True
    m = 1


def run_block(name, uids, rows, eps, frac, ref):
    """same-task q .25 of 'alone' and '+STAC' for the twin fraction `frac` on episodes uids (both protocols' parts:
    seen only, as the replicate panel)."""
    prot = "seen"
    parts = [[u for u in uids if rows[u]["part_seen"] == j] for j in (0, 1)]
    scene_task = {eps[u]["scene"]: eps[u]["task"] for u in uids}
    bt = MO.Boot(scene_task)

    def twin(uid, m):
        return float(frac[uid]), 1
    ctx_of = lambda j: SC.Ctx(prot, j, twin)  # noqa: E731
    alone = {u: np.full(eps[u]["n_calls"], frac[u]) for u in uids}
    added = {}
    for j in (0, 1):
        v = Added()
        v.fit([eps[u] for u in uids if rows[u]["part_seen"] != j], ctx_of(j))
        for u, s in zip(parts[j], v.score([SC.strip(eps[u]) for u in parts[j]], ctx_of(j))):
            added[u] = s
    bl_r, _ = MO.pair_sums([([ref[u] for u in p], [eps[u] for u in p]) for p in parts], 0.25)
    sr = MO.stat(bl_r, "all", bt)
    res = {}
    for tag, sc in (("alone", alone), ("+STAC", added)):
        bl, _ = MO.pair_sums([([sc[u] for u in p], [eps[u] for u in p]) for p in parts], 0.25)
        sv = MO.stat(bl, "all", bt)
        res[tag] = dict(value=sv["value"], d=sv["value"] - sr["value"], d_scene=MO.interval(sv["boot_scene"] - sr["boot_scene"]),
                        d_task=MO.interval(sv["boot_task"] - sr["boot_task"]), pairs=sv["pairs"])
    res["stac"] = dict(value=sr["value"], pairs=sr["pairs"])
    res["_added"] = added
    res["n_eps"] = len(uids)
    res["n_fail"] = int(sum(eps[u]["label"] for u in uids))
    res["n_scenes"] = len(scene_task)
    res["n_tasks"] = len(set(scene_task.values()))
    res["twin_fail_rate"] = float(np.mean([frac[u] for u in uids]))
    return res


def gate_frontier(uids, rows, eps, gate, ref, seed):
    """DR-M5 frontier of 'start gate + gate + timer + STAC alarm' (fixed and optional) vs 'gate + timer + STAC'."""
    prot = "seen"
    parts = [[u for u in uids if rows[u]["part_seen"] == j] for j in (0, 1)]
    halves = [([u for u in p if rows[u]["half_seen"] == 0], [u for u in p if rows[u]["half_seen"] == 1]) for p in parts]
    rec = SC.rec_of(eps, uids)
    tasks = sorted({rec[i]["task_id"] for i in uids})
    W = FR.draws_matrix(len(tasks), seed)

    def tabs(with_gate, optional):
        out = []
        for direction in (0, 1):
            units = []
            for j, (A, B) in enumerate(halves):
                sel, ev = (A, B) if direction == 0 else (B, A)
                units.append(dict(name=f"p{j}", train=sel, val=sel, test=ev))
            dets = {"X": {u["name"]: {"val": [ref[i] for i in u["val"]], "test": [ref[i] for i in u["test"]]} for u in units}}
            S = FR.DC._setting("e3tw", prot, units, rec, dets)
            tl = []
            for g_on in ((False, True) if optional else (with_gate,)):
                if g_on:
                    S2 = FR.DC._setting("e3tw", prot, units, rec, dets)
                    S2.aborts = functools.partial(_gate_ab, S2, gate=gate)
                    tl.append(FR.candidates(S2, "gate+X_global OR timer", units, tasks, rec, 1.0))
                else:
                    tl.append(FR.candidates(S, "gate+X_global OR timer", units, tasks, rec, 0.0))
            tab = {k: np.concatenate([t[k] for t in tl]) for k in ("VS", "VL", "TS", "TL")}
            tab["keys"] = [k for t in tl for k in t["keys"]]
            out.append((tab, FR.totals(units, tasks, rec)))
        return out
    C0, _, L0, S0 = FR.rule_curves(tabs(False, False), W)
    Cf, _, Lf, Sf = FR.rule_curves(tabs(True, False), W)
    Co, _, Lo, So = FR.rule_curves(tabs(True, True), W)
    refused = [u for u in uids if gate[u]]
    return dict(fixed=FR.summary(Cf, C0), optional=FR.summary(Co, C0), monitor_level=float(C0[0].mean()),
                points_monitor=dict(loss=L0.tolist(), saved=S0.tolist()), points_fixed=dict(loss=Lf.tolist(), saved=Sf.tolist()),
                gate_refuses_successes=100 * float(np.mean([gate[u] for u in uids if eps[u]["label"] == 0])),
                gate_refuses_failures=100 * float(np.mean([gate[u] for u in uids if eps[u]["label"] == 1])),
                n_refused=len(refused))


def _gate_ab(S, spec, f, split, gate):
    a = FR.DC.A2.Setting.aborts(S, spec, f, split).copy()
    ids = S.tg(f, split)["ids"]
    a[np.array([bool(gate[i]) for i in ids])] = 0
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="none")
    a = ap.parse_args()
    t0 = time.time()
    tw, c8, n_lv, c8_seeds = twin_outcomes()
    lock, devd, rows, eps = SC.load_dev(RUN / "cache/e3/protocol", ["libero_10"])
    assert devd["info"]["n_keys_present"] == devd["info"]["planned"], "protocol not built on complete data"
    inE, _ = RS.in_E(list(eps.values()))
    ref_all, _, _ = SC.run_variant("stac_single", rows, eps, ["libero_10"], time.process_time())
    ref = ref_all["seen"]
    # exact twin = campaign-1 seed 0 of the scene (a development episode of the same scene: same part)
    seed0 = {(e["task"], int(e["init"])): e["label"] for e in eps.values() if e["campaign"] == 1 and e["seed"] == 0}
    base = sorted(u for u, e in eps.items() if inE[u] and e["seed"] in (1, 2, 3, 4, 5))
    key = lambda u: (eps[u]["task"], int(eps[u]["init"]))  # noqa: E731
    out = dict(meta=dict(commit=a.commit, date=time.strftime("%Y-%m-%d %H:%M"), privileged=True,
                         c4_gpu1_records_per_level=n_lv, c8_seeds=dict(c8_seeds)), blocks={}, decision={})
    blocks = []
    # block A: exact / 1 mm / 3 mm on episodes whose scene has all three
    A = [u for u in base if key(u) in seed0 and key(u) in tw[1.0] and key(u) in tw[3.0]]
    for lab, src in (("twin_exact_same_set", seed0), ("twin_disp_1mm", tw[1.0]), ("twin_disp_3mm", tw[3.0])):
        blocks.append(("A", lab, A, {u: float(src[key(u)]) for u in A}))
    # block B: 3 mm with 2 displaced rollouts (c4 seed 0 + c8 seed 2), evaluated seeds without 2
    B = [u for u in base if eps[u]["seed"] != 2 and key(u) in tw[3.0] and (key(u)[0], key(u)[1], 2) in c8 and key(u) in seed0]
    blocks.append(("B", "twin_disp_3mm_m2", B, {u: (tw[3.0][key(u)] + c8[(key(u)[0], key(u)[1], 2)]) / 2 for u in B}))
    blocks.append(("B", "twin_disp_3mm_m1_same_set", B, {u: float(tw[3.0][key(u)]) for u in B}))
    blocks.append(("B", "twin_exact_m1_same_set", B, {u: float(seed0[key(u)]) for u in B}))
    # block C: 10 mm GPU-1 subset
    C = [u for u in base if key(u) in tw.get(10.0, {}) and key(u) in seed0]
    if C:
        blocks.append(("C", "twin_disp_10mm_gpu1_subset", C, {u: float(tw[10.0][key(u)]) for u in C}))
        blocks.append(("C", "twin_disp_3mm_same_subset", C, {u: float(tw[3.0][key(u)]) for u in C}))
        blocks.append(("C", "twin_exact_same_subset", C, {u: float(seed0[key(u)]) for u in C}))
    for blk, lab, uids, frac in blocks:
        rb = run_block(lab, uids, rows, eps, frac, ref)
        added = rb.pop("_added")
        out["blocks"][lab] = dict(block=blk, **rb)
        if not (lab.endswith("same_subset") or lab == "twin_disp_10mm_gpu1_subset"):
            # soft use of the rehearsal: the twin fraction inside the alarm score (the '+ STAC' row) as the monitor of
            # gate + timer + alarm, frontier against gate + timer + STAC-Single alarm
            parts = [[u for u in uids if rows[u]["part_seen"] == j] for j in (0, 1)]
            halves = [([u for u in p if rows[u]["half_seen"] == 0], [u for u in p if rows[u]["half_seen"] == 1]) for p in parts]
            fc = FR.cell("seen", halves, SC.rec_of(eps, uids), added, ref, True, MO.BOOT_SEED + 500 + len(out["blocks"]))
            out.setdefault("soft", {})[lab] = FR.summary(fc["Cv"], fc["Cr"])
        print(lab, json.dumps({k: (round(v["d"], 2) if isinstance(v, dict) and "d" in v else v)
                               for k, v in out["blocks"][lab].items() if k in ("alone", "+STAC", "n_eps", "n_scenes")}), flush=True)
    # decision: start gate on block A (exact / 1 / 3 mm) and B (m = 2: both failed)
    for blk, lab, uids, frac in blocks:
        if lab.endswith("same_subset") or lab == "twin_disp_10mm_gpu1_subset":
            continue
        gate = {u: frac[u] >= 1.0 - 1e-9 for u in uids}
        out["decision"][lab] = gate_frontier(uids, rows, eps, gate, ref, MO.BOOT_SEED + 300 + len(out["decision"]))
        d = out["decision"][lab]
        print(lab, "gate fixed", round(d["fixed"]["primary"], 2), d["fixed"]["primary_ci"], "optional", round(d["optional"]["primary"], 2), flush=True)
    out["meta"]["seconds"] = round(time.time() - t0, 1)
    write(out)


def fmt(x, s=True):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else (f"{x:+.1f}" if s else f"{x:.1f}")


def write(out):
    od = RUN / "results/method_own"
    (od / "twin_displaced.json").write_text(json.dumps(out, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    m = out["meta"]
    L = ["# Rehearsal in an imperfect twin (Q45; [exp-E3], scripts/e3_twin_displaced.py) — ALL ROWS PRIVILEGED", "",
         f"Commit {m['commit']}, {m['date']}. Every row needs a simulator copy of the scene (DR-E1 (5): upper bound, not a "
         f"method). Campaign-4 GPU-1 records used per level (mm): {m['c4_gpu1_records_per_level']}; campaign-8 seeds: "
         f"{m['c8_seeds']} (no seed-3 episode yet, so the 3 mm block has m = 2, not 3). Development scenes of the DR-E1 "
         "protocol, LIBERO-10, original-scene episodes = exact-replicate set E with noise seeds 1-5 (block B: without seed 2). "
         "Same-task still-running AUROC q = .25, pairs inside one part; d = difference to STAC-Single on the same episodes; "
         "[scene] / [task] = bootstrap intervals.", "",
         "| block | row | episodes (failures) | scenes / tasks | twin failure rate | STAC-Single | alone | d alone [scene] [task] | + STAC | "
         "d + STAC [scene] [task] | pairs |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    tsv = []
    for lab, b in out["blocks"].items():
        al, ad = b["alone"], b["+STAC"]
        L.append(f"| {b['block']} | {lab} | {b['n_eps']} ({b['n_fail']}) | {b['n_scenes']} / {b['n_tasks']} | {100 * b['twin_fail_rate']:.1f} % | "
                 f"{fmt(b['stac']['value'], False)} | {fmt(al['value'], False)} | {fmt(al['d'])} [{al['d_scene'][0]:+.1f}, {al['d_scene'][1]:+.1f}] "
                 f"[{al['d_task'][0]:+.1f}, {al['d_task'][1]:+.1f}] | {fmt(ad['value'], False)} | {fmt(ad['d'])} "
                 f"[{ad['d_scene'][0]:+.1f}, {ad['d_scene'][1]:+.1f}] [{ad['d_task'][0]:+.1f}, {ad['d_task'][1]:+.1f}] | {al['pairs']} |")
        tsv.append(dict(block=b["block"], row=lab, privileged=1, commit=m["commit"], n_eps=b["n_eps"], n_fail=b["n_fail"],
                        n_scenes=b["n_scenes"], n_tasks=b["n_tasks"], twin_fail_rate=round(b["twin_fail_rate"], 4),
                        stac=round(b["stac"]["value"], 3), alone=round(al["value"], 3), d_alone=round(al["d"], 3),
                        d_alone_scene_lo=round(al["d_scene"][0], 3), d_alone_scene_hi=round(al["d_scene"][1], 3),
                        d_alone_task_lo=round(al["d_task"][0], 3), d_alone_task_hi=round(al["d_task"][1], 3),
                        added=round(ad["value"], 3), d_added=round(ad["d"], 3), d_added_scene_lo=round(ad["d_scene"][0], 3),
                        d_added_scene_hi=round(ad["d_scene"][1], 3), d_added_task_lo=round(ad["d_task"][0], 3),
                        d_added_task_hi=round(ad["d_task"][1], 3), pairs=al["pairs"]))
    L += ["", "Blocks: A = scenes with the exact twin (campaign 1 seed 0), the 1 mm and the 3 mm rollout (all three rows on the "
          "same episodes); B = scenes that also have the campaign-8 3 mm rollout (seed 2), m = 2 = failure fraction of the two "
          "displaced rollouts; C = the 10 mm level's GPU-1 records only (a SUBSET of scenes), with 3 mm and exact on the same subset.",
          "", "## Decision value: start gate 'do not attempt if the rehearsal failed' + gate + timer + STAC-Single alarm vs the "
          "monitor alone (gate + timer + STAC-Single alarm); DR-M5 frontier, rehearsal free", "",
          "| row | refused successes | refused failures | monitor alone, mean saved 3-12 % | fixed gate: d 3-12 % [task] | d at 5 % | "
          "d at 10 % | optional gate: d 3-12 % [task] | d at 10 % |", "|---|---|---|---|---|---|---|---|---|"]
    for lab, d in out["decision"].items():
        f_, o_ = d["fixed"], d["optional"]
        L.append(f"| {lab}{' (both failed)' if 'm2' in lab else ''} | {d['gate_refuses_successes']:.1f} % | {d['gate_refuses_failures']:.1f} % | "
                 f"{d['monitor_level']:.1f} | {fmt(f_['primary'])} [{f_['primary_ci'][0]:+.1f}, {f_['primary_ci'][1]:+.1f}] | {fmt(f_['at5'])} | "
                 f"{fmt(f_['at10'])} | {fmt(o_['primary'])} [{o_['primary_ci'][0]:+.1f}, {o_['primary_ci'][1]:+.1f}] | {fmt(o_['at10'])} |")
    L += ["", "The start gate alone stops 13-20 % of the successes (m = 1), more than every budget of the 3-12 % range: below its "
          "own loss the fixed-gate rule has no feasible operating point (frontier point at 0), and the optional gate is never "
          "chosen there (its d is the monitor's own frontier, 0). Soft use instead: the twin fraction added to the alarm score "
          "(the '+ STAC' score above) as the monitor of gate + timer + alarm, frontier against gate + timer + STAC-Single alarm:",
          "", "| row | d 3-12 % [task] | d at 5 % | d at 10 % [task] |", "|---|---|---|---|"]
    for lab, d in out.get("soft", {}).items():
        L.append(f"| {lab} | {fmt(d['primary'])} [{d['primary_ci'][0]:+.1f}, {d['primary_ci'][1]:+.1f}] | {fmt(d['at5'])} | "
                 f"{fmt(d['at10'])} [{d['at10_ci'][0]:+.1f}, {d['at10_ci'][1]:+.1f}] |")
    L += ["", f"({m['seconds']} s)"]
    (od / "twin_displaced.md").write_text("\n".join(L) + "\n")
    with open(od / "twin_displaced.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(tsv[0]), delimiter="\t")
        w.writeheader()
        w.writerows(tsv)
    print("\n".join(L))


if __name__ == "__main__":
    main()
