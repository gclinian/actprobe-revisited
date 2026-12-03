"""[exp-an] Unselected good-GPU pi0.5 LIBERO-10 set of the earlier run: one GPU-1 rollout per campaign-6 key (1,500).

Usage:
  python scripts/wm_an_build_pi05_full.py build     -> data/an/pi05_full/{list.jsonl, list_summary.json[, checkfail.txt]}
  python scripts/wm_an_build_pi05_full.py status    -> exit 0 iff the re-run is finished (waiter condition, see below)

READ-ONLY on ~/agent-runs/2026-11-17-actprobe. Selection = the earlier run's own valid-set rule
(scripts/rr_pi05_build_valid.py there), evaluated with its own check code (scripts/rr_pi05_check.py, imported, its
run_checks() only; nothing is written there):
  * key whose LAST campaign-6 record has gpu == "1" and no error -> that episode (source "original");
  * otherwise (a GPU-0 key) the first GPU-1 re-run that PASSES rr_pi05_check.check_one, candidates in its order of
    precedence: campaign6_gpucheck, campaign6_rerun_b1 (source "linked"), campaign6_gpu1, campaign6_gpu1_rerun_b*
    (source "rerun"). check_one passes iff: record gpu == "1" and no error; every SETTINGS field of the episode meta
    equals the original's (policy, repo, replan, samples, row layout, mode, dtype, camera, chunk size, inference steps,
    max steps, settle steps, NOISE SEED, RESET SEED, reset_seed_from_seed, reset index, task, task_id, init, seed,
    instruction, goal, bddl, init file); scene identical to the original episode file (sim state after reset without
    time, after set_init_state, after settling, fixture names / positions / orientations, model body names / positions
    / orientations, model XML without content_type, first proprio state) -- difference exactly 0; package versions
    equal. For the one key whose original is an error record the reference is the seed-0 episode of the same cell
    (noise seed then checked against crc32(seed|init|task)).
  Additional checks of this builder (all read-only): every selected record has gpu == "1" (taken from the record,
  never from the npz), error empty, success not None and success == env_success, key / task / task_id / seed / init
  equal to the campaign-6 plan, episode file present with size == file_bytes, one record per key, no key with
  gpu == "0" selected. Any failure -> checkfail.txt and the list is marked not usable.
The adapter (wm_an.sources, tags pi05_full / pi05_full_env6) reads list.jsonl.
Waiter condition (`status`): every key of campaign6_gpu1/keys_to_run.txt has a last record in campaign6_gpu1 (or a
campaign6_gpu1_rerun_b* directory) that parses, has error empty and success not None, and whose episode file exists
with size == file_bytes (a trailing partial line is ignored).
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402

D5 = C.EARLIER / "data/pi05_nominal"
OUT = C.DATA_AN / "pi05_full"


def earlier_check_module():
    sys.dont_write_bytecode = True          # never write __pycache__ into the read-only earlier run
    if str(C.EARLIER / "scripts") not in sys.path:
        sys.path.insert(0, str(C.EARLIER / "scripts"))
    import rr_pi05_check as CK              # its run_checks() only reads
    return CK


def last_records(d):
    last = {}
    p = Path(d) / "episodes.jsonl"
    if p.exists():
        with open(p) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue                 # trailing partial line
                last[r["key"]] = r
    return last


def status():
    todo = [k.strip() for k in open(D5 / "campaign6_gpu1/keys_to_run.txt") if k.strip()]
    dirs = [D5 / "campaign6_gpu1"] + sorted(D5.glob("campaign6_gpu1_rerun_b*"))
    recs = [(d, last_records(d)) for d in dirs]
    done, bad_size = 0, []
    for k in todo:
        ok = False
        for d, R in recs:
            r = R.get(k)
            if r and r.get("error") is None and r.get("success") is not None:
                f = d / r["file"]
                if f.exists() and f.stat().st_size == int(r.get("file_bytes", -1)):
                    ok = True
                    break
                bad_size.append(k)
        done += ok
    print(f"{time.strftime('%Y-%m-%d %H:%M %Z')} re-run status: {done} of {len(todo)} keys complete"
          + (f" ({len(bad_size)} with file size not yet matching)" if bad_size else ""), flush=True)
    return done == len(todo)


def build():
    CK = earlier_check_module()
    keys0, c6, plan, df = CK.run_checks()
    passed = df[df.passed].drop_duplicates("key").set_index("key")
    out, fail, missing = [], [], []
    for x in plan:
        k = x["key"]
        r6 = c6[k]
        if r6.get("gpu") == "1" and not r6.get("error"):
            rec, sd, src = r6, D5 / "campaign6", "original"
        elif k in passed.index:
            sd = C.EARLIER / passed.loc[k, "source_dir"]
            rec = CK.records(sd)[k]
            src = "linked" if passed.loc[k, "kind"] == "linked" else "rerun"
        else:
            missing.append(k)
            continue
        f = sd / rec["file"]
        probs = []
        if str(rec.get("gpu")) != "1":
            probs.append(f"gpu {rec.get('gpu')!r}")
        if rec.get("error"):
            probs.append("error record")
        if rec.get("success") is None or bool(rec.get("success")) != bool(rec.get("env_success")):
            probs.append(f"success {rec.get('success')} != env_success {rec.get('env_success')}")
        for fld in ["key", "task", "task_id", "seed", "init"]:
            if rec.get(fld) != x.get(fld):
                probs.append(f"{fld} {rec.get(fld)!r} != plan {x.get(fld)!r}")
        if not f.exists():
            probs.append("episode file missing")
        elif f.stat().st_size != int(rec.get("file_bytes", -1)):
            probs.append(f"file size {f.stat().st_size} != file_bytes {rec.get('file_bytes')}")
        if probs:
            fail.append(f"{k}\t{src}\t{sd.name}\t" + "; ".join(probs))
        out.append(dict(rec, _source=src, _source_dir=str(sd), _valid_dir=str(sd),
                        source_dir=str(sd.relative_to(C.EARLIER)), file_in_source=rec["file"]))
    keys = [r["key"] for r in out]
    assert len(keys) == len(set(keys)), "duplicate key"
    failed_reruns = df[(~df.passed) & (df.kind != "missing")]
    failed_keys_without_pass = sorted(set(failed_reruns.key) - set(passed.index))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "list.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
    from collections import Counter
    summ = dict(built=time.strftime("%Y-%m-%d %H:%M %Z"), planned=len(plan), selected=len(out), missing=len(missing),
                complete=len(missing) == 0 and not fail and not failed_keys_without_pass,
                by_source=dict(Counter(r["_source"] for r in out)),
                by_source_dir=dict(Counter(r["source_dir"] for r in out)),
                by_task_id=dict(sorted(Counter(int(r["task_id"]) for r in out).items())),
                by_seed=dict(sorted(Counter(int(r["seed"]) for r in out).items())),
                by_gpu=dict(Counter(str(r["gpu"]) for r in out)), n_fail=sum(not r["success"] for r in out),
                n_check_failures=len(fail), keys_with_only_failing_reruns=failed_keys_without_pass,
                gpu0_keys=len(keys0), earlier_check_rows_failed=int(((~df.passed) & (df.kind != "missing")).sum()))
    C.dump(OUT / "list_summary.json", summ)
    cf = OUT / "checkfail.txt"
    if fail or failed_keys_without_pass:
        cf.write_text("".join(x + "\n" for x in fail) + "".join(f"{k}\tno passing re-run (earlier-run check failed)\n"
                                                                for k in failed_keys_without_pass))
    elif cf.exists():
        cf.unlink()
    print(json.dumps({k: v for k, v in summ.items() if k != "keys_with_only_failing_reruns"}, indent=1))
    return summ


if __name__ == "__main__":
    if sys.argv[1] == "status":
        sys.exit(0 if status() else 1)
    s = build()
    sys.exit(0 if s["complete"] else (2 if s["n_check_failures"] or s["keys_with_only_failing_reruns"] else 1))
