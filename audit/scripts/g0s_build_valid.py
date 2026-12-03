"""[exp-G0S] Build the merged valid set data/smolvla_nominal/<campaign>_valid/ (re-runnable, works on partial data).

Usage: python scripts/g0s_build_valid.py <campaign>        (campaign1 | campaign2 | campaign4)
  <campaign>_valid = for every key of the original plan, in plan order:
    * original record on GPU 1 (no error)                  -> original episode (source_dir = <campaign>, rerun_of_gpu0 false)
    * original on GPU 0 and a GPU-1 re-run in <campaign>_gpu1 that has a successful last record AND an identical scene
      (scripts/g0s_scene_check.py, refreshed first)       -> re-run episode (source_dir = <campaign>_gpu1, rerun_of_gpu0 true)
    * otherwise                                            -> MISSING (never filled with a GPU-0 episode)
  episodes.jsonl: one record per present key with exactly the fields of the original record (values of the episode
  used) plus source_dir, rerun_of_gpu0 and, for re-runs, rerun_extra (the re-run record's additional fields);
  file = same relative path as in the original; episodes/<bench>/<file>.npz are relative symlinks to the episode used.
  plan.jsonl, units.jsonl, meta.json, launches.txt copied unchanged from the original; valid_set.json = provenance and
  counts (missing keys listed). The directory is rebuilt from scratch on every call (atomic swap).
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)
N = RUN / "data/smolvla_nominal"


def read_jsonl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def main():
    camp = sys.argv[1]
    assert camp in ("campaign1", "campaign2", "campaign4"), camp
    src, rr, out = N / camp, N / f"{camp}_gpu1", N / f"{camp}_valid"
    scene = {}
    if (rr / "plan.jsonl").exists():
        subprocess.run([sys.executable, str(RUN / "scripts/g0s_scene_check.py"), str(rr), "--quiet"], check=False)
        p = RUN / "results/gpu0_rerun" / f"smolvla_{camp}" / "scene_check.csv"
        if p.exists():
            for r in csv.DictReader(open(p)):
                scene[r["key"]] = (r["identical"] == "yes" and r["noise_seed_equal"] == "True")
    plan = read_jsonl(src / "plan.jsonl")
    lo, lr = {}, {}
    for r in read_jsonl(src / "episodes.jsonl"):
        lo[r["key"]] = r
    for r in read_jsonl(rr / "episodes.jsonl"):
        lr[r["key"]] = r
    tmp = out.with_name(out.name + ".tmp")
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    recs, missing, why = [], [], {}
    n_orig = n_rerun = 0
    for it in plan:
        k = it["key"]
        o = lo.get(k)
        if o is None or o.get("error"):
            missing.append(k); why[k] = "no valid original record"; continue
        if str(o.get("gpu")) == "1":
            rec = dict(o, source_dir=str(src.relative_to(RUN)), rerun_of_gpu0=False)
            target = src / o["file"]; n_orig += 1
        else:
            r = lr.get(k)
            if r is None:
                missing.append(k); why[k] = "gpu-0 original, not re-run yet"; continue
            if r.get("error"):
                missing.append(k); why[k] = "gpu-0 original, re-run crashed"; continue
            if str(r.get("gpu")) != "1":
                missing.append(k); why[k] = "re-run not on GPU 1"; continue
            if not scene.get(k, False):
                missing.append(k); why[k] = "re-run scene/noise not identical (flagged) or not checked"; continue
            rec = {f: r.get(f) for f in o.keys()}
            rec.update(source_dir=str(rr.relative_to(RUN)), rerun_of_gpu0=True,
                       rerun_extra={f: v for f, v in r.items() if f not in o})
            assert r["file"] == o["file"], (k, r["file"], o["file"])
            target = rr / r["file"]; n_rerun += 1
        assert target.exists(), target
        link = tmp / o["file"]
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(os.path.relpath(target, link.parent), link)
        recs.append(rec)
    with open(tmp / "episodes.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    for fn in ["plan.jsonl", "units.jsonl", "meta.json", "launches.txt"]:
        if (src / fn).exists():
            shutil.copy2(src / fn, tmp / fn)
    from collections import Counter
    info = dict(campaign=camp, built=time.strftime("%Y-%m-%d %H:%M:%S"), builder="scripts/g0s_build_valid.py",
                planned=len(plan), present=len(recs), from_original_gpu1=n_orig, from_rerun_gpu1=n_rerun,
                missing=len(missing), missing_reasons=dict(Counter(why.values())), missing_keys=missing,
                complete=len(missing) == 0, rerun_complete_file=(rr / "COMPLETE").exists(),
                rule="original GPU-1 episodes + GPU-1 re-runs of GPU-0 keys with identical scene; no GPU-0 episode")
    json.dump(info, open(tmp / "valid_set.json", "w"), indent=1)
    if out.exists():
        assert (out / "valid_set.json").exists(), f"{out} exists but is not a valid set built by this script"
        old = out.with_name(out.name + ".old")
        if old.exists():
            shutil.rmtree(old)
        os.rename(out, old)
        os.rename(tmp, out)
        shutil.rmtree(old)
    else:
        os.rename(tmp, out)
    print(f"{out.relative_to(RUN)}: {len(recs)} of {len(plan)} keys present ({n_orig} original GPU-1, {n_rerun} GPU-1 "
          f"re-runs); MISSING {len(missing)} {dict(Counter(why.values()))}" + ("" if missing else " -> complete"))


if __name__ == "__main__":
    main()
