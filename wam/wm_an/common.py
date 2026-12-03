"""[exp-an] Paths, constants and small I/O helpers of the analysis pipeline (wm_an).

Layout
  feature sets   $RUN/data/an/features/<tag>/metrics_logs/task_<i>.jsonl + meta.json + task_embeddings.npy (copy)
  predictions    $RUN/data/an/pred/<tag>/<protocol>/<kind>/<fold>/<detector>/<seed>/...
  results        <worktree>/results/an/<tag>/{metrics.csv, alpha_sweep.csv, timeliness.csv, bootstrap.csv, ...}
Threads are pinned to 1 before numpy is imported (every run is single-threaded; parallelism = process pool).
"""
from __future__ import annotations
import os as _os  # [release] WM_REPO = ActProbe checkout (bcdd52d) + this overlay; WM_RUN = run directory (default <WM_REPO>/../..)
_WM_REPO = _os.environ.get("WM_REPO", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
_WM_RUN = _os.environ.get("WM_RUN", _os.path.dirname(_os.path.dirname(_WM_REPO)))
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.join(_os.path.dirname(_WM_RUN), "actprobe-audit"))  # [release] run directory of the audit part (audit/ of the release)

import json
import os
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[1]                       # worktree root
RUN = Path(os.environ.get("WM_RUN", REPO.parents[1]))             # run directory
DATA_AN = RUN / "data" / "an"
FEAT = DATA_AN / "features"
PRED = DATA_AN / "pred"
RES = REPO / "results" / "an"
EARLIER = Path(_AUDIT_ROOT)   # READ-ONLY
OFFICIAL_BENCH = "pi0_libero"     # repo package used for every LIBERO-10 feature set (embedding key = task_id)
OFFICIAL_CODE = REPO / "benchmarks" / OFFICIAL_BENCH / "code"
OFFICIAL_DATA = REPO / "benchmarks" / OFFICIAL_BENCH / "data"

DETECTORS_LEARNED = ["actprobe", "lang_time", "feat_time", "tce_only", "acm_only"]
DETECTORS_FREE = ["stac", "tce_runmax", "acm_runmean", "task_prior", "clock"]
DETECTORS = DETECTORS_LEARNED + DETECTORS_FREE
# masks applied to the official model input x = [z(ACM), z(TCE), t/100] and the 1024-d instruction embedding
# (keep ACM, keep TCE, keep t/100, keep embedding)
MASKS = {
    "actprobe":  (True, True, True, True),
    "lang_time": (False, False, True, True),
    "feat_time": (True, True, True, False),
    "tce_only":  (False, True, True, True),
    "acm_only":  (True, False, True, True),
}
QS = [0.25, 0.5, 1.0]
ALPHA = 0.15
ALPHAS = [0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
          0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]   # = eval_alpha_sweep.ALPHAS
N_BOOT = 2000
TIE_TOL = 1e-6   # as E/scripts/cv_lib.py: learned-probe float noise snapped before same-task ranking


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=1, default=_np_default) + "\n")
    tmp.replace(path)


def _np_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def read_jsonl(p):
    out = []
    with open(p) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def task_instructions():
    """{task_<i>: instruction} of the shipped LIBERO-10 embeddings."""
    return json.loads((OFFICIAL_DATA / "task_instructions.json").read_text())


def instruction_to_task():
    m = {}
    for k, v in task_instructions().items():
        key = norm_instr(v)
        assert key not in m
        m[key] = k
    return m


def norm_instr(s):
    return " ".join(str(s).strip().lower().split())


def feature_dir(tag):
    return FEAT / tag


def load_feature_meta(tag):
    return json.loads((feature_dir(tag) / "meta.json").read_text())


def status_label(meta):
    """'complete, n of N' / 'partial, n of N' / 'completeness unknown, n episodes' for table headers."""
    n = meta.get("n_present", meta.get("n_episodes"))
    N = meta.get("n_planned")
    extra = (meta.get("counts") or {}).get("n_not_in_plan") or 0
    if extra:
        return status_label({k: v for k, v in meta.items() if k != "counts"}) + f" (+{extra} not in plan)"
    if meta.get("complete") is True:
        return f"complete, {n} of {N}" if N else f"complete, {n} episodes"
    if meta.get("complete") is False:
        return f"partial, {n} of {N}"
    return f"completeness unknown, {n} episodes"


MIN_FAIL_METRICS = 15   # = the evaluability rule of predictions.tsv (P5-P12: ">= 15 failures"); was 5 before 2026-11-20 17:55


def na_cell(meta_or_nfail, n_eps=None):
    """'n/a (k failures)' for AUROC / F1 / T-det cells when the set has one outcome class or fewer than
    MIN_FAIL_METRICS failures, else None."""
    if isinstance(meta_or_nfail, dict):
        k, n = meta_or_nfail["n_fail"], meta_or_nfail["n_episodes"]
    else:
        k, n = meta_or_nfail, n_eps
    if k < MIN_FAIL_METRICS or k == n:
        return f"n/a ({k} failure{'' if k == 1 else 's'})"
    return None


def seeds_of(tag):
    """Sorted noise seeds present in a feature set (from the feature jsonl)."""
    out = set()
    for p in sorted((feature_dir(tag) / "metrics_logs").glob("task_*.jsonl")):
        out |= {int(r["seed"]) for r in read_jsonl(p)}
    return sorted(out)


def protocol_a_seeds(tag):
    """Noise seed(s) of the protocol-A cohort (50 episodes per task, one rollout per scene): the set's only seed for a
    single-seed set (e.g. c3Bs1 -> [1]); seed 0 for the multi-seed reference sets (smolvla_lw, pi05_full), as before.
    Multi-seed CAMPAIGN sets (c3B2) do not run protocol A at all (wm_an_report indomain-check)."""
    s = seeds_of(tag)
    return [s[0]] if len(s) == 1 else [0]


def cohort_stamp(tag, seeds=None):
    """md5 over (audit_id, key, label, length) of the cohort the official loader gives now (protocol A: seeds=[0])."""
    import hashlib
    from wm_an.dataset import load_cohort
    h = hashlib.md5()
    for e in load_cohort(tag, seeds=seeds):
        h.update(f"{e['audit_id']}|{e['key']}|{e['label']}|{e['length']};".encode())
    return h.hexdigest()


def indomain_state(tag):
    """'current' if results/an/<tag>/indomain_cohort.json matches the cohort of the current feature set for every
    protocol it lists, 'stale' if any differs, None if the tag has no in-domain stamp (never trained)."""
    p = RES / tag / "indomain_cohort.json"
    if not p.exists():
        return None
    st = json.loads(p.read_text())
    for prot, v in st.items():
        if cohort_stamp(tag, seeds=protocol_a_seeds(tag) if prot in ("A", "Afixed") else None) != v["stamp"]:
            return "stale"
    return "current"


def write_indomain_stamp(tag, prot, n_episodes, n_fail):
    p = RES / tag / "indomain_cohort.json"
    st = json.loads(p.read_text()) if p.exists() else {}
    st[prot] = dict(stamp=cohort_stamp(tag, seeds=protocol_a_seeds(tag) if prot in ("A", "Afixed") else None),
                    n_episodes=n_episodes,
                    n_fail=n_fail)
    dump(p, st)


def pi05_reference():
    """The pi0.5 reference set: pi05_full (all 1,500 keys, one good-GPU rollout each) once its feature set is complete
    and its in-domain results are current; until then the earlier 597-episode subset pi05_lw."""
    p = FEAT / "pi05_full" / "meta.json"
    if p.exists() and json.loads(p.read_text()).get("complete") is True and indomain_state("pi05_full") == "current":
        return "pi05_full"
    return "pi05_lw"


SUPERSEDED = {"pi05_lw": "superseded: failure-enriched subset (430 originals + 166 case-control re-runs + 1), see "
                         "results/audit/round-02.md"}


def superseded(tag):
    """Header line for a set that is no longer a cross-set reference, else None."""
    if tag == "pi05_lw" and pi05_reference() == "pi05_full":
        return SUPERSEDED["pi05_lw"]
    return None


class FileLock:
    """Blocking exclusive lock (fcntl) on data/an/locks/<name>.lock; re-entrant across processes via the env var
    WM_AN_LOCK_<NAME>=held that the holder exports to its children."""

    def __init__(self, name):
        self.name, self.fh = name, None
        self.env = f"WM_AN_LOCK_{name.upper()}"

    def __enter__(self):
        import fcntl
        if os.environ.get(self.env) == "held":
            return self
        (DATA_AN / "locks").mkdir(parents=True, exist_ok=True)
        self.fh = open(DATA_AN / "locks" / f"{self.name}.lock", "w")
        fcntl.flock(self.fh, fcntl.LOCK_EX)
        self.fh.write(f"{os.getpid()} {__import__('time').strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.fh.flush()
        os.environ[self.env] = "held"
        return self

    def __exit__(self, *a):
        import fcntl
        if self.fh is not None:
            fcntl.flock(self.fh, fcntl.LOCK_UN)
            self.fh.close()
            os.environ.pop(self.env, None)
