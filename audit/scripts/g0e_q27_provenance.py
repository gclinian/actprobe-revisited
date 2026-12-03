"""[exp-G0E] Provenance of the records behind the Q27 numbers (scripts/lead_check_perturb_rep.py and
results/perturb_rep, step D06): run with the working directory = an overlay root of scripts/g0b_valid.py, e.g.
  bash scripts/g0b_run.sh scratch/g0b/out/real_S-D/root python -B scripts/g0e_q27_provenance.py
For every episodes.jsonl the check reads (campaign 4 at 3 mm, campaign 8, campaigns 1 and 2 LIBERO-10 seeds != 1),
with the same selection as lead_check_perturb_rep.py (no error; last record per key wins): the file it resolves to,
the number of records used, their gpu field, and the number of keys with more than one record. Prints json. CPU only.
"""
import collections
import json
import os
from pathlib import Path


def rows(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def summ(p, sel):
    rs = rows(p)
    used = {}
    nrec = collections.Counter()
    for r in rs:
        nrec[r["key"]] += 1
        if not r.get("error") and sel(r):
            used[r["key"]] = r                  # last record per key, as the check's dict assignment
    gpu = collections.Counter(str(r.get("gpu")) for r in used.values())
    all_gpu = collections.Counter(str(r.get("gpu")) for r in rs)
    return dict(file=str(p), resolves_to=os.path.realpath(p), records_in_file=len(rs), gpu_of_all_records=dict(all_gpu),
                records_used=len(used), gpu_of_used=dict(gpu), all_used_gpu1=set(gpu) == {"1"},
                keys_with_more_than_one_record=sum(1 for k in used if nrec[k] > 1),
                seeds_used=dict(sorted(collections.Counter(int(r["seed"]) for r in used.values()).items())))


D = Path("data/smolvla_nominal")
out = dict(
    cwd=os.getcwd(),
    campaign4_3mm=summ(D / "campaign4/episodes.jsonl", lambda r: int(r.get("perturb_um", -1)) == 3000),
    campaign8=summ(D / "campaign8/episodes.jsonl", lambda r: True),
    campaign1_L10_seed_not1=summ(D / "campaign1/episodes.jsonl", lambda r: r.get("bench") == "libero_10" and int(r["seed"]) != 1),
    campaign2_L10_seed_not1=summ(D / "campaign2/episodes.jsonl", lambda r: r.get("bench") == "libero_10" and int(r["seed"]) != 1),
)
out["every_used_record_gpu1"] = all(v["all_used_gpu1"] for k, v in out.items() if isinstance(v, dict))
print(json.dumps(out, indent=1))
