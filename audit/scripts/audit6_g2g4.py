"""[exp-Audit6] G2 / G4 (a) and the yardstick from the episode records (own code; CPU, <= 4 workers, nice 15).

ORIGINAL-vs-RE-RUN comparisons: the GPU-0 originals (data/smolvla_nominal/campaign{1,2,4}, data/pi05_nominal/campaign6)
are READ ONLY HERE, to compare an original with its GPU-1 re-run (labelled ORIGINAL in the output). No original enters
any recomputed statistic of a valid set.
  G2 (a): per campaign, keys whose last ORIGINAL record has gpu != '1' (GPU-0 keys); outcome (success flag) of that
          original record vs the valid-set record of the key; counts, Wilson 95 %.
  G2 (b): yardstick = campaign1_valid LIBERO-10 seed 0 x campaign4_valid level 0 (key + '|pert0um'), both GPU 1;
          source dirs; outcomes; all action chunks identical ('chunks' arrays of the two npz, exact equality).
  G2 (c): failure rate per campaign: ORIGINAL non-error records vs valid set.
  campaign 4 (effect.md row): re-run pairs with all chunks identical (ORIGINAL npz vs re-run npz).
  G4 (a): pi0.5 GPU-0 keys of the ORIGINAL campaign 6; keys with an error-free GPU-0 record vs the valid record;
          the 166 GPU-check re-runs: chunks bit-identical to their ORIGINAL?
Out: scratch/audit6/g2g4.json, g2g4.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit6_data as A  # noqa: E402
import json  # noqa: E402
from collections import Counter  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

OUT = A.RUN / "scratch/audit6"
res, txt = {}, []


def log(s):
    print(s, flush=True)
    txt.append(s)


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def chunks_equal(pair):
    fa, fb = pair
    try:
        with np.load(fa, allow_pickle=False) as za, np.load(fb, allow_pickle=False) as zb:
            a, b = za["chunks"], zb["chunks"]
            return bool(a.shape == b.shape and np.array_equal(a, b))
    except Exception as e:  # noqa: BLE001
        return f"error {e}"


def realfile(d, r):
    return os.path.realpath(d / r["file"])


pairs_c4, pairs_y, pairs_p = [], [], []
# ------------------------------------------------------------------ G2 (a), (c)
tot_k = tot_n = 0
for c in ("c1", "c2", "c4"):
    orig = A.last_by_key(A.load_original(c))          # ORIGINAL (GPU-0 records inside)
    val, _ = A.load_valid(c)
    val = {r["key"]: r for r in val}
    g0 = [k for k, r in orig.items() if str(r.get("gpu")) != "1"]
    diff = [k for k in g0 if bool(orig[k]["success"]) != bool(val[k]["success"])]
    sf = sum(1 for k in diff if orig[k]["success"])
    srcs = Counter(val[k].get("source_dir") for k in g0)
    on = [r for r in orig.values() if not r.get("error")]
    fo = 100 * sum(A.fail(r) for r in on) / len(on)
    fv = 100 * sum(A.fail(r) for r in val.values()) / len(val)
    tot_k += len(diff); tot_n += len(g0)
    res[f"G2_{c}"] = dict(gpu0_keys=len(g0), differ=len(diff), SF=sf, FS=len(diff) - sf, valid_source_of_gpu0_keys=dict(srcs),
                          fail_orig=fo, n_orig=len(on), fail_valid=fv, n_valid=len(val))
    log(f"G2 {c}: GPU-0 keys (ORIGINAL last record gpu != 1) {len(g0)}; valid record source {dict(srcs)}; outcome differs "
        f"{len(diff)} (S->F {sf}, F->S {len(diff) - sf}); failure ORIGINAL {fo:.2f} % (n {len(on)}) -> valid {fv:.2f} % (n {len(val)})")
    if c == "c4":
        lv = Counter(int(orig[k]["perturb_um"]) for k in diff)
        res["G2_c4_diff_levels"] = dict(lv)
        res["G2_c4_diff_tasks"] = sorted({A.short(orig[k]["task"])[:30] for k in diff})
        log(f"  campaign 4 differing keys by level {dict(lv)}, tasks {res['G2_c4_diff_tasks']}")
        per = {}
        for u in (0, 100, 1000, 3000, 10000):
            o = [r for r in orig.values() if int(r["perturb_um"]) == u and not r.get("error")]
            v = [r for r in val.values() if int(r["perturb_um"]) == u]
            per[u] = (100 * sum(A.fail(r) for r in o) / len(o), 100 * sum(A.fail(r) for r in v) / len(v),
                      sum(1 for k in g0 if int(orig[k]["perturb_um"]) == u))
        res["G2_c4_levels"] = per
        log("  campaign 4 failure per level ORIGINAL -> valid (GPU-0 keys): " +
            "; ".join(f"{u} um {a:.1f} -> {b:.1f} ({n})" for u, (a, b, n) in per.items()))
        for k in g0:
            pairs_c4.append((os.path.realpath(A.ORIG[c] / orig[k]["file"]), realfile(A.VALID[c], val[k])))
lo, hi = wilson(tot_k, tot_n)
res["G2_total"] = dict(differ=tot_k, n=tot_n, share=100 * tot_k / tot_n, wilson=[lo, hi])
log(f"G2 (a) total: {tot_k} of {tot_n} = {100 * tot_k / tot_n:.3f} % [Wilson {lo:.2f}, {hi:.2f}]")

# ------------------------------------------------------------------ G2 (b) yardstick
c1v, _ = A.load_valid("c1")
c4v, _ = A.load_valid("c4")
y1 = {r["key"]: r for r in c1v if r["bench"] == "libero_10" and int(r["seed"]) == 0}
y4 = {r["key"][: -len("|pert0um")]: r for r in c4v if int(r["perturb_um"]) == 0}
assert all(k.endswith("|pert0um") for k in (r["key"] for r in c4v if int(r["perturb_um"]) == 0))
common = sorted(set(y1) & set(y4))
both1 = sum(1 for k in common if str(y1[k]["gpu"]) == "1" and str(y4[k]["gpu"]) == "1")
srcp = Counter((y1[k].get("source_dir"), y4[k].get("source_dir")) for k in common)
dy = sum(1 for k in common if bool(y1[k]["success"]) != bool(y4[k]["success"]))
ns_eq = sum(1 for k in common if y1[k].get("noise_seed") == y4[k].get("noise_seed"))
rs_eq = sum(1 for k in common if y1[k].get("reset_seed") == y4[k].get("reset_seed"))
T_eq = sum(1 for k in common if y1[k]["T"] == y4[k]["T"])
for k in common:
    pairs_y.append((realfile(A.VALID["c1"], y1[k]), realfile(A.VALID["c4"], y4[k])))
ylo, yhi = wilson(max(dy, 0), len(common)) if common else (np.nan, np.nan)
res["G2_yardstick"] = dict(pairs=len(common), only_c1=len(set(y1) - set(y4)), only_c4=len(set(y4) - set(y1)), both_gpu1=both1,
                           sources={f"{a} x {b}": n for (a, b), n in srcp.items()}, differ=dy, wilson=[ylo, yhi],
                           noise_seed_equal=ns_eq, reset_seed_equal=rs_eq, T_equal=T_eq)
log(f"G2 (b) yardstick: pairs {len(common)} (unmatched c1 {len(set(y1) - set(y4))}, c4 {len(set(y4) - set(y1))}); both GPU 1 {both1}; "
    f"sources {dict(srcp)}; outcome differs {dy} [Wilson {ylo:.2f}, {yhi:.2f}] %; noise_seed equal {ns_eq}, reset_seed equal "
    f"{rs_eq}, length equal {T_eq}")

# ------------------------------------------------------------------ G4 (a)
po = A.load_original("p6")                     # ORIGINAL pi0.5 campaign 6 (all records)
pv, _ = A.load_valid("p6")
pv = {r["key"]: r for r in pv}
last = A.last_by_key(po)
g0keys = sorted({r["key"] for r in po if str(r.get("gpu")) != "1"})
g0ok = {}
for r in po:
    if str(r.get("gpu")) != "1" and not r.get("error"):
        g0ok[r["key"]] = r
only_crash = [k for k in g0keys if k not in g0ok]
cmp = [k for k in g0keys if k in g0ok]
d = [k for k in cmp if bool(g0ok[k]["success"]) != bool(pv[k]["success"])]
sf = sum(1 for k in d if g0ok[k]["success"])
nsucc = sum(1 for k in cmp if g0ok[k]["success"])
glo, ghi = wilson(len(d), len(cmp))
on = [r for r in last.values() if not r.get("error")]
res["G4_a"] = dict(gpu0_keys=len(g0keys), only_crash=only_crash, compared=len(cmp), differ=len(d), SF=sf, of_succ=nsucc,
                   FS=len(d) - sf, of_fail=len(cmp) - nsucc, wilson=[glo, ghi],
                   orig_finished=len(on), orig_fail=sum(A.fail(r) for r in on),
                   valid_source_of_gpu0_keys=dict(Counter(pv[k].get("source_dir") for k in g0keys)),
                   gpu1_records_of_gpu0_keys_in_orig=sum(1 for r in po if r["key"] in set(g0keys) and str(r.get("gpu")) == "1"))
log(f"G4 (a): GPU-0 keys in ORIGINAL campaign 6 {len(g0keys)}; only a crash record {only_crash}; compared {len(cmp)}; "
    f"differ {len(d)} = {100 * len(d) / len(cmp):.2f} % [Wilson {glo:.2f}, {ghi:.2f}]; S->F {sf} of {nsucc}; F->S {len(d) - sf} of "
    f"{len(cmp) - nsucc}; ORIGINAL finished {len(on)}, failures {res['G4_a']['orig_fail']}; valid sources "
    f"{res['G4_a']['valid_source_of_gpu0_keys']}")
for k in cmp:
    if pv[k].get("source_dir") == "data/pi05_nominal/campaign6_gpucheck":
        pairs_p.append((os.path.realpath(A.ORIG["p6"] / g0ok[k]["file"]), realfile(A.VALID["p6"], pv[k])))
rb = [k for k in g0keys if pv[k].get("source_dir") == "data/pi05_nominal/campaign6_rerun_b1"]
res["G4_rerun_b1_keys"] = rb
log(f"G4: valid records from campaign6_rerun_b1: {rb}; t_start "
    f"{[__import__('time').strftime('%Y-%m-%d %H:%M', __import__('time').localtime(pv[k]['t_start'])) for k in rb]}")

# ------------------------------------------------------------------ chunk identity (4 workers)
with Pool(4) as pool:
    for lab, pairs in (("c4_rerun_vs_ORIGINAL", pairs_c4), ("yardstick", pairs_y), ("pi05_gpucheck_vs_ORIGINAL", pairs_p)):
        r = pool.map(chunks_equal, pairs, chunksize=8)
        errs = [x for x in r if isinstance(x, str)]
        n_eq = sum(1 for x in r if x is True)
        res[f"chunks_{lab}"] = dict(pairs=len(pairs), all_chunks_identical=n_eq, errors=len(errs))
        log(f"chunks {lab}: {n_eq} of {len(pairs)} pairs with all chunks identical; errors {len(errs)} {errs[:2]}")
json.dump(res, open(OUT / "g2g4.json", "w"), indent=1, default=str)
(OUT / "g2g4.txt").write_text("\n".join(txt) + "\n")
