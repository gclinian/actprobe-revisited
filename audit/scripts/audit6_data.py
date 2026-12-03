"""[exp-Audit6] Own loader of the VALID episode records used by the round-6 / S-D / S-E audit (CPU only, read-only).

Every record set is read from its episodes.jsonl directly; the last record of a key is used; error records are
dropped; every used record must have gpu == '1' (asserted, counts reported by audit6_methodchecks.py).
Inputs (valid data only):
  data/smolvla_nominal/campaign1_valid (LIBERO-10 part), campaign2_valid, campaign4_valid, campaign5, campaign7,
  campaign8, data/pi05_nominal/campaign6_valid.
Originals (campaign1, campaign2, campaign4, pi05 campaign6) are read ONLY by `load_original` for the comparison of an
original with its re-run (G2, G4 (a)); every use is labelled ORIGINAL in the outputs.

Exact-replicate set E of a LIBERO-10 scene (task, init): noise seeds 0, 2, 3, 4, 5, plus seed 1 if the task has no
movable fixture (n_fixtures == 0 in the campaign-1 records of the task; my own rule, cross-checked against
results/own/twin_pairs.csv in audit6_methodchecks.py).
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json
from collections import defaultdict
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
SM = RUN / "data/smolvla_nominal"
VALID = {"c1": SM / "campaign1_valid", "c2": SM / "campaign2_valid", "c4": SM / "campaign4_valid",
         "c5": SM / "campaign5", "c7": SM / "campaign7", "c8": SM / "campaign8",
         "p6": RUN / "data/pi05_nominal/campaign6_valid"}
ORIG = {"c1": SM / "campaign1", "c2": SM / "campaign2", "c4": SM / "campaign4", "p6": RUN / "data/pi05_nominal/campaign6"}


def read_jsonl(p):
    out = []
    with open(p) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def short(task):
    return task.split("/", 1)[-1]


def last_by_key(recs):
    d = {}
    for r in recs:
        d[r["key"]] = r
    return d


def load_valid(name):
    """last record per key, error-free, gpu asserted '1'. Returns (records_used, info)."""
    recs = read_jsonl(VALID[name] / "episodes.jsonl")
    last = last_by_key(recs)
    used = [r for r in last.values() if not r.get("error")]
    bad = [r["key"] for r in used if str(r.get("gpu")) != "1"]
    assert not bad, (name, bad[:3])
    info = dict(records=len(recs), keys=len(last), used=len(used), errors_last=sum(1 for r in last.values() if r.get("error")),
                errors_any=sum(1 for r in recs if r.get("error")), gpu_all=sorted({str(r.get("gpu")) for r in recs}),
                gpu_used=sorted({str(r.get("gpu")) for r in used}))
    return used, info


def load_original(name):
    """ORIGINAL campaign (contains GPU-0 records): for original-vs-re-run comparisons only."""
    return read_jsonl(ORIG[name] / "episodes.jsonl")


def fail(r):
    return int(not r["success"])


class SmolData:
    """SmolVLA LIBERO-10 outcome tables from the valid sets."""

    def __init__(self):
        c1, self.i1 = load_valid("c1")
        c2, self.i2 = load_valid("c2")
        c1 = [r for r in c1 if r["bench"] == "libero_10"]
        self.c1, self.c2 = c1, c2
        nfix = defaultdict(set)
        for r in c1:
            nfix[short(r["task"])].add(int(r.get("n_fixtures", -1)))
        self.nfix = {t: v for t, v in nfix.items()}
        self.exact_task = {t: (v == {0}) for t, v in nfix.items()}
        self.tasks = sorted(self.exact_task)
        self.tix = {t: i for i, t in enumerate(self.tasks)}
        self.scenes = sorted({(short(r["task"]), int(r["init"])) for r in c1})
        assert len(self.scenes) == 500 and len(self.tasks) == 10
        self.six = {g: i for i, g in enumerate(self.scenes)}
        self.s_task = [self.tix[t] for t, _ in self.scenes]
        self.clean = defaultdict(dict)            # scene -> seed -> fail (all clean seeds 0-5)
        for r in c1 + c2:
            g = (short(r["task"]), int(r["init"]))
            s = int(r["seed"])
            assert s not in self.clean[g], (g, s)
            self.clean[g][s] = fail(r)
        self.E = {g: {s: y for s, y in d.items() if s in (0, 2, 3, 4, 5) or (s == 1 and self.exact_task[g[0]])}
                  for g, d in self.clean.items()}

    def campaign(self, name, filt=None):
        recs, info = load_valid(name)
        if filt:
            recs = [r for r in recs if filt(r)]
        out = defaultdict(dict)
        for r in recs:
            g = (short(r["task"]), int(r["init"]))
            s = int(r["seed"])
            assert s not in out[g], (name, g, s)
            out[g][s] = fail(r)
        return out, recs, info
