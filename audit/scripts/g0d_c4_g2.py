"""[exp-G0D] Campaign-4 valid-set verification + numbers for prediction G2 (CPU only, read-only on data/).

Usage: CUDA_VISIBLE_DEVICES="" python scripts/g0d_c4_g2.py
Reads (never writes) data/smolvla_nominal/{campaign1,campaign2,campaign4}{,_gpu1,_valid}/ and
results/gpu0_rerun/smolvla_<campaign>/compare.csv (written by scripts/g0s_scene_check.py).
Writes
  results/gpu0_rerun/g0d_G2_numbers.md          the three G2 conditions as numbers (no verdict) + campaign-4 check
  results/gpu0_rerun/g0d_campaign4_levels.csv   per displacement level: n, GPU-0 keys, failure before / after
  results/gpu0_rerun/g0d_G2_yardstick_pairs.csv per pair of the GPU-1 -> GPU-1 yardstick (campaign 1 seed 0 L10 vs
                                                campaign 4 0 mm, both from the valid sets)
Definitions
  * last record per key is used (as in g0s_build_valid.py / g0s_scene_check.py); error records are not episodes.
  * failure = success flag false (requested goal not reached), as in g0s_effect.py.
  * "before" = the original campaign directory (GPU-0 and GPU-1 episodes as recorded); "after" = <campaign>_valid.
  * GPU of an episode in the valid set: (1) the record's gpu field, (2) the symlink target's directory and the gpu field
    of that source record, (3) cuda_visible_devices / provenance in the npz meta where present.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(_AUDIT_ROOT)
N = RUN / "data/smolvla_nominal"
OUT = RUN / "results/gpu0_rerun"
sys.path.insert(0, str(RUN / "scripts"))
import g0s_scene_check as SC  # noqa: E402

CAMPS = ["campaign1", "campaign2", "campaign4"]


def wilson(k, n, z=1.959964):
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def last(d):
    out = {}
    for r in SC.read_jsonl(Path(d) / "episodes.jsonl"):
        out[r["key"]] = r
    return out


def tb(x):
    return {"True": True, "False": False, True: True, False: False}.get(x)


def fail(r):
    return 0 if tb(r.get("success")) else 1


def pct(x):
    return f"{100 * x:.2f} %"


def gpu_of_valid(camp, rec, src_cache):
    """Returns (gpu by record, gpu by link source record, source dir name, npz cuda_visible_devices or None)."""
    link = N / f"{camp}_valid" / rec["file"]
    tgt = Path(os.path.realpath(link))
    sdir = tgt.parent.parent.parent  # <dir>/episodes/<bench>/<file>
    sname = sdir.name
    if sname not in src_cache:
        src_cache[sname] = last(sdir)
    srec = src_cache[sname].get(rec["key"])
    return str(rec.get("gpu")), (str(srec.get("gpu")) if srec else None), sname, tgt


def main():
    t0 = time.time()
    L = ["# Numbers for prediction G2 (and the campaign-4 valid-set check)", "",
         f"Written by scripts/g0d_c4_g2.py ([exp-G0D]) at {time.strftime('%Y-%m-%d %H:%M')} (CPU). No verdict is given "
         "here; each condition is stated as number against threshold. Last record per key; failure = success flag "
         "false; 'before' = original campaign directory, 'after' = <campaign>_valid.", ""]

    # ------------------------------------------------------------------ campaign-4 valid-set verification
    camp = "campaign4"
    vs = json.load(open(N / f"{camp}_valid/valid_set.json"))
    vrecs = SC.read_jsonl(N / f"{camp}_valid/episodes.jsonl")
    keys = [r["key"] for r in vrecs]
    orig = last(N / camp)
    plan = SC.read_jsonl(N / camp / "plan.jsonl")
    src_cache = {}
    by_src = Counter(); gpu_rec = Counter(); gpu_src = Counter(); bad = []; meta_cvd = Counter()
    for r in vrecs:
        g1, g2, sname, tgt = gpu_of_valid(camp, r, src_cache)
        by_src[(sname, bool(r.get("rerun_of_gpu0")))] += 1
        gpu_rec[g1] += 1; gpu_src[g2] += 1
        if g1 != "1" or g2 != "1" or sname not in (camp, f"{camp}_gpu1"):
            bad.append(r["key"])
        if sname == camp and str(orig[r["key"]].get("gpu")) != "1":
            bad.append(r["key"])
        z = np.load(tgt, allow_pickle=False)
        m = json.loads(str(z["meta_json"])); z.close()
        prov = m.get("provenance") or {}
        cvd = r.get("cuda_visible_devices") or (prov.get("cuda_visible_devices") if isinstance(prov, dict) else None)
        meta_cvd[str(cvd)] += 1
    n_gpu0_orig = sum(1 for k in (it["key"] for it in plan) if str(orig.get(k, {}).get("gpu")) == "0")
    L += ["## 1. campaign4_valid, checked from the files", "",
          f"- valid_set.json: built {vs['built']}, planned {vs['planned']}, present {vs['present']}, from original GPU-1 "
          f"{vs['from_original_gpu1']}, from GPU-1 re-runs {vs['from_rerun_gpu1']}, missing {vs['missing']}, "
          f"complete {vs['complete']}, re-run COMPLETE file {vs['rerun_complete_file']}.",
          f"- episodes.jsonl: {len(vrecs)} records, {len(set(keys))} distinct keys; plan keys {len(plan)}; "
          f"keys in plan but not in the valid set: {len(set(it['key'] for it in plan) - set(keys))}.",
          f"- by symlink target directory and rerun_of_gpu0 flag: "
          + ", ".join(f"{s} / rerun={f}: {n}" for (s, f), n in sorted(by_src.items())),
          f"- gpu field of the valid record: {dict(gpu_rec)}; gpu field of the source record the symlink points to: "
          f"{dict(gpu_src)}; cuda_visible_devices recorded: {dict(meta_cvd)}",
          f"- GPU-0 keys in the original campaign 4: {n_gpu0_orig}; valid-set episodes whose file or record is from GPU 0 "
          f"(or from any other directory): **{len(set(bad))}**", ""]

    # per level
    lev = defaultdict(lambda: dict(n=0, n_gpu0=0, fb=0, fa=0, nb=0, na=0))
    vmap = {r["key"]: r for r in vrecs}
    for it in plan:
        k = it["key"]; o = orig.get(k); v = vmap.get(k)
        lv = (o or v)["perturb_um"]
        d = lev[lv]; d["n"] += 1
        if o is not None and not o.get("error"):
            d["nb"] += 1; d["fb"] += fail(o); d["n_gpu0"] += str(o.get("gpu")) == "0"
        if v is not None:
            d["na"] += 1; d["fa"] += fail(v)
    comp = list(csv.DictReader(open(OUT / f"smolvla_{camp}/compare.csv")))
    diff_rows = [r for r in comp if tb(r["success_orig"]) != tb(r["success_rerun"])]
    dl = Counter(int(r["perturb_um"]) for r in diff_rows)
    L += ["### Per displacement level (all 500 keys of a level; before = original campaign 4, after = campaign4_valid)",
          "", "| level | n | GPU-0 keys re-run | failure before | failure after | after - before (points) | outcomes differ |",
          "|---|---|---|---|---|---|---|"]
    rows_csv = []
    tot = dict(n=0, n_gpu0=0, fb=0, fa=0, nb=0, na=0)
    for lv in sorted(lev):
        d = lev[lv]
        for kk in tot:
            tot[kk] += d[kk]
        fb, fa = d["fb"] / d["nb"], d["fa"] / d["na"]
        L.append(f"| {lv / 1000:g} mm | {d['n']} | {d['n_gpu0']} | {pct(fb)} ({d['fb']}/{d['nb']}) | {pct(fa)} "
                 f"({d['fa']}/{d['na']}) | {100 * (fa - fb):+.2f} | {dl.get(lv, 0)} |")
        rows_csv.append([lv, d["n"], d["n_gpu0"], d["nb"], d["fb"], fb, d["na"], d["fa"], fa, fa - fb, dl.get(lv, 0)])
    fb, fa = tot["fb"] / tot["nb"], tot["fa"] / tot["na"]
    L.append(f"| **all** | {tot['n']} | {tot['n_gpu0']} | {pct(fb)} ({tot['fb']}/{tot['nb']}) | {pct(fa)} "
             f"({tot['fa']}/{tot['na']}) | {100 * (fa - fb):+.2f} | {len(diff_rows)} |")
    with open(OUT / "g0d_campaign4_levels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["perturb_um", "n_planned", "n_gpu0_rerun", "n_before", "fail_before_k", "fail_before",
                    "n_after", "fail_after_k", "fail_after", "diff_after_minus_before", "outcomes_differ"])
        w.writerows(rows_csv)
    L += ["", f"Outcomes that differ (GPU-0 original vs GPU-1 re-run; {len(diff_rows)} of {len(comp)} re-run keys):", "",
          "| level | task | seed | init | original | re-run | T orig -> re-run | first differing call |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(diff_rows, key=lambda r: (int(r["perturb_um"]), r["key"])):
        task = r["key"].split("|")[0].split("/")[-1]
        L.append(f"| {int(r['perturb_um']) / 1000:g} mm | {task[:60]} | {r['seed']} | {r['init']} | "
                 f"{'S' if tb(r['success_orig']) else 'F'} | {'S' if tb(r['success_rerun']) else 'F'} | "
                 f"{r['T_orig']} -> {r['T_rerun']} | {r['first_diff_call']} |")
    L.append("")

    # ------------------------------------------------------------------ G2 (a)
    L += ["## 2. G2 condition (a): outcome differs between GPU-0 original and GPU-1 re-run", "",
          "| campaign | GPU-0 keys in the original (last record gpu 0) | re-run pairs checked (compare.csv) | gpu_orig 0 / gpu_rerun 1 | scene identical | outcome differs | share |",
          "|---|---|---|---|---|---|---|"]
    K = Nn = 0
    per = {}
    for c in CAMPS:
        o = last(N / c)
        ng0 = sum(1 for r in o.values() if str(r.get("gpu")) == "0" and not r.get("error"))
        ng0_any = sum(1 for r in o.values() if str(r.get("gpu")) == "0")
        cp = list(csv.DictReader(open(OUT / f"smolvla_{c}/compare.csv")))
        okgpu = sum(1 for r in cp if str(r["gpu_orig"]) == "0" and str(r["gpu_rerun"]) == "1")
        ident = sum(1 for r in cp if r["identical"] == "yes")
        k = sum(1 for r in cp if tb(r["success_orig"]) != tb(r["success_rerun"]))
        per[c] = (ng0, len(cp), k)
        K += k; Nn += len(cp)
        L.append(f"| {c} | {ng0}" + (f" (+{ng0_any - ng0} error records)" if ng0_any != ng0 else "") +
                 f" | {len(cp)} | {okgpu} | {ident} | {k} | {pct(k / len(cp))} |")
    p, lo, hi = wilson(K, Nn)
    L += [f"| **1 + 2 + 4** | {sum(v[0] for v in per.values())} | {Nn} | | | **{K}** | **{pct(p)}** [Wilson 95 % "
          f"{pct(lo)}, {pct(hi)}] |", "",
          f"- Denominator found: **{Nn}** re-run keys (G2 text: 4,182). Threshold: at most 3 %. Value: "
          f"**{K} / {Nn} = {pct(p)}**.", ""]

    # ------------------------------------------------------------------ G2 (b) yardstick
    v1 = {r["key"]: r for r in SC.read_jsonl(N / "campaign1_valid/episodes.jsonl")}
    v4 = {r["key"]: r for r in SC.read_jsonl(N / "campaign4_valid/episodes.jsonl")}
    o1 = last(N / "campaign1")
    c1s0 = {k: r for k, r in v1.items() if r["bench"] == "libero_10" and int(r["seed"]) == 0}
    c4z = {k: r for k, r in v4.items() if int(r["perturb_um"]) == 0}
    pairs, unmatched, notgpu1 = [], [], []
    for k4, r4 in sorted(c4z.items()):
        k1 = k4.rsplit("|pert", 1)[0]
        r1 = c1s0.get(k1)
        if r1 is None:
            unmatched.append(k4); continue
        if str(r1.get("gpu")) != "1" or str(r4.get("gpu")) != "1":
            notgpu1.append(k4); continue
        pairs.append((k1, r1, k4, r4))
    prow = []
    RI_SRC = Counter()
    for k1, r1, k4, r4 in pairs:
        f1 = N / "campaign1_valid" / r1["file"]; f4 = N / "campaign4_valid" / r4["file"]
        row = SC.compare(f1, f4)
        z1, z4 = np.load(f1, allow_pickle=False), np.load(f4, allow_pickle=False)
        m1, m4 = json.loads(str(z1["meta_json"])), json.loads(str(z4["meta_json"]))
        z1.close(); z4.close()
        same = {f: m1.get(f) == m4.get(f) for f in ["task", "task_id", "bench", "seed", "init", "init_file",
                                                    "reset_seed", "noise_seed", "policy", "replan",
                                                    "max_steps", "settle_steps", "n_samples", "camera"]}
        # campaign-1 npz meta predates the reset_index field: take the re-run record's reset_index (rerun_extra),
        # else the reconstruction init % 10 + 1 (journal 2026-11-18 09:45, 500/500 of campaign-1 seed 0 L10)
        ri_src = "meta" if m1.get("reset_index") is not None else (
            "rerun_extra" if (r1.get("rerun_extra") or {}).get("reset_index") is not None else "reconstructed init%10+1")
        ri1 = m1.get("reset_index") if ri_src == "meta" else (
            r1["rerun_extra"]["reset_index"] if ri_src == "rerun_extra" else int(r1["init"]) % 10 + 1)
        same["reset_index"] = ri1 == m4.get("reset_index")
        RI_SRC[ri_src] += 1
        row.update(key1=k1, key4=k4, src1=r1["source_dir"], src4=r4["source_dir"],
                   success1=tb(r1["success"]), success4=tb(r4["success"]), T1=r1["T"], T4=r4["T"],
                   meta_same_all=all(same.values()),
                   meta_diff_fields=";".join(f for f, s in same.items() if not s),
                   noise_seed1=m1.get("noise_seed"), noise_seed4=m4.get("noise_seed"))
        prow.append(row)
    fields = ["key1", "key4", "src1", "src4", "meta_same_all", "meta_diff_fields", "noise_seed1", "noise_seed4",
              "identical", "max_abs_diff", "worst_array", "xml_equal_mod_content_type", "noise_seed_equal",
              "reset_seed_equal", "first_chunk_exec_maxdiff", "first_diff_call", "all_chunks_identical",
              "actions_identical", "success1", "success4", "T1", "T4"]
    with open(OUT / "g0d_G2_yardstick_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(prow)
    nP = len(prow)
    meta_ok = [r for r in prow if r["meta_same_all"]]
    scene_ok = [r for r in prow if r["meta_same_all"] and r["identical"] == "yes"]
    ky = sum(1 for r in scene_ok if r["success1"] != r["success4"])
    py, ly, hy = wilson(ky, len(scene_ok))
    kall = sum(1 for r in prow if r["success1"] != r["success4"])
    src_pairs = Counter((r["src1"], r["src4"]) for r in prow)
    act_id = sum(1 for r in scene_ok if tb(r["actions_identical"]))
    ch_id = sum(1 for r in scene_ok if tb(r["all_chunks_identical"]))
    fc0 = sum(1 for r in scene_ok if float(r["first_chunk_exec_maxdiff"]) == 0)
    Tid = sum(1 for r in scene_ok if int(r["T1"]) == int(r["T4"]))
    diff_fields = Counter(r["meta_diff_fields"] for r in prow if not r["meta_same_all"])
    worst = Counter(r["worst_array"] for r in prow if r["identical"] != "yes")
    fd = [int(r["first_diff_call"]) for r in scene_ok if int(r["first_diff_call"]) >= 0]
    # GPU-0 vs GPU-0 originals of the same pairs (context only)
    o4 = last(N / "campaign4")
    g00 = [(k1, k4) for k1, _, k4, _ in pairs if str(o1.get(k1, {}).get("gpu")) == "0" and str(o4.get(k4, {}).get("gpu")) == "0"]
    k00 = sum(1 for k1, k4 in g00 if tb(o1[k1]["success"]) != tb(o4[k4]["success"]))
    L += ["## 3. G2 condition (b): yardstick, two GPU-1 runs of the same key", "",
          f"- campaign1_valid, LIBERO-10, seed 0: {len(c1s0)} episodes; campaign4_valid, 0 mm level: {len(c4z)} episodes; "
          f"matched by key (campaign-4 key without '|pert0um'): {len(pairs) + len(notgpu1)}; unmatched {len(unmatched)}; "
          f"matched but not both GPU 1: {len(notgpu1)}.",
          f"- Source of the two episodes of each pair (valid-set source dirs): "
          + ", ".join(f"{a} x {b}: {n}" for (a, b), n in sorted(src_pairs.items())),
          f"- Same key apart from the campaign, checked in the npz meta (task, task_id, bench, seed, init, init_file, "
          f"reset_index, reset_seed, noise_seed, policy, replan, max_steps, settle_steps, n_samples, camera): "
          f"{len(meta_ok)} of {nP} equal" + (f"; differing fields: {dict(diff_fields)}" if diff_fields else "") +
          f". The campaign-1 npz meta has no reset_index field (it predates it); campaign 1's reset index was taken "
          f"from: {dict(RI_SRC)} and compared with campaign 4's recorded reset_index.",
          f"- Initial scene (sim_state_after_reset / after_init / settled, fixture and body poses, names) exactly equal: "
          f"{sum(1 for r in prow if r['identical'] == 'yes')} of {nP}" +
          (f"; worst array where not: {dict(worst)}" if worst else "") +
          f"; compiled XML equal (mod content_type): {sum(1 for r in prow if r['xml_equal_mod_content_type'] is True)} of {nP}.",
          f"- **Valid pairs (meta equal and scene identical): {len(scene_ok)}** (G2 text: 500).",
          f"- Outcome differs: **{ky} of {len(scene_ok)} = {pct(py)}** [Wilson 95 % {pct(ly)}, {pct(hy)}] "
          f"(over all {nP} matched GPU-1 pairs: {kall}).",
          f"- Bit-identity (traces exist for all pairs: chunks, actions in the npz): first chunk executed row equal "
          f"{fc0} of {len(scene_ok)}; all chunks identical {ch_id}; executed actions identical {act_id}; length equal "
          f"{Tid}; first differing call where they differ (n = {len(fd)}) min/median/max: "
          + (f"{min(fd)} / {int(np.median(fd))} / {max(fd)}" if fd else "-") + ".",
          f"- Context (not part of G2): the GPU-0 originals of the same pairs ({len(g00)} pairs with both originals on "
          f"GPU 0): outcome differs in {k00}.", ""]
    d_gap = 100 * (p - py)
    L += [f"- Condition (b) as numbers: GPU-0 vs GPU-1 share {pct(p)} (all three campaigns) minus GPU-1 vs GPU-1 share "
          f"{pct(py)} = **{d_gap:+.2f} points**; threshold: not more than +2 points.", ""]
    # per campaign gap too
    L.append("  Per campaign, the same difference: " + "; ".join(
        f"{c} {100 * (per[c][2] / per[c][1] - py):+.2f}" for c in CAMPS) + " points.")
    L.append("")

    # ------------------------------------------------------------------ G2 (c)
    L += ["## 4. G2 condition (c): failure rate per campaign, original set vs valid set", "",
          "| campaign | n before (original, non-error) | failure before | n after (valid) | failure after | after - before (points) | |difference| < 1 point? (number vs threshold) |",
          "|---|---|---|---|---|---|---|"]
    for c in CAMPS:
        o = last(N / c)
        planned = [it["key"] for it in SC.read_jsonl(N / c / "plan.jsonl")]
        ob = [o[k] for k in planned if k in o and not o[k].get("error")]
        va = SC.read_jsonl(N / f"{c}_valid/episodes.jsonl")
        fb = sum(fail(r) for r in ob) / len(ob); fa = sum(fail(r) for r in va) / len(va)
        L.append(f"| {c} | {len(ob)} of {len(planned)} | {pct(fb)} | {len(va)} of {len(planned)} | {pct(fa)} | "
                 f"{100 * (fa - fb):+.2f} | {abs(100 * (fa - fb)):.2f} vs < 1 |")
    L += ["", "The last column restates the number against the threshold; no verdict is drawn here.", "",
          "Scope: G2 names campaigns 1, 2 and 4 (SmolVLA). Other SmolVLA GPU-0 episodes (validate: 4 keys, re-run "
          "complete with 0 outcome differences; _validate_perturb: 19 keys, stage 5 of the chain) are not in these "
          "counts.", f"Run time {time.time() - t0:.0f} s."]
    (OUT / "g0d_G2_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
