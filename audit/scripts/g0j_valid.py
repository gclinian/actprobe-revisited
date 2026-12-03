"""[exp-G0J] Valid result trees: results/gpu0_rerun/valid/<group>/ mirrors the original result tree of the group, with
every job directory a symlink -- to the GPU-1 re-run if the original ran on GPU 0 (or an unknown device), else to the
original (GPU 1 / CPU). Inputs that are not jobs and have no GPU-0 ancestry (folds, CPU baselines on released data,
alignment files, datasets) are symlinked to the originals; downstream analysis outputs computed from GPU-0 scores
(summaries, metrics, bootstrap, alarms, derived detectors) are left OUT, so that re-running an analysis with the root
switched writes fresh files here. A job whose re-run is not complete yet is listed in MISSING.txt and is NOT linked:
its place holds a directory containing only the empty marker file GPU0_ORIGINAL_NOT_VALID (researcher's rule
"no stand-in data", 2026-11-20), so no GPU-0 score can ever be loaded from a valid tree.
Root switch for the analysis scripts: AP_CV_ROOT (cv_lib / cv_common / rl_common), AP_HS_ROOT (hs_common),
AP_RL_ROOT (rl_common). CAUTION: a script that writes INTO a per-job directory writes through the symlink into the
original; the analysis scripts named above only write at the tree root.
Usage: python scripts/g0j_valid.py J2 [J1 ...]
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
V = RUN / "results/gpu0_rerun/valid"
JOBS = RUN / "results/gpu0_rerun/jobs"
# group -> (original root, re-run root, names excluded at any level (downstream of GPU-0 scores))
SPEC = {
    "J2": ("results/audit_CV", "J2", {"alarms_agg.csv", "alarms_fold.csv", "alarms.md", "alarms_sweep.csv",
                                     "alarms_task.csv", "bootstrap.csv", "bootstrap.md", "metrics_long.csv",
                                     "metrics_summary.csv", "sanity.json", "sanity.md", "summary.md"}),
    "J1": ("results/audit_P", "J1", {"bootstrap.csv", "bootstrap.md", "metrics_long.csv", "pair_fractions.csv",
                                    "sanity_gate.csv", "snap_log.csv", "summary.md", "unseen_overlap.md"}),
    "J5": ("results/audit_HS", "J5", {"bootstrap.csv", "metrics_long.csv", "metrics_summary.csv", "sanity.json",
                                     "summary.md"}),
    "J6": ("results/runlevel", "J6", {"acct_q7.csv", "alarms_agg.csv", "alarms_fold.csv", "alarms_task.csv",
                                     "bootstrap.csv", "derived", "feature_attribution.csv", "metrics_check_vs_C.txt",
                                     "metrics_long.csv", "metrics_summary.csv", "smoke", "smoke_derived", "summary.md"}),
    "J4": ("results/expB", "J4", {"probe_scores_long.csv", "probe_scores.md", "train_summary.json"}
           | {f"scores_{p}_{v}.npz" for p in ["T1-seen", "T1-unseen", "T2-generic"]
              for v in ["feat_only", "full", "lang_only", "lang_time", "no_lang", "time_only"]}),
}


def jobs_of(g):
    js = []
    for name in ([g] if g != "J4" else ["J4", "J4train"]):
        p = RUN / "logs/gpu0_rerun" / name / "jobs.jsonl"
        js += [json.loads(l) for l in open(p)]
    return js


def link(dst, src):
    dst.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(os.path.relpath(src, dst.parent), dst)


def build(g):
    # v3 (2026-11-20, lead): built into a fresh hidden directory next to it, then valid/<g> (a symlink) is swapped
    # atomically, so a reader never sees a half-built tree. A GPU-0 run whose re-run is not finished yet is NOT linked:
    # an otherwise empty directory with the marker file GPU0_ORIGINAL_NOT_VALID stands in its place (listed in
    # MISSING.txt; J2: counted per benchmark in STATUS.json). Use a benchmark only if "complete" is true.
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = V / f".{g}_{stamp}_{os.getpid()}"
    out.mkdir(parents=True)
    missing, n_rerun, n_orig = [], 0, 0
    placeholder = []
    if g == "J3":
        rerun = {j["orig"]: j for j in jobs_of(g)}
        for d in sorted((RUN / "results").glob("table1_*")):
            if not d.is_dir() or d.name.startswith("table1_repro"):
                continue
            if any(o.startswith(f"results/{d.name}/") for o in rerun):
                (out / d.name).mkdir()
                for sub in sorted(d.iterdir()):
                    j = rerun.get(f"results/{d.name}/{sub.name}")
                    if j is None:
                        link(out / d.name / sub.name, sub); n_orig += 1
                    elif (RUN / j["done"]).exists():
                        link(out / d.name / sub.name, RUN / j["out"]); n_rerun += 1
                    else:
                        missing.append(j["id"])
                        (out / d.name / sub.name).mkdir(parents=True, exist_ok=True)
                        (out / d.name / sub.name / "GPU0_ORIGINAL_NOT_VALID").touch()
                        placeholder.append(j["id"])
            else:
                link(out / d.name, d); n_orig += 1
    else:
        orig_root, rr, excl = SPEC[g]
        orig_root = RUN / orig_root
        rerun = {}
        for j in jobs_of(g):
            if g == "J4" and j["id"].startswith("expB_train_w"):
                continue
            if g == "J4" and j["id"] == "expB_embed":
                j = dict(j, out=j["done"])     # the link target is the pickle itself
            rerun[os.path.relpath(RUN / j["orig"], orig_root)] = j
        if g == "J4":   # the 90 trainings: every fold dir from the re-run (all four workers re-ran)
            tr = [j for j in jobs_of(g) if j["id"].startswith("expB_train_w")]
            all_done = all((RUN / j["done"]).exists() for j in tr)
            for d in sorted((orig_root / "train").glob("*/fold*")):
                rel = os.path.relpath(d, orig_root)
                rerun[rel] = dict(id=rel, out=str((JOBS / "J4" / rel).relative_to(RUN)),
                                  done=str((JOBS / "J4" / rel / "summary.json").relative_to(RUN)) if all_done else "__never__")
            rerun["embedding_validation.json"] = dict(id="embedding_validation.json", out=str((JOBS / "J4/embedding_validation.json").relative_to(RUN)),
                                                      done=str((JOBS / "J4/embedding_validation.json").relative_to(RUN)))
        anc = {str(Path(r).parent) for r in rerun}
        anc_all = set()
        for r in rerun:
            p = Path(r)
            while str(p) not in ("", "."):
                p = p.parent
                anc_all.add(str(p))

        def walk(rel):
            src = orig_root / rel if rel else orig_root
            for e in sorted(src.iterdir()):
                r = os.path.relpath(e, orig_root)
                nonlocal n_rerun, n_orig
                if e.name in excl:
                    continue
                if r in rerun:
                    j = rerun[r]
                    if (RUN / j["done"]).exists():
                        link(out / r, RUN / j["out"]); n_rerun += 1
                    else:
                        missing.append(j["id"])
                        (out / r).mkdir(parents=True, exist_ok=True)
                        (out / r / "GPU0_ORIGINAL_NOT_VALID").touch()
                        placeholder.append(j["id"])
                elif e.is_dir() and r in anc_all:
                    (out / r).mkdir(parents=True, exist_ok=True)
                    walk(r)
                else:
                    link(out / r, e); n_orig += 1
        walk("")
    (out / "MISSING.txt").write_text("".join(m + "\n" for m in missing))
    (out / "README.txt").write_text(
        f"[exp-G0J] valid tree of group {g} built {__import__('time').strftime('%F %H:%M')}: {n_rerun} links to GPU-1 "
        f"re-runs, {n_orig} links to originals (GPU 1 / CPU / no GPU-0 ancestry), {len(missing)} re-runs missing "
        f"(MISSING.txt; each is an empty directory with the marker GPU0_ORIGINAL_NOT_VALID - no GPU-0 score is in this "
        f"tree). Downstream summaries are deliberately absent. Built by scripts/g0j_valid.py.\n")
    if g == "J2":
        st = {}
        for b in ["pi0_libero", "pi05_robocasa_multistage", "pi05_robocasa", "openvla_libero", "groot_robocasa"]:
            tot = len(list((RUN / "results/audit_CV/runs" / b).glob("*/*/seed*/result.json")))
            need = [k for k in rerun if k.startswith(f"runs/{b}/")]
            still = [m for m in placeholder if m.startswith(b + "/")]
            st[b] = dict(complete=not still, jobs_total=tot, jobs_valid=tot - len(still), jobs_missing=len(still),
                         gpu0_jobs_rerun_done=len(need) - len(still), gpu0_jobs_to_rerun=len(need))
        (out / "STATUS.json").write_text(json.dumps(dict(
            built=time.strftime("%F %H:%M:%S"), group="J2", tree="results/gpu0_rerun/valid/J2 (root for AP_CV_ROOT)",
            rule="use a benchmark only if complete is true; a run not yet re-run is NOT in the tree: its directory holds "
                 "only the empty marker GPU0_ORIGINAL_NOT_VALID (listed in MISSING.txt); no GPU-0 score is linked",
            benchmarks=st), indent=1) + "\n")
    cur = V / g
    tmp = V / f".{g}_link_{os.getpid()}"
    if tmp.is_symlink() or tmp.exists():
        tmp.unlink()
    os.symlink(out.name, tmp)
    if cur.exists() and not cur.is_symlink():      # first v2 build: the v1 tree was a real directory
        old = V / f".{g}_v1_{stamp}"
        cur.rename(old)
    os.replace(tmp, cur)                            # atomic swap of the symlink
    for d in V.glob(f".{g}_*"):                     # remove superseded builds (keep the current one)
        if d.name != out.name and d.is_dir() and not d.is_symlink():
            shutil.rmtree(d)
    print(f"{g}: {n_rerun} re-run links, {n_orig} original links, {len(missing)} missing"
          + (f" ({len(placeholder)} marker dirs GPU0_ORIGINAL_NOT_VALID)" if placeholder else ""))


for g in sys.argv[1:]:
    build(g)
