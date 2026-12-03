"""[exp-Audit6] Method checks (i)-(v) of the round-6 audit -> scratch/audit6/methodchecks.txt (+ .json). CPU, read-only.

(i)   gpu field of every record of the valid sets and of campaigns 5, 7, 8 (counts per set; used records)
(ii)  campaign-8 displacement per record == campaign-4 (valid) 3 mm displacement of the same scene (realised dx, dy per
      object from perturb_objects; expected_dxdy; c4_key)
(iii) campaign 8: 1,000 finished records, no error record, seeds 2 and 3 x 500 scenes; timeline (pause / finish)
(iv)  timing of the first campaign-7 / campaign-8 episode (for the registration check; git part in audit6_predhist.py)
(v)   guard index: every non-GPU-1 record whose file exists and is also the file of a GPU-1 record of the same set
      (all episodes.jsonl under data/), and the exempted file's provenance
"""
import ast
import json
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit6_data as A  # noqa: E402

OUT = A.RUN / "scratch/audit6"
OUT.mkdir(parents=True, exist_ok=True)
lines, J = [], {}


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


def lt(t):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(float(t)))


# (i)
p("## (i) gpu field per set (all records / used records = last record of key, error-free)")
J["i"] = {}
for n in ("c1", "c2", "c4", "c5", "c7", "c8", "p6"):
    used, info = A.load_valid(n)
    allr = A.read_jsonl(A.VALID[n] / "episodes.jsonl")
    g_all = Counter(str(r.get("gpu")) for r in allr)
    g_used = Counter(str(r.get("gpu")) for r in used)
    cvd = Counter(str(r.get("cuda_visible_devices")) for r in used)
    J["i"][n] = dict(path=str(A.VALID[n].relative_to(A.RUN)), records=len(allr), used=len(used), gpu_all=dict(g_all),
                     gpu_used=dict(g_used), errors_any=info["errors_any"], cuda_visible_devices_used=dict(cvd))
    p(f"{n} {A.VALID[n].relative_to(A.RUN)}: records {len(allr)}, used {len(used)}, gpu(all) {dict(g_all)}, "
      f"gpu(used) {dict(g_used)}, error records {info['errors_any']}, cuda_visible_devices(used) {dict(cvd)}")
# symlink targets of the valid sets' episode files: must not resolve into a GPU-0 file of the guard index
gpu0_files = set(open(A.RUN / "scratch/g0b/index/gpu0_episode_files.txt").read().split())
for n in ("c1", "c2", "c4", "p6"):
    used, _ = A.load_valid(n)
    hits = [r["key"] for r in used if os.path.realpath(A.VALID[n] / r["file"]) in gpu0_files]
    tgt = Counter(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(A.VALID[n] / r["file"])))).split("/data/")[-1]
                  for r in used)
    p(f"{n}: episode files resolving to a guard-index GPU-0 file: {len(hits)}; resolved source dirs {dict(tgt)}")
    J["i"][n]["files_in_gpu0_index"] = len(hits)
    J["i"][n]["resolved_dirs"] = dict(tgt)
    # the resolved file's source record must be GPU 1
    src_bad = 0
    cache = {}
    for r in used:
        sd = r.get("source_dir")
        if not sd:
            continue
        if sd not in cache:
            cache[sd] = {q["file"]: q for q in A.read_jsonl(A.RUN / sd / "episodes.jsonl")}
        q = cache[sd].get(r["file"])
        if q is None or str(q.get("gpu")) != "1" or q.get("error"):
            src_bad += 1
    p(f"{n}: records whose source-dir record (same file) is missing / not GPU 1 / an error: {src_bad}")
    J["i"][n]["source_record_not_gpu1"] = src_bad

# (ii)
p("\n## (ii) campaign-8 displacement vs campaign-4 (valid) 3 mm")
c8, _ = A.load_valid("c8")
c4, _ = A.load_valid("c4")
c4_3 = {(A.short(r["task"]), int(r["init"])): r for r in c4 if int(r["perturb_um"]) == 3000}
n_ok = n_bad = n_exp_ok = n_key_ok = n_flag = 0
maxdiff = 0.0
bad = []
for r in c8:
    g = (A.short(r["task"]), int(r["init"]))
    q = c4_3[g]
    o8 = ast.literal_eval(r["perturb_objects"]) if isinstance(r["perturb_objects"], str) else r["perturb_objects"]
    o4 = ast.literal_eval(q["perturb_objects"]) if isinstance(q["perturb_objects"], str) else q["perturb_objects"]
    d8 = {o["name"]: (o["dx"], o["dy"]) for o in o8}
    d4 = {o["name"]: (o["dx"], o["dy"]) for o in o4}
    same = d8.keys() == d4.keys() and all(d8[k] == d4[k] for k in d8)
    if d8.keys() == d4.keys():
        maxdiff = max([maxdiff] + [abs(d8[k][i] - d4[k][i]) for k in d8 for i in (0, 1)])
    n_ok += same
    if not same:
        bad.append(r["key"])
    ex = ast.literal_eval(r["expected_dxdy"]) if isinstance(r["expected_dxdy"], str) else r["expected_dxdy"]
    ex4 = [list(d4[o["name"]]) for o in sorted(o4, key=lambda o: o["obj_index"])]
    n_exp_ok += (ex == ex4)
    n_key_ok += (r["c4_key"] == q["key"])
    n_flag += (r.get("dxdy_equal_c4") is True)
p(f"campaign-8 records {len(c8)}: realised (dx, dy) of every object exactly equal to campaign-4 3 mm of the same scene: "
  f"{n_ok}; not equal {len(bad)} {bad[:3]}; max |diff| {maxdiff}; expected_dxdy == campaign-4 realised (obj_index order): "
  f"{n_exp_ok}; c4_key == campaign-4 3 mm key: {n_key_ok}; dxdy_equal_c4 flag True: {n_flag}")
src3 = Counter(r.get("source_dir") for r in c4_3.values())
gpu3 = Counter(str(r.get("gpu")) for r in c4_3.values())
p(f"campaign-4 valid 3 mm records: {len(c4_3)}, source dirs {dict(src3)}, gpu {dict(gpu3)}")
J["ii"] = dict(n=len(c8), equal=n_ok, maxdiff=maxdiff, expected_equal=n_exp_ok, key_equal=n_key_ok, flag=n_flag,
               c4_3mm_source=dict(src3))

# (iii)
p("\n## (iii) campaign 8 completeness and timeline")
allr = A.read_jsonl(A.VALID["c8"] / "episodes.jsonl")
plan = A.read_jsonl(A.VALID["c8"] / "plan.jsonl")
keys = Counter(r["key"] for r in allr)
seeds = Counter(int(r["seed"]) for r in allr)
scen = defaultdict(set)
for r in allr:
    scen[int(r["seed"])].add((A.short(r["task"]), int(r["init"])))
pk = {q["key"] for q in plan}
p(f"records {len(allr)}, distinct keys {len(keys)}, error records {sum(1 for r in allr if r.get('error'))}, "
  f"success None {sum(1 for r in allr if r.get('success') is None)}; seeds {dict(seeds)}; scenes per seed "
  f"{ {s: len(v) for s, v in scen.items()} }; plan {len(plan)} keys, plan keys without record {len(pk - set(keys))}, "
  f"records not in plan {len(set(keys) - pk)}")
ts = sorted(float(r["t_end"]) for r in allr)
pause = time.mktime(time.strptime("2026-11-19 23:57:00", "%Y-%m-%d %H:%M:%S"))
launch = Counter(r["launch"] for r in allr)
p(f"first t_start {lt(min(float(r['t_start']) for r in allr))}; last t_end {lt(ts[-1])}; records with t_end before "
  f"2026-11-19 23:57: {sum(1 for t in ts if t < pause)}; by launch {dict(launch)}")
J["iii"] = dict(records=len(allr), keys=len(keys), errors=sum(1 for r in allr if r.get("error")), seeds=dict(seeds),
                first_start=lt(min(float(r['t_start']) for r in allr)), last_end=lt(ts[-1]),
                before_pause=sum(1 for t in ts if t < pause), launches=dict(launch))
c7 = A.read_jsonl(A.VALID["c7"] / "episodes.jsonl")
p(f"campaign 7: first t_start {lt(min(float(r['t_start']) for r in c7))}, last t_end {lt(max(float(r['t_end']) for r in c7))}, "
  f"launches {dict(Counter(r['launch'] for r in c7))}, error records {sum(1 for r in c7 if r.get('error'))}, "
  f"non-finite flagged fields none recorded")
J["iv"] = dict(c7_first=lt(min(float(r['t_start']) for r in c7)), c8_first=J["iii"]["first_start"])

# (v)
p("\n## (v) guard index: non-GPU-1 records whose file is also the file of a GPU-1 record in the same set")
cases = []
n_sets = 0
for jl in sorted((A.RUN / "data").glob("**/episodes.jsonl")):
    n_sets += 1
    recs = A.read_jsonl(jl)
    g1 = defaultdict(list)
    for i, r in enumerate(recs):
        if str(r.get("gpu")) == "1" and r.get("file"):
            g1[r["file"]].append((i, r))
    for i, r in enumerate(recs):
        if str(r.get("gpu")) != "1" and r.get("file") and r["file"] in g1:
            fp = jl.parent / r["file"]
            st = fp.stat() if fp.exists() else None
            cases.append(dict(set=str(jl.parent.relative_to(A.RUN)), file=r["file"], rec_index=i, gpu=r.get("gpu"),
                              error=bool(r.get("error")), launch=r.get("launch"), file_bytes=r.get("file_bytes"),
                              later_gpu1=[dict(index=j, launch=q.get("launch"), error=bool(q.get("error")),
                                               file_bytes=q.get("file_bytes"), t_start=lt(q["t_start"]),
                                               t_end=lt(q["t_end"]), t_end_raw=q["t_end"]) for j, q in g1[r["file"]]],
                              disk_size=st.st_size if st else None, disk_mtime=lt(st.st_mtime) if st else None,
                              disk_mtime_raw=st.st_mtime if st else None))
p(f"episodes.jsonl files scanned: {n_sets}; non-GPU-1 records sharing a file path with a GPU-1 record: {len(cases)}")
for c in cases:
    p(json.dumps(c))
info = json.load(open(A.RUN / "scratch/g0b/index/index_info.json"))
p(f"index_info.json (built {info['built']}): n_episode_files {info['n_episode_files']}, exemptions "
  f"{len(info['crash_records_superseded_by_gpu1_file'])}: {info['crash_records_superseded_by_gpu1_file']}")
before = set(open(A.RUN / "scratch/g0e/gpu0_episode_files.before.txt").read().split())
now = set(open(A.RUN / "scratch/g0b/index/gpu0_episode_files.txt").read().split())
p(f"guard list before the edit {len(before)}, now {len(now)}; removed {sorted(before - now)}; added {sorted(now - before)}")
J["v"] = dict(cases=cases, exempt=info["crash_records_superseded_by_gpu1_file"], before=len(before), now=len(now),
              removed=sorted(before - now), added=sorted(now - before))
(OUT / "methodchecks.txt").write_text("\n".join(lines) + "\n")
json.dump(J, open(OUT / "methodchecks.json", "w"), indent=1, default=str)
