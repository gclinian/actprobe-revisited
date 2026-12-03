"""[exp-Audit8] Method checks (ii) and (iii) of R1, and (vi) campaign 9 / 10 emptiness. Read-only; prints a report.

(ii)  which episodes are locked; scenes / tasks of the evaluated sets; the two unseen-locked tasks (absent from the
      development scenes of rim_dev and from the protocol's development uids)
(iii) every record R1 used is a GPU-1 record: evaluated episodes (campaign 1/2 valid), exact-twin rehearsals (other
      replicates in campaign 1/2 valid), campaign 4 (1 / 3 / 10 mm GPU-1 records), campaign4_valid, campaign 8
(vi)  data/smolvla_nominal/campaign9 and campaign10 contain no episode record and a STOP file
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import csv
import glob
import json
from collections import Counter, defaultdict
import numpy as np

R = _AUDIT_ROOT
NOM = f"{R}/data/smolvla_nominal"
SD = f"{R}/results/method_own/eval_rim/scores"


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


lock = json.load(open(f"{R}/cache/e3/protocol/lock.json"))
dev = json.load(open(f"{R}/cache/e3/protocol/dev.json"))
locked = set(lock["locked_uids"])
devset = {d["uid"] for d in dev["dev"]}
eps = {r["uid"]: r for r in csv.DictReader(open(f"{SD}/episodes.tsv"), delimiter="\t")}
print("(ii) episodes.tsv rows", len(eps), "| in lock.json:", sum(u in locked for u in eps), "| in dev.json:",
      sum(u in devset for u in eps), "| lock ∩ dev:", len(locked & devset))
l10_locked = [u for u in locked if u.startswith("nom_long/")]
print("     locked uids with a LIBERO-10 task:", len(l10_locked), "| equal to episodes.tsv set:", set(l10_locked) == set(eps))
res = json.load(open(f"{R}/results/method_own/eval_rim/RESULT.json"))
unseen = res["meta"]["unseen_locked_tasks"]
devtasks = {u.split("|")[0] for u in devset}
for name in ("row_rim_exact_m1_all_gbt", "row_rim_disp_1mm_stac", "row_rim_disp_3mm_all_gbt", "row_rim_disp_3mm_m3_all_gbt",
             "row_rim_disp_10mm_subset_all_gbt", "row_rim_geometry_pre_stac"):
    keys = list(np.load(f"{SD}/{name}.npz")["keys"])
    sc = {eps[u]["scene"] for u in keys}
    tk = Counter(eps[u]["task"] for u in keys)
    per_task_scenes = Counter(eps[u]["task"] for u in {eps[k]["scene"]: k for k in keys}.values())
    fails = sum(int(eps[u]["label"]) for u in keys)
    print(f"     {name}: {len(keys)} eps, {fails} failing ({100 * fails / len(keys):.1f} %), {len(sc)} scenes, {len(tk)} tasks; "
          f"seeds {sorted(Counter(int(eps[u]['seed']) for u in keys).items())}; scenes per task {sorted(per_task_scenes.values())}")
for t in unseen:
    n_l = sum(1 for u in eps if eps[u]["task"] == t)
    print(f"     unseen-locked task {t.split('/')[-1][:60]}: in dev.json uids: {t in devtasks}; "
          f"in lock.unseen_lock_tasks: {t in lock['info']['unseen_lock_tasks']}; locked episodes {n_l}")
# rim_dev development scenes (tasks)
rd = json.load(open(f"{R}/results/method_own/rim_dev.json"))
rdt = set()
for r in rd["rows"].values():
    for k in ("tasks",):
        if k in r:
            rdt |= set(r[k])
print("     rim_dev.json tasks listed:", len(rdt), "| unseen-locked tasks among them:", [t in rdt for t in unseen])
l10dev = sorted({t for t in devtasks if t.startswith("nom_long/")})
print("     LIBERO-10 tasks with development uids:", len(l10dev), "| unseen-locked among them:", [t in l10dev for t in unseen])
devl10 = [u for u in devset if u.startswith("nom_long/")]
print("     development LIBERO-10 uids:", len(devl10), "fail rate (campaign 1/2 valid labels) computed below")

# (iii) GPU of every record
recs = {}
for c in ("campaign1_valid", "campaign2_valid"):
    for r in jl(f"{NOM}/{c}/episodes.jsonl"):
        recs[r["key"]] = (c, str(r.get("gpu")), r)
ev_gpu = Counter(recs[u][1] if u in recs else "MISSING" for u in eps)
print("(iii) evaluated episodes: gpu field of campaign 1/2 valid records:", dict(ev_gpu))
scenes_l = {eps[u]["scene"] for u in eps}
reps = [k for k, (c, g, r) in recs.items() if f"{r['task']}|init{int(r['init'])}" in scenes_l]
print("      all valid replicates of the locked LIBERO-10 scenes (exact-twin rehearsal pool):", len(reps),
      "gpu:", dict(Counter(recs[k][1] for k in reps)))
dl = [recs[u][2] for u in devl10 if u in recs]
print("      development LIBERO-10 episodes found:", len(dl), "failure rate", round(100 * np.mean([not r["success"] for r in dl]), 1))
c4 = jl(f"{NOM}/campaign4/episodes.jsonl")
g = defaultdict(Counter)
for r in c4:
    g[float(r["perturb_mm"])][str(r.get("gpu"))] += 1
print("      campaign 4 records by level and gpu:", {k: dict(v) for k, v in sorted(g.items())})
c4v = jl(f"{NOM}/campaign4_valid/episodes.jsonl")
print("      campaign4_valid gpu:", dict(Counter(str(r.get("gpu")) for r in c4v)), "levels",
      dict(Counter(float(r["perturb_mm"]) for r in c4v)))
c8 = jl(f"{NOM}/campaign8/episodes.jsonl")
plan8 = {json.loads(l)["key"] for l in open(f"{NOM}/campaign8/plan.jsonl") if l.strip()}
ok8 = {r["key"] for r in c8 if str(r.get("gpu")) == "1" and not r.get("error") and r.get("success") is not None}
print("      campaign 8 records:", len(c8), "gpu:", dict(Counter(str(r.get("gpu")) for r in c8)), "| plan", len(plan8),
      "| planned keys with a finished GPU-1 record:", len(plan8 & ok8))
# the 1 / 3 mm GPU-1 records equal campaign4_valid's
a = {(r["task"], int(r["init"]), float(r["perturb_mm"])): (bool(r["success"]), int(r["n_calls"])) for r in c4 if str(r.get("gpu")) == "1"}
b = {(r["task"], int(r["init"]), float(r["perturb_mm"])): (bool(r["success"]), int(r["n_calls"])) for r in c4v}
for lv in (1.0, 3.0, 10.0):
    ka = {k for k in a if k[2] == lv}
    print(f"      {lv} mm: campaign-4 GPU-1 keys {len(ka)}, equal to campaign4_valid on them: {all(a[k] == b.get(k) for k in ka)}")

# (vi) campaigns 9 and 10
for c in ("campaign9", "campaign10"):
    d = f"{NOM}/{c}"
    files = sorted(os.listdir(d))
    epf = [f for f in glob.glob(f"{d}/**/*", recursive=True) if f.endswith((".npz", ".pkl", ".h5"))]
    ej = f"{d}/episodes.jsonl"
    n_ej = len(jl(ej)) if os.path.exists(ej) else None
    print(f"(vi) {c}: top-level {files}; episode-like files {len(epf)}; episodes.jsonl records {n_ej}; STOP present {os.path.exists(d + '/STOP')}")
