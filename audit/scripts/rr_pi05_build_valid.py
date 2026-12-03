"""[exp-G0P] R4 item 4: merged valid set of pi0.5 campaign 6 = GPU-1 episodes only. CPU, re-runnable, partial-safe.

  python scripts/rr_pi05_build_valid.py        -> data/pi05_nominal/campaign6_valid/

For every key of the campaign-6 plan:
  * last campaign-6 record on GPU 1 and without error  -> that episode (source_dir campaign6, rerun_of_gpu0 false)
  * GPU-0 key with a GPU-1 re-run that PASSES scripts/rr_pi05_check.py (scene identical, settings and noise seed
    equal)                                              -> the re-run (source_dir = its directory, rerun_of_gpu0 true)
  * otherwise                                           -> left out (missing_keys.txt); a GPU-0 episode is NEVER used
Campaign-directory format: plan.jsonl / units.jsonl (= campaign 6), meta.json (campaign-6 meta + 'valid_set' note),
episodes.jsonl (one record per included key, the source record + source_dir, file_in_source, rerun_of_gpu0,
orig_gpu0_success for re-runs), episode files as relative symlinks under episodes/libero_10/. Rebuilt from scratch on
every call (only this directory is written). Also writes build_info.json.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402

RUN = CK.RUN
VALID = CK.D5 / "campaign6_valid"


def main():
    keys0, c6, plan, df = CK.run_checks()
    use = df[df.passed].drop_duplicates("key").set_index("key")
    if VALID.exists():
        for f in ["episodes.jsonl", "missing_keys.txt", "build_info.json"]:
            (VALID / f).unlink(missing_ok=True)
        if (VALID / "episodes").exists():
            shutil.rmtree(VALID / "episodes")
    (VALID / "episodes/libero_10").mkdir(parents=True, exist_ok=True)
    for f in ["plan.jsonl", "units.jsonl"]:
        shutil.copy(CK.C6 / f, VALID / f)
    meta = json.load(open(CK.C6 / "meta.json"))
    meta["valid_set"] = ("[exp-G0P] merged valid set: campaign-6 GPU-1 episodes + GPU-1 re-runs (same key / noise seed / "
                         "reset path, scene verified identical) of the GPU-0 keys; GPU-0 episodes are never included "
                         "(GPU 0 broken, DECISIONS.md 2026-11-19); built by scripts/rr_pi05_build_valid.py")
    json.dump(meta, open(VALID / "meta.json", "w"), indent=1)
    out, missing, n_orig, n_rr = [], [], 0, 0
    srcrec = {}
    for x in plan:
        k = x["key"]
        r6 = c6[k]
        if r6.get("gpu") == "1" and not r6.get("error"):
            rec, sd, rr = r6, CK.C6, False
            n_orig += 1
        elif k in use.index:
            sd = RUN / use.loc[k, "source_dir"]
            if sd not in srcrec:
                srcrec[sd] = CK.records(sd)
            rec, rr = srcrec[sd][k], True
            assert rec.get("gpu") == "1" and not rec.get("error")
            n_rr += 1
        else:
            missing.append(k)
            continue
        assert str(rec.get("gpu")) == "1"
        tgt = VALID / rec["file"]
        os.symlink(os.path.relpath(sd / rec["file"], tgt.parent), tgt)
        new = dict(rec, source_dir=str(sd.relative_to(RUN)), file_in_source=rec["file"], rerun_of_gpu0=rr)
        if rr:
            new["orig_gpu0_success"] = r6.get("success")
            new["orig_gpu0_error"] = bool(r6.get("error"))
        out.append(new)
    (VALID / "episodes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
    (VALID / "missing_keys.txt").write_text("".join(k + "\n" for k in missing))
    info = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), planned=len(plan), included=len(out), gpu1_originals=n_orig,
                gpu1_reruns_of_gpu0_keys=n_rr, missing=len(missing), gpu0_keys=len(keys0),
                complete=len(missing) == 0)
    (VALID / "build_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
