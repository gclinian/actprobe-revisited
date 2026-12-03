"""[exp-an] Stage 1: build a feature set in the official ActProbe format.

Usage:
  python scripts/wm_an_features.py pi0_released | smolvla_lw | smolvla_lw_env6 | pi05_lw | pi05_lw_env6
  python scripts/wm_an_features.py c3_smoke_A | c3_smoke_B          (known harness dirs; builds <tag>_env7,
                                                                     <tag>_raw10, <tag>_env6)
  python scripts/wm_an_features.py --src DIR --tag NAME [--space env7|raw10|env6|all]   (any harness output dir;
                                                                     writes NAME_env7 / NAME_raw10 / NAME_env6)
  python scripts/wm_an_features.py --verify-monitor MON_DIR PLAIN_DIR   (executed-only sub-stream of a
                                                                     monitoring run vs the plain run, same keys)
PRIMARY feature space = env7 (all 7 env-space dimensions, the paper's definition); raw10 / env6 are sensitivity
sets (JOURNAL 2026-11-20 15:10, feature-space rule).
Out:   $RUN/data/an/features/<tag>/{metrics_logs/task_<i>.jsonl, meta.json, task_embeddings.npy, task_instructions.json}
       results/an/<tag>/features_check.json (counts, checks)
Completeness: the server-A sets (smolvla_lw, pi05_lw) are labelled complete (meta.json "complete": true) only if
every libero_10 key of the campaign plan(s) is present (3,000 / 1,500). wm_an_run.py refuses incomplete sets.
Harness sets: completeness unknown (null) -- the harness writes no plan file.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an import sources  # noqa: E402
from wm_an.convert import write_feature_set  # noqa: E402
from wm_an.dataset import load_cohort  # noqa: E402

import numpy as np  # noqa: E402


def finish(tag, eps, meta, t0, extra=None):
    meta = write_feature_set(tag, eps, meta)
    cohort = load_cohort(tag)
    check = dict(tag=tag, n_episodes=meta["n_episodes"], n_fail=meta["n_fail"], success_rate=meta["success_rate"],
                 H=meta["H"], s=meta["s"], overlap=meta["overlap"], tce_defined=meta["tce_defined"],
                 complete=meta["complete"], built=time.strftime("%Y-%m-%d %H:%M %Z"), seconds=time.time() - t0,
                 loaded_via_official_loader=len(cohort), counts=meta.get("counts"))
    if extra:
        check.update(extra)
    C.dump(C.RES / tag / "features_check.json", check)
    print({k: v for k, v in check.items() if k not in ("verify",)})
    if "verify" in check:
        v = check["verify"]
        print("verify:", {k: v[k] for k in v if k != "episodes"})
    if meta["complete"] is False:
        print(f"WARNING: {tag} is INCOMPLETE ({C.status_label(meta)}); meta.json complete=false; wm_an_run.py / "
              "wm_an_signals.py refuse it without --allow-incomplete (the campaign script passes it and labels "
              "every table 'partial'). Re-run this command when the set is complete.")
    if not meta["tce_defined"]:
        print(f"NOTE: {tag}: s = H = {meta['H']} -> overlap 0, TCE undefined (official chunk_mse = 0.0 at every call).")
    return check


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag", nargs="?")
    ap.add_argument("--tag", dest="tag_opt", help="name stem for --src (same as the positional tag)")
    ap.add_argument("--src", help="harness output dir (episodes.jsonl + episodes/<key>.npz)")
    ap.add_argument("--space", choices=["env7", "raw10", "env6", "all"], default="all")
    ap.add_argument("--verify-monitor", nargs=2, metavar=("MON_DIR", "PLAIN_DIR"))
    ap.add_argument("--variant", choices=["ov8"], help="overlap-restricted sensitivity set (env7 only): tag <name>_ov8")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    assert a.workers <= 8
    if a.tag_opt:
        assert a.tag is None or a.tag == a.tag_opt
        a.tag = a.tag_opt
    t0 = time.time()
    if a.verify_monitor:
        v = sources.verify_monitor(*a.verify_monitor)
        ok = all(x["chunk_env_identical"] and x["chunk_unnorm_identical"] and x["chunk_raw_identical"]
                 and x["call_t_equal"] and x["actions_identical"] for x in v)
        C.dump(C.RES / "c3_verify_monitor.json", dict(mon=a.verify_monitor[0], plain=a.verify_monitor[1],
                                                       all_identical=ok, episodes=v,
                                                       checked=time.strftime("%Y-%m-%d %H:%M %Z")))
        for x in v:
            print(x)
        print("ALL IDENTICAL" if ok else "MISMATCH")
        return
    if a.tag in sources.BUILDERS and not a.src:
        if a.tag in sources.LW_TAGS:
            eps, meta = sources.lw_campaign(a.tag, workers=a.workers)
            v = sources.verify_lw(a.tag, eps, n=20)
            extra = dict(verify=dict(n=len(v), tce_maxabs=max(x["tce_maxabs"] for x in v),
                                     acm_maxabs=max(x["acm_maxabs"] for x in v), episodes=v))
        else:
            eps, meta = sources.BUILDERS[a.tag]()
            extra = {}
        check = finish(a.tag, eps, meta, t0, extra)
        if a.tag == "pi0_released":
            # the copy must load through the official loader to exactly the released arrays
            mine = load_cohort(a.tag)
            sys.path[:0] = [str(C.OFFICIAL_CODE), str(C.REPO)]
            from lib import data as D
            ref = D.load_metrics_logs()
            n = 0
            for t, items in ref.items():
                for r, m in zip(items, [e for e in mine if e["task_id"] == t]):
                    assert np.array_equal(r["raw"][:, D.PAPER_FEAT_IDX], m["raw"]) and r["label"] == m["label"]
                    n += 1
            assert n == len(mine) == 500
            check["identical_to_release_via_official_loader"] = n
            C.dump(C.RES / a.tag / "features_check.json", check)
        return
    src = a.src or sources.HARNESS.get(a.tag)
    assert src, f"unknown tag {a.tag!r}; use --src DIR --tag NAME"
    stem = a.tag
    if a.variant:
        spaces = ["env7"]
    else:
        spaces = ["env7", "raw10", "env6"] if a.space == "all" else [a.space]
    for space in spaces:
        t1 = time.time()
        try:
            eps, meta = sources.episodes_from_harness(src, space=space, workers=a.workers, variant=a.variant)
        except sources.SkipSpace as ex:
            print(f"NOTE: {stem}_{space} skipped: {ex}")
            continue
        v = sources.verify_harness(src, eps, space, meta["s"], a.variant)
        extra = dict(verify=dict(against=v[0]["against"], n=len(v),
                                 series_maxabs=max(x["series_maxabs"] for x in v),
                                 acm_maxdiff=max(x.get("acm_mean_diff", x.get("acm_maxabs", 0.0)) for x in v),
                                 episodes=v))
        finish(f"{stem}_{a.variant}" if a.variant else f"{stem}_{space}", eps, meta, t1, extra)


if __name__ == "__main__":
    main()
