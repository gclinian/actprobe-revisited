"""[exp-G0F] Valid sets of the pi0 checkpoint = GPU-1 episodes only. Modelled on scripts/rr_pi05_build_valid.py. CPU.

  python scripts/g0f_pi0_build_valid.py              COMPLETE mode (after the re-run chain scripts/rr_pi0_chain.sh):
        -> data/pi0_nominal/campaign3b_valid/ (+ valid_set.json, build_info.json), results/gpu0_rerun/g0f_pi0_valid_sets.json
  python scripts/g0f_pi0_build_valid.py --partial    PARTIAL test on the running re-run: writes ONLY under
        scratch/g0f/data/pi0_nominal/ (every file labelled "PARTIAL: n of N"), never into data/ or results/

campaign3b_valid, for every key of the campaign-3b plan (1,500):
  * last campaign-3b record on GPU 1 and without error       -> that episode (source_dir campaign3b, rerun_of_gpu0 false)
  * GPU-0 key (1,073 + the error key whose GPU-0 re-run is campaign3b_rerun_b1) with a GPU-1 re-run in
    campaign3b_gpu1 or campaign3b_gpu1_rerun_b* that PASSES the check of scripts/rr_pi0_check.py (same check_one:
    scene identical with difference exactly 0, settings and noise seed equal, gpu 1, no error)
                                                              -> the re-run (rerun_of_gpu0 true, orig_gpu0_* fields)
  * otherwise -> missing; a GPU-0 episode is NEVER used (every link target is also checked against the GPU-0 index
    scratch/g0b/index/gpu0_episode_files.txt)
COMPLETE mode refuses (exit 3, nothing written into data/) unless every planned key has a valid record, the step's
DONE file exists and the chain's check result results/gpu0_rerun/pi0_scene_check.csv exists and agrees key by key
with the read-only recomputation (scripts/g0f_pi0_check_ro.py, same code). The set is built in campaign3b_valid.tmp
(hidden by the overlay) and renamed at the end; an existing campaign3b_valid is only replaced with --replace (moved to
campaign3b_valid.old, also hidden).

Diagnosis / validation sets: scripts/g0b_valid.py DATA_MAP already maps _diag_fp32 / _diag_replan10 / _diag_replan50 /
_validate / _validate_rerun to their *_gpu1 directories (the re-run IS the set: every original key was GPU 0), so no
valid directory is built for them when the *_gpu1 directory is usable as it is: every record gpu '1' (otherwise the
overlay's R2 rule refuses the whole file), no error record, one record per key, every key of keys.txt with a passing
check inside that directory. If a target is NOT usable as it is (crash records, duplicates, a crash re-run batch
<target>_rerun_b*), a merged set data/pi0_nominal/<source>_valid is built from the passing re-runs and the DATA_MAP edit
that the overlay then needs is printed (not applied: shared script).
"""
import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402
import g0f_pi0_check_ro as RO  # noqa: E402

RUN = CK.RUN
P0 = RO.P0
SCRATCH = RUN / "scratch/g0f"
GPU0_INDEX = RUN / "scratch/g0b/index/gpu0_episode_files.txt"
CHAIN_CHECK = RUN / "results/gpu0_rerun/pi0_scene_check.csv"
OTHER = ["_diag_fp32_gpu1", "_diag_replan10_gpu1", "_diag_replan50_gpu1", "_validate_gpu1", "_validate_rerun_gpu1"]


def jl(p):
    out = []
    if Path(p).exists():
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                out.append({"_unparsable": line[:80]})
    return out


def gpu0_files():
    return set(GPU0_INDEX.read_text().split()) if GPU0_INDEX.exists() else set()


def passing(df):
    if not len(df):
        return df
    return df[df.passed.astype(bool)].drop_duplicates("key").set_index("key")


def compare_with_chain(target, df):
    """rows of the chain's results/gpu0_rerun/pi0_scene_check.csv for target vs the recomputation: list of problems."""
    if not CHAIN_CHECK.exists():
        return [f"{CHAIN_CHECK.relative_to(RUN)} missing (rr_pi0_check.py has not run: end of the chain)"]
    ch = pd.read_csv(CHAIN_CHECK)
    ch = ch[ch.target == target]
    a = {k: r.source_dir for k, r in passing(ch).iterrows()} if len(ch) else {}
    b = {k: r.source_dir for k, r in passing(df).iterrows()} if len(df) else {}
    probs = []
    if set(a) != set(b):
        probs.append(f"{target}: passing keys differ between chain check ({len(a)}) and recomputation ({len(b)})")
    diff = [k for k in set(a) & set(b) if a[k] != b[k]]
    if diff:
        probs.append(f"{target}: {len(diff)} keys pass in different re-run directories")
    return probs


def link(valid, sd, rec, bad_files):
    tgt = valid / rec["file"]
    src = sd / rec["file"]
    rp = os.path.realpath(src)
    assert rp not in bad_files, f"GPU-0 episode file would be linked: {rp}"
    assert os.path.exists(rp), f"episode file missing: {rp}"
    tgt.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(os.path.relpath(src, tgt.parent), tgt)


def write_set(out, plan_src, meta_src, records, missing, info, partial_label):
    """records: list of (rec, source_dir Path, extra dict). Writes the campaign-directory format."""
    for f in ["plan.jsonl", "units.jsonl"]:
        if (plan_src / f).exists():
            shutil.copy(plan_src / f, out / f)
    meta = json.load(open(meta_src / "meta.json"))
    meta["valid_set"] = ("[exp-G0F] merged valid set: GPU-1 originals + GPU-1 re-runs (same key / noise seed / reset path, "
                         "scene verified identical by the rr_pi0_check.py check) of the GPU-0 keys; GPU-0 episodes are "
                         "never included; built by scripts/g0f_pi0_build_valid.py"
                         + (f"; {partial_label}" if partial_label else ""))
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    bad = gpu0_files()
    lines = []
    for rec, sd, extra in records:
        assert str(rec.get("gpu")) == "1" and not rec.get("error"), (rec.get("key"), rec.get("gpu"), rec.get("error"))
        link(out, sd, rec, bad)
        lines.append(json.dumps(dict(rec, source_dir=str(sd.relative_to(RUN)), file_in_source=rec["file"], **extra)))
    keys = [json.loads(x)["key"] for x in lines]
    assert len(keys) == len(set(keys)), "duplicate key in a valid set"
    (out / "episodes.jsonl").write_text("".join(x + "\n" for x in lines))
    (out / "missing_keys.txt").write_text("".join(k + "\n" for k in missing))
    (out / "build_info.json").write_text(json.dumps(info, indent=1))
    vs = dict(campaign=info["campaign"], built=info["built"], builder="scripts/g0f_pi0_build_valid.py",
              planned=info["planned"], present=info["included"], from_original_gpu1=info.get("gpu1_originals", 0),
              from_rerun_gpu1=info["gpu1_reruns_of_gpu0_keys"], missing=len(missing), missing_keys=missing,
              complete=not missing, rerun_complete_file=info.get("rerun_done_file", False),
              rule="original GPU-1 episodes + GPU-1 re-runs of GPU-0 keys with identical scene; no GPU-0 episode")
    if partial_label:
        vs["label"] = partial_label
        (out / "PARTIAL.txt").write_text(partial_label + " -- test build on the running re-run, not a result\n")
    (out / "valid_set.json").write_text(json.dumps(vs, indent=1))


def build_c3b(df, root, partial):
    plan = [json.loads(l) for l in open(P0 / "campaign3b/plan.jsonl") if l.strip()]
    c3 = CK.records(P0 / "campaign3b")
    _, orig = RO.originals("campaign3b_gpu1")
    use = passing(df)
    recs, missing, n_o, n_r = [], [], 0, 0
    cache = {}
    for x in plan:
        k = x["key"]
        r3 = c3[k]
        if str(r3.get("gpu")) == "1" and not r3.get("error"):
            recs.append((r3, P0 / "campaign3b", dict(rerun_of_gpu0=False)))
            n_o += 1
        elif k in use.index:
            sd = RUN / use.loc[k, "source_dir"]
            if sd not in cache:
                cache[sd] = CK.records(sd)
            rec = cache[sd][k]
            o = orig[k]
            recs.append((rec, sd, dict(rerun_of_gpu0=True, orig_gpu0_success=o.get("success"),
                                       orig_gpu0_source=Path(o.get("_dir", P0 / "campaign3b")).name,
                                       orig_campaign3b_error=bool(r3.get("error")))))
            n_r += 1
        else:
            missing.append(k)
    n = len(plan)
    label = "" if not missing else f"PARTIAL: {len(recs)} of {n} keys ({n_r} of {len(df.key.unique()) if len(df) else 0} GPU-0 keys re-run and checked)"
    info = dict(campaign="campaign3b", built=time.strftime("%Y-%m-%d %H:%M:%S"), planned=n, included=len(recs),
                gpu1_originals=n_o, gpu1_reruns_of_gpu0_keys=n_r, missing=len(missing),
                gpu0_keys=int(df.key.nunique()) if len(df) else 0, complete=not missing,
                rerun_done_file=(P0 / "campaign3b_gpu1/DONE").exists(), label=label or "COMPLETE",
                rerun_dirs=sorted({str(Path(r[1]).relative_to(RUN)) for r in recs}))
    if missing and not partial:
        print(json.dumps(info, indent=1))
        print(f"REFUSED: {len(missing)} of {n} planned keys have no valid record; nothing written into data/")
        return info, False
    out = root / ("campaign3b_valid" if partial else "campaign3b_valid.tmp")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    write_set(out, P0 / "campaign3b", P0 / "campaign3b", recs, missing, info, label)
    print(json.dumps(info, indent=1))
    return info, True


def other_target(t, df, root, partial):
    """usable as it is? else build <source>_valid. Returns a dict for the report."""
    d = P0 / t
    keys = [l.strip() for l in open(d / "keys.txt") if l.strip()]
    recs = jl(d / "episodes.jsonl")
    bad_gpu = [r.get("key") for r in recs if str(r.get("gpu")) != "1"]
    err = [r.get("key") for r in recs if r.get("error")]
    seen = [r.get("key") for r in recs]
    dup = sorted({k for k in seen if seen.count(k) > 1})
    use = passing(df)
    in_self = [k for k in keys if k in use.index and Path(use.loc[k, "source_dir"]).name == t]
    batches = sorted(x.name for x in P0.glob(t + "_rerun_b*"))
    rep = dict(target=t, source=RO.SRC[t], keys=len(keys), records=len(recs), records_not_gpu1=len(bad_gpu),
               error_records=len(err), duplicate_keys=len(dup), passing_in_this_dir=len(in_self),
               passing_total=int(len(use)), crash_rerun_batches=batches, done_file=(d / "DONE").exists())
    usable = not bad_gpu and not err and not dup and len(in_self) == len(keys) and not batches
    rep["usable_as_is"] = usable
    if usable or not len(use):
        rep["valid_dir"] = f"data/pi0_nominal/{t} (DATA_MAP of g0b_valid.py)" if usable else None
        if not usable:
            rep["label"] = f"PARTIAL: 0 of {len(keys)}" if partial else "INCOMPLETE"
        return rep
    # merged set from the passing re-runs (first passing per key)
    name = RO.SRC[t] + "_valid"
    cache, rr, missing = {}, [], []
    _, orig = RO.originals(t)
    for k in keys:
        if k not in use.index:
            missing.append(k)
            continue
        sd = RUN / use.loc[k, "source_dir"]
        if sd not in cache:
            cache[sd] = CK.records(sd)
        rr.append((cache[sd][k], sd, dict(rerun_of_gpu0=True, orig_gpu0_success=orig[k].get("success"))))
    label = "" if not missing else f"PARTIAL: {len(rr)} of {len(keys)} keys"
    info = dict(campaign=name, built=time.strftime("%Y-%m-%d %H:%M:%S"), planned=len(keys), included=len(rr),
                gpu1_originals=0, gpu1_reruns_of_gpu0_keys=len(rr), missing=len(missing), complete=not missing,
                rerun_done_file=rep["done_file"], label=label or "COMPLETE")
    rep.update(merged_set=name, merged_info=info,
               data_map_edit=f'g0b_valid.py DATA_MAP: "pi0_nominal/{RO.SRC[t]}": "pi0_nominal/{name}",   (was {t})')
    if missing and not partial:
        rep["refused"] = f"{len(missing)} keys without a passing re-run: merged set not written"
        return rep
    out = root / (name if partial else name + ".tmp")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    write_set(out, d, d, rr, missing, info, label)
    if not partial:
        if (root / name).exists():
            if (root / (name + ".old")).exists():
                shutil.rmtree(root / (name + ".old"))
            os.replace(root / name, root / (name + ".old"))
        os.replace(out, root / name)
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--partial", action="store_true", help="test build under scratch/g0f/data/pi0_nominal only")
    ap.add_argument("--replace", action="store_true", help="complete mode: replace an existing campaign3b_valid")
    a = ap.parse_args()
    root = (SCRATCH / "data/pi0_nominal") if a.partial else P0
    root.mkdir(parents=True, exist_ok=True)
    probs = []
    checks = {}
    for t in ["campaign3b_gpu1"] + OTHER:
        df, s = RO.check_target(t)
        checks[t] = (df, s)
        print(json.dumps(s))
        if not a.partial:
            if not (P0 / t / "DONE").exists():
                probs.append(f"{t}/DONE missing")
            probs += compare_with_chain(t, df)
    if probs and not a.partial:
        print("REFUSED (complete mode):\n  " + "\n  ".join(probs))
        sys.exit(3)
    df3 = checks["campaign3b_gpu1"][0]
    info, ok = build_c3b(df3, root, a.partial)
    if not a.partial:
        if not ok:
            sys.exit(3)
        fin = P0 / "campaign3b_valid"
        if fin.exists():
            if not a.replace:
                shutil.rmtree(P0 / "campaign3b_valid.tmp")
                print("REFUSED: data/pi0_nominal/campaign3b_valid exists (use --replace)")
                sys.exit(3)
            old = P0 / "campaign3b_valid.old"
            if old.exists():
                shutil.rmtree(old)
            os.replace(fin, old)
        os.replace(P0 / "campaign3b_valid.tmp", fin)
    others = [other_target(t, checks[t][0], root, a.partial) for t in OTHER]
    for r in others:
        print(json.dumps(r))
    rep = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), mode="partial" if a.partial else "complete",
               campaign3b_valid=info, other_sets=others,
               check_summaries={t: s for t, (_, s) in checks.items()},
               label=info["label"] if a.partial else "COMPLETE")
    dest = (SCRATCH / "g0f_pi0_valid_sets_PARTIAL.json") if a.partial else (RUN / "results/gpu0_rerun/g0f_pi0_valid_sets.json")
    dest.write_text(json.dumps(rep, indent=1, default=str))
    print(f"report -> {dest.relative_to(RUN)}")
    if not a.partial and not all(r.get("usable_as_is") or (r.get("merged_info", {}).get("complete") and "refused" not in r)
                                 for r in others):
        print("NOTE: at least one diagnosis / validation set is not usable as it is and has no complete merged set")
        sys.exit(4)


if __name__ == "__main__":
    main()
