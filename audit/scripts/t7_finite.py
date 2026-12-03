"""[exp-T7] Validation item (f) and pipeline check: finiteness of every recorded float array of an episode and the
range of executed actions / recorded chunks against campaign 2 (results/sensor/c2_ranges.json, scripts/t7_c2_ranges.py)."""
import json
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
RANGE_KEYS = ("action", "chunks_env", "chunks")
# campaign-7 diagnostic, NaN BY DEFINITION where a correlation is undefined (call 0 has no previous call; sd 0 gives a
# constant field): exempt, and reported separately by the callers' noise checks
EXEMPT = {"img_noise_corr"}


def ranges():
    return json.loads((RUN / "results/sensor/c2_ranges.json").read_text())


def nonfinite_arrays(z):
    """names of float arrays with any non-finite value (z: dict or NpzFile). NaN placeholders that the recorder writes
    by design for objects without a root body (obj_quat / obj_pos_f32 / obj_pos) are counted too: none exist in
    LIBERO-10 (campaign 2 has 0 episodes with any non-finite float array)."""
    files = z.files if hasattr(z, "files") else list(z)
    return [k for k in files if k not in EXEMPT and np.asarray(z[k]).dtype.kind == "f" and not np.all(np.isfinite(z[k]))]


def _oor(a, lo, hi):
    below, above = np.maximum(lo - a, 0), np.maximum(a - hi, 0)
    m = (below > 0) | (above > 0)
    return dict(n_out_of_range=int(m.sum()), max_exceed=float(max(below.max(), above.max())) if a.size else 0.0,
                dims=sorted({int(d) for d in np.nonzero(m)[1]}))


def episode_check(path, R=None):
    """Two range rules: 'minmax' = the original (f) (per-dimension min / max over campaign 2; rule of 11:15) and 'pct' =
    the amended (f) (lead, 2026-11-19 ~17:25: campaign 2's 0.01-99.99 percentile span widened to 1.5 x per dimension,
    the rule of results/gpu_check/scan.md). ok = finite AND inside the amended bounds."""
    R = R or ranges()
    with np.load(path, allow_pickle=False) as z:
        nf = nonfinite_arrays(z)
        out = dict(file=str(path), nonfinite_arrays=nf)
        for k in RANGE_KEYS:
            a = np.asarray(z[k], np.float64).reshape(-1, 7)
            mm = _oor(a, np.array(R[k]["min"]), np.array(R[k]["max"]))
            pc = _oor(a, np.array(R["pct"][k]["bound_lo"]), np.array(R["pct"][k]["bound_hi"]))
            out[k] = dict(n_values=int(a.size), n_out_of_range=mm["n_out_of_range"], max_exceed=mm["max_exceed"],
                          dims_minmax=mm["dims"], n_out_of_range_pct=pc["n_out_of_range"], max_exceed_pct=pc["max_exceed"],
                          dims_pct=pc["dims"], min=a.min(0).tolist(), max=a.max(0).tolist())
    out["ok_minmax"] = not nf and all(out[k]["n_out_of_range"] == 0 for k in RANGE_KEYS)
    out["ok"] = not nf and all(out[k]["n_out_of_range_pct"] == 0 for k in RANGE_KEYS)
    return out


def check_dirs(dirs):
    R = ranges()
    eps = []
    for d in dirs:
        d = Path(d)
        if not (d / "episodes.jsonl").exists():
            continue
        last = {}
        for l in open(d / "episodes.jsonl"):
            if l.strip():
                r = json.loads(l); last[r["key"]] = r
        for r in last.values():
            if not r.get("error"):
                eps.append(dict(vdir=d.name, key=r["key"], **episode_check(d / r["file"], R)))
    return dict(n_episodes=len(eps), n_nonfinite=sum(1 for e in eps if e["nonfinite_arrays"]),
                n_out_of_range={k: sum(1 for e in eps if e[k]["n_out_of_range"]) for k in RANGE_KEYS},
                n_values_out_of_range={k: sum(e[k]["n_out_of_range"] for e in eps) for k in RANGE_KEYS},
                max_exceed={k: max((e[k]["max_exceed"] for e in eps), default=0.0) for k in RANGE_KEYS},
                n_out_of_range_pct={k: sum(1 for e in eps if e[k]["n_out_of_range_pct"]) for k in RANGE_KEYS},
                n_values_out_of_range_pct={k: sum(e[k]["n_out_of_range_pct"] for e in eps) for k in RANGE_KEYS},
                max_exceed_pct={k: max((e[k]["max_exceed_pct"] for e in eps), default=0.0) for k in RANGE_KEYS},
                all_ok_minmax=bool(eps) and all(e["ok_minmax"] for e in eps),
                all_ok=bool(eps) and all(e["ok"] for e in eps), reference=R["source"], pct_rule=R["pct"]["rule"],
                episodes=eps)
