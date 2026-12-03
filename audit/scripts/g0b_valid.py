"""[exp-G0B] One switch that makes every analysis pipeline read only GPU-1 inputs, plus the safety assertion.

Mechanism (no existing script is edited for it):
  * OVERLAY ROOT. `python scripts/g0b_valid.py overlay <root> --mode dry|real --stage S-x [--out-results DIR]` builds a
    directory <root> that looks like the run directory to every script:
      scripts/, src/            COPIES of the real ones; the absolute run path inside them is rewritten to <root>, so
                                `RUN = Path(__file__).resolve().parents[1]` and the hard-coded `RUN=<AUDIT_ROOT>` of the
                                pipelines both point at <root>.
      env.sh, env_rollout.sh    wrappers: source the real file, then RUN_DIR=<root>, PYTHONPATH += the g0b hook,
                                AP_VALID=1, CUDA_VISIBLE_DEVICES="" (dry mode; GPU stays forbidden).
      data/                     per campaign a symlink: campaign1 -> campaign1_valid, campaign2 -> campaign2_valid,
                                campaign4 -> campaign4_valid, pi05 campaign6 -> campaign6_valid, pi0 campaign3b ->
                                campaign3b_valid, pi0 diagnosis / validation sets -> their _gpu1 sets; re-run, check
                                and merged directories are hidden (absorbed in the valid sets); campaigns 5, 7, 8 and
                                everything else -> the real directory.
      results/                  unaffected result directories -> symlink to the real one (read-only by the hook);
                                released-data job trees (audit_CV, audit_P, audit_HS, expB, runlevel, table1_*) ->
                                an ASSEMBLED ROOT: a fresh directory whose input entries (runs/, folds/, baselines/,
                                ...) are symlinks into results/gpu0_rerun/valid/J<k>/ and whose analysis outputs are
                                written fresh; every other (affected) result directory -> a FRESH directory under the
                                output root (dry mode: <root>/results/<d>; real mode: the real results/<d>, which the
                                master script has moved aside to results/gpu0_rerun/g0b_superseded/ first).
      logs/                     fresh (dry) or logs/gpu0_rerun/g0b_rebuild_<stage>/overlay_logs (real).
      paper/                    symlinks to the real drafts (read), figures/ fresh.
      models, cache, third_party, env, env_rollout, ...   symlinks to the real ones.
    A pipeline is then run as `bash <root>/scripts/<pipeline>.sh` (helper: scripts/g0b_run.sh).
  * SAFETY ASSERTION (scripts/g0b_site/sitecustomize.py -> install_hook()). With AP_VALID=1 every Python process
    started from the overlay installs an audit hook (sys.addaudithook) that sees every file open of every loader:
      R1  an episode file (npz) recorded with gpu != "1" in any campaign            -> refused
      R2  any episodes.jsonl that contains a record with gpu != "1" (parsed on open) -> refused
      R3  any file under a job directory of results/gpu0_rerun/inventory_jobs.csv that ran on GPU 0 / unknown
          device, all of J4 (tainted embedding) and all of J7 (retrained anyway)  -> refused (the valid-tree link of
          a re-run resolves into results/gpu0_rerun/jobs/, so it passes)
      R4  results_before_gpu0_rerun/, paper_before_gpu0_rerun/, g0b_superseded/  -> refused
      R5  a real affected result directory that is not being rebuilt (no .g0b_rebuilding / REBUILT_FROM_VALID.txt)
          -> refused; in a released-data tree only the entries the valid tree links (runs, folds, ...) are readable
      W1  writes / deletes / renames outside the allowed roots (output root, overlay, cache/, /tmp, /dev) -> refused
    A violation prints `G0B-VALIDITY-VIOLATION ...` to stderr and to <root>/G0B_VIOLATIONS.txt and ends the process
    with exit code 86 (os._exit, so no `except Exception` in a loader can swallow it).
  `python scripts/g0b_valid.py index` rebuilds the GPU-0 lists (scratch/g0b/index/); `selftest` shows the assertion
  firing on the original campaigns and job directories.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import csv
import json
import os
import shutil
import sys
import time
from pathlib import Path

RUN = Path(_AUDIT_ROOT)   # the REAL run directory (never the overlay)
RUN_S = str(RUN)
INDEX = RUN / "scratch/g0b/index"
VALID_TREES = RUN / "results/gpu0_rerun/valid"
SUPERSEDED = RUN / "results/gpu0_rerun/g0b_superseded"

# ------------------------------------------------------------------------------------------------ data mapping
# original data directory (relative to data/) -> valid directory (relative to data/)
DATA_MAP = {
    "smolvla_nominal/campaign1": "smolvla_nominal/campaign1_valid",
    "smolvla_nominal/campaign2": "smolvla_nominal/campaign2_valid",
    "smolvla_nominal/campaign4": "smolvla_nominal/campaign4_valid",
    "pi05_nominal/campaign6": "pi05_nominal/campaign6_valid",
    "pi0_nominal/campaign3b": "pi0_nominal/campaign3b_valid",           # not built yet (π0 re-run not started)
    "pi0_nominal/_diag_fp32": "pi0_nominal/_diag_fp32_gpu1",             # all keys were GPU 0 -> the re-run is the set
    "pi0_nominal/_diag_replan10": "pi0_nominal/_diag_replan10_gpu1",
    "pi0_nominal/_diag_replan50": "pi0_nominal/_diag_replan50_gpu1",
    "pi0_nominal/_validate": "pi0_nominal/_validate_gpu1",
    "pi0_nominal/_validate_rerun": "pi0_nominal/_validate_rerun_gpu1",
}
# hidden in the overlay: re-run / check directories absorbed into a valid set, the merged sets under their own name,
# and the aborted π0 campaign 3 (9 of 16 GPU-0, superseded by 3b, read by no table)
DATA_HIDE_SUFFIX = ("_gpu1", "_valid", "_valid.tmp", "_valid.old")
DATA_HIDE = {"pi05_nominal/campaign6_rerun_b1", "pi05_nominal/campaign6_gpucheck", "pi0_nominal/campaign3b_rerun_b1",
             "pi0_nominal/campaign3", "smolvla_nominal/_rr_validate"}
DATA_SPLIT = ["smolvla_nominal", "pi05_nominal", "pi0_nominal"]       # directories mapped per campaign
# validation sets (directories of sub-sets): constructed views inside the overlay (checks.json written there, fresh)
#   _validate_perturb: every sub-set was GPU 0 -> its GPU-1 re-run <x>_gpu1 (planned 2026-11-19 by G0S, R7)
#   _validate_sensor : sub-sets whose records are all GPU 1 -> linked; a_sd0 (one GPU-0 error record) -> a filtered
#                      view with the GPU-1 records only (the error record is a crash, no episode)
# not mapped: smolvla_nominal/validate (4 GPU-1 originals + validate_gpu1, 0 of 4 re-run; no merged builder; read by
#   no analysis step), smolvla_nominal/_rr_validate (G0S's own validation, hidden)
DATA_VIEWS = {"smolvla_nominal/_validate_perturb": "subsets_gpu1", "smolvla_nominal/_validate_sensor": "filter_gpu1",
              # [exp-G0E] all-GPU-1 validation sets whose checks.json is an OUTPUT of step D07 (perturb_rep_validate.py,
              # replan_validate.py): views, so checks.json is written fresh in the overlay (before: plain links, the
              # write followed them into data/ and the hook stopped D07, W1, dry run 2026-11-21 05:28)
              "smolvla_nominal/_validate_perturb_rep": "filter_gpu1", "smolvla_nominal/_validate_replan_r5": "set_gpu1"}

# ------------------------------------------------------------------------------------------------ result classes
# released-data job trees: result dir -> valid tree group
JTREES = {"audit_CV": "J2", "audit_P": "J1", "audit_HS": "J5", "expB": "J4", "runlevel": "J6"}
# [exp-G0C] entries of a valid tree that are OUTPUTS of the stage's own analysis step: not linked into the assembled
# root, so the step writes a fresh file there (before: open(..., "w") followed the link into the real results/expB and
# the hook stopped A05 in the dry S-A, W1). J4: expB_raw_scores.py (raw_scores_long.csv, raw_scores.md,
# sanity_checks_B2.txt) and expB_descriptives.py (descriptives.md), all of step A05.
JTREE_REGENERATED = {"expB": {"raw_scores_long.csv", "raw_scores.md", "sanity_checks_B2.txt", "descriptives.md"}}
J3_PREFIX = "table1_"                 # results/table1_* -> results/gpu0_rerun/valid/J3/<name>
# result entries with no GPU-0 input anywhere upstream (see results/gpu0_rerun/rebuild_map.md, "not affected")
UNAFFECTED = {"safe_own", "inventory", "aborted_cpu_20way", "baselines", "repo_inventory.md"}
SPECIAL = {"gpu0_rerun"}              # read-only for the analyses (valid trees, job re-runs, inventories)
# everything else under results/ is AFFECTED (default deny; a new result directory is affected too)


def classify(name: str) -> str:
    if name in SPECIAL:
        return "special"
    if name in JTREES or (name.startswith(J3_PREFIX) and (VALID_TREES / "J3" / name).exists()):
        return "jtree"
    if name in UNAFFECTED:
        return "unaffected"
    return "affected"


def jtree_source(name: str) -> Path:
    return VALID_TREES / ("J3" if name.startswith(J3_PREFIX) else JTREES[name]) / (name if name.startswith(J3_PREFIX) else "")


def _link_farm(src: Path, dst: Path):
    """[exp-G0C] mirror src (following symlinks) with real directories; every file is a symlink to its path under
    src (not to the resolved target: valid trees are rebuilt by atomic swap)."""
    dst.mkdir(parents=True, exist_ok=True)
    for d, dirs, files in os.walk(src, followlinks=True):
        rel = Path(d).relative_to(src)
        (dst / rel).mkdir(parents=True, exist_ok=True)
        for f in files:
            os.symlink(Path(d) / f, dst / rel / f)


def _tree_incomplete(name: str) -> bool:
    """[exp-G0C] valid tree of a released-data result dir not built or with jobs still missing."""
    m = VALID_TREES / JTREES[name] / "MISSING.txt"
    return (not m.exists()) or bool(m.read_text().strip())


# ------------------------------------------------------------------------------------------------ GPU-0 index
def _read_jsonl(p):
    out = []
    try:
        with open(p) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except Exception:
                        pass
    except FileNotFoundError:
        pass
    return out


def build_index():
    INDEX.mkdir(parents=True, exist_ok=True)
    files, per_dir, exempt = [], {}, []
    for jl in sorted((RUN / "data").glob("**/episodes.jsonl")):
        d = jl.parent
        n0 = n1 = 0
        recs = _read_jsonl(jl)
        for i, r in enumerate(recs):
            if str(r.get("gpu")) == "1":
                n1 += 1
                continue
            n0 += 1
            f = r.get("file")
            if f:
                # [exp-G0E] a CRASH record (error set; run_one writes its npz only at its end, via os.replace) whose
                # file is the file of a LATER error-free GPU-1 record of the same set, with the on-disk size equal to
                # that record's file_bytes and mtime >= its t_start, never produced the file on disk: the file is the
                # GPU-1 episode (one case: _validate_sensor/a_sd0 seed2 init5). Not indexed; listed in index_info.json
                fp = d / f
                if r.get("error") and fp.exists():
                    st = fp.stat()
                    later = [q for q in recs[i + 1:] if q.get("file") == f and str(q.get("gpu")) == "1"
                             and not q.get("error") and q.get("file_bytes") == st.st_size
                             and float(q.get("t_start", 1e30)) <= st.st_mtime]
                    if later:
                        exempt.append(dict(file=os.path.realpath(fp), gpu0_launch=r.get("launch"),
                                           gpu1_launch=later[-1].get("launch"), size=st.st_size))
                        continue
                files.append(os.path.realpath(d / f))
        per_dir[str(d.relative_to(RUN))] = dict(gpu1=n1, not_gpu1=n0)
    # a valid set links to GPU-1 episodes only; a GPU-0 file must never be the target of a valid-set link
    files = sorted(set(files))
    (INDEX / "gpu0_episode_files.txt").write_text("\n".join(files) + "\n")
    jobs = []
    for r in csv.DictReader(open(RUN / "results/gpu0_rerun/inventory_jobs.csv")):
        if r["device"] in ("GPU1", "CPU") and r["group"] not in ("J4", "J7"):
            continue
        o = r["original"].strip()
        if o:
            jobs.append(os.path.realpath(RUN / o))
    jobs += [os.path.realpath(RUN / p) for p in ["results/own/audit/runs", "results/own/audit/smoke_interim_runs",
                                                  "results/expB/instr_emb.pkl", "results/expB/train"]]
    jobs = sorted(set(jobs))
    (INDEX / "gpu0_job_paths.txt").write_text("\n".join(jobs) + "\n")
    json.dump(dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), n_episode_files=len(files), n_job_paths=len(jobs),
                   crash_records_superseded_by_gpu1_file=exempt, per_dir=per_dir),
              open(INDEX / "index_info.json", "w"), indent=1)
    print(f"index: {len(files)} GPU-0 (gpu != '1') episode files, {len(jobs)} GPU-0 job paths -> {INDEX}")


# ------------------------------------------------------------------------------------------------ the hook
class _Hook:
    def __init__(self):
        self.busy = False
        self.root = os.path.realpath(os.environ.get("G0B_ROOT", RUN_S))
        self.files = set(open(INDEX / "gpu0_episode_files.txt").read().split())
        self.jobs = set(open(INDEX / "gpu0_job_paths.txt").read().split())
        self.refuse_prefix = [os.path.realpath(RUN / p) for p in
                              ["results_before_gpu0_rerun", "paper_before_gpu0_rerun", "results/gpu0_rerun/g0b_superseded"]]
        self.explicit_roots = [os.path.realpath(p) for p in os.environ.get("G0B_WRITE_ROOTS", "").split(":") if p]
        self.write_roots = self.explicit_roots + [self.root, os.path.realpath(RUN / "cache"), "/tmp", "/dev", "/proc/self"]
        self.jl_cache = {}
        self.res = os.path.realpath(RUN / "results")
        self.data = os.path.realpath(RUN / "data")
        self.dir_cache = {}
        self.vlog = os.path.join(self.root, "G0B_VIOLATIONS.txt")

    def fail(self, what, path):
        msg = (f"G0B-VALIDITY-VIOLATION [{what}] pid {os.getpid()} {' '.join(sys.argv)[:300]}\n    path: {path}\n")
        self.busy = True
        try:
            sys.stderr.write(msg)
            sys.stderr.flush()
            with open(self.vlog, "a") as f:
                f.write(time.strftime("%F %T ") + msg)
        finally:
            # end the whole process group (the pipeline run), so that a pool whose worker died cannot hang and no
            # caller can carry on: the violator exits 86, the rest of its group gets SIGTERM
            if os.environ.get("G0B_KILL_GROUP", "1") == "1":
                try:
                    import signal
                    signal.signal(signal.SIGTERM, signal.SIG_IGN)
                    os.killpg(os.getpgrp(), signal.SIGTERM)
                except Exception:
                    pass
            os._exit(86)

    def _under(self, rp, prefixes):
        return any(rp == p or rp.startswith(p + "/") for p in prefixes)

    def _job(self, rp):
        p = rp
        for _ in range(12):
            if p in self.jobs:
                return True
            q = os.path.dirname(p)
            if q == p:
                break
            p = q
        return False

    def _result_dir_ok(self, rp):
        """R5: rp is under the REAL results/; allowed?"""
        rel = rp[len(self.res) + 1:]
        top = rel.split("/", 1)[0]
        cls = classify(top)
        if cls in ("unaffected", "special"):
            return True
        if cls == "jtree":
            src = jtree_source(top)
            sub = rel.split("/", 2)[1] if "/" in rel else ""
            if top.startswith(J3_PREFIX):
                return True                       # J3 tree: whole dirs; GPU-0 ones are refused by R3
            return bool(sub) and (src / sub).exists() and sub not in ("MISSING.txt", "README.txt")
        k = top
        if "/" not in rel and os.path.splitext(top)[1] in (".md", ".json", ".csv", ".txt"):   # top-level result file
            return os.path.exists(os.path.join(self.res, "gpu0_rerun", "g0b_rebuilt_files", top))
        if k not in self.dir_cache:
            d = os.path.join(self.res, top)
            self.dir_cache[k] = (os.path.exists(os.path.join(d, ".g0b_rebuilding"))
                                 or os.path.exists(os.path.join(d, "REBUILT_FROM_VALID.txt")))
        return self.dir_cache[k]

    def _rebuilt_affected(self, rp):
        """rp lies in an affected result directory that the master moved aside and re-created for the rebuild
        (marker present): its content is new, so the GPU-0 job paths listed for the ORIGINAL directory (e.g. J7 =
        results/own/audit/runs, now in g0b_superseded/) do not apply (found when J7 read back its own history.json)."""
        if not rp.startswith(self.res + "/"):
            return False
        top = rp[len(self.res) + 1:].split("/", 1)[0]
        return classify(top) == "affected" and self._result_dir_ok(rp)

    def _check_jsonl(self, rp):
        try:
            st = os.stat(rp)
        except OSError:
            return
        key = (rp, st.st_size, st.st_mtime_ns)
        if key in self.jl_cache:
            bad = self.jl_cache[key]
        else:
            bad = None
            with open(rp) as f:
                for i, line in enumerate(f):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        r = json.loads(line)
                    except Exception:
                        continue
                    if isinstance(r, dict) and ("key" in r) and str(r.get("gpu")) != "1":
                        bad = f"line {i + 1}: key {r.get('key')} gpu={r.get('gpu')!r}"
                        break
            self.jl_cache[key] = bad
        if bad:
            self.fail("R2 episode record with gpu != '1': " + bad, rp)

    def check_read(self, rp):
        if rp in self.files:
            self.fail("R1 GPU-0 episode file", rp)
        if self._under(rp, self.refuse_prefix):
            self.fail("R4 snapshot / superseded tree", rp)
        if self._job(rp) and not self._rebuilt_affected(rp):
            self.fail("R3 GPU-0 (or retrained) training job", rp)
        if rp.startswith(self.res + "/") and not self._result_dir_ok(rp):
            self.fail("R5 affected result directory that is not rebuilt from valid inputs", rp)
        if os.path.basename(rp) == "episodes.jsonl" and (rp.startswith(self.data + "/") or rp.startswith(self.root + "/")):
            self._check_jsonl(rp)

    def check_write(self, rp, what):
        if self._under(rp, self.refuse_prefix):
            self.fail(f"W1 {what} into the snapshot / superseded tree", rp)
        if rp.startswith(self.res + "/"):
            if os.environ.get("G0B_MODE") == "dry":
                self.fail(f"W1 {what} into the real results/ from a dry run", rp)
            if self._under(rp, self.explicit_roots):
                return
            top = rp[len(self.res) + 1:].split("/", 1)[0]
            if classify(top) != "affected" or not self._result_dir_ok(rp):
                self.fail(f"W1 {what} into a result directory that is not an output of this rebuild", rp)
            return
        if not self._under(rp, self.write_roots):
            self.fail(f"W1 {what} outside the allowed output roots", rp)

    def __call__(self, event, args):
        if self.busy:
            return
        try:
            if event == "open":
                path, mode, flags = args
                if isinstance(path, int) or path is None:
                    return
                path = os.fsdecode(path)
                wr = False
                if isinstance(mode, str):
                    wr = any(c in mode for c in "wax+")
                elif isinstance(flags, int):
                    wr = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
                self.busy = True
                try:
                    rp = os.path.realpath(path)
                finally:
                    self.busy = False
                if wr:
                    self.check_write(rp, "write")
                else:
                    self.busy = True
                    try:
                        self.check_read(rp)
                    finally:
                        self.busy = False
            elif event in ("os.remove", "os.rmdir", "os.rename", "os.mkdir", "os.symlink", "os.truncate",
                           "shutil.rmtree", "os.link"):
                if event in ("os.rename", "os.link"):
                    paths = [args[0], args[1]]
                    if args[2] is not None or args[3] is not None:
                        return
                elif event == "os.symlink":
                    paths = [args[1]]
                    if args[2] is not None:
                        return
                else:
                    paths = [args[0]]
                    if len(args) > 1 and args[-1] is not None and event != "os.mkdir":
                        return          # dir_fd-relative call (inside shutil.rmtree, already checked)
                    if event == "os.mkdir" and args[2] is not None:
                        return
                for p in paths:
                    if isinstance(p, int):
                        continue
                    self.busy = True
                    try:
                        rp = os.path.realpath(os.fsdecode(p)) if event not in ("os.remove", "os.rmdir") else \
                            os.path.join(os.path.realpath(os.path.dirname(os.fsdecode(p)) or "."),
                                         os.path.basename(os.fsdecode(p)))
                    finally:
                        self.busy = False
                    self.check_write(rp, event)
        except SystemExit:
            raise


_INSTALLED = False


def install_hook():
    global _INSTALLED
    if _INSTALLED or os.environ.get("AP_VALID") != "1":
        return
    sys.addaudithook(_Hook())
    _INSTALLED = True


# ------------------------------------------------------------------------------------------------ overlay
COPY = ["scripts", "src"]
WRAP = ["env.sh", "env_rollout.sh"]
FRESH_TOP = ["logs", "scratch"]


def _rewrite_copy(src: Path, dst: Path, root: str):
    """copy a tree; text files get the absolute run path replaced by the overlay root."""
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        if "__pycache__" in rel.parts:
            continue
        q = dst / rel
        if p.is_symlink():
            q.parent.mkdir(parents=True, exist_ok=True)
            t = os.readlink(p)
            os.symlink(t.replace(RUN_S, root), q)
        elif p.is_dir():
            q.mkdir(parents=True, exist_ok=True)
        else:
            q.parent.mkdir(parents=True, exist_ok=True)
            if p.suffix in (".py", ".sh", ".json", ".txt", ".md", ".cfg", ".yaml", ".yml", ".toml", "") and p.stat().st_size < 5_000_000:
                try:
                    t = p.read_text()
                    q.write_text(t.replace(RUN_S, root))
                    shutil.copymode(p, q)
                    continue
                except UnicodeDecodeError:
                    pass
            shutil.copy2(p, q)


def build_overlay(root: Path, mode: str, stage: str, out_results: Path | None = None, link_logs: Path | None = None):
    root = Path(root).resolve()
    assert mode in ("dry", "real")
    root.mkdir(parents=True, exist_ok=True)
    keep = {"results", "logs", "paper", "G0B_VIOLATIONS.txt"}     # outputs of earlier steps / stages survive a rebuild
    for p in list(root.iterdir()):
        if p.name in keep:
            continue
        if p.is_symlink() or p.is_file():
            p.unlink()
        else:
            shutil.rmtree(p)
    rs = str(root)
    for n in COPY:
        _rewrite_copy(RUN / n, root / n, rs)
    site = RUN / "scripts/g0b_site"
    for n in WRAP:
        (root / n).write_text(
            f"# [exp-G0B] overlay wrapper of {RUN_S}/{n} (stage {stage}, mode {mode})\n"
            f"source {RUN_S}/{n} \"$@\"\n"
            f"export RUN_DIR={rs}\n"
            f"export AP_VALID=1 G0B_ROOT={rs} G0B_MODE={mode} G0B_STAGE={stage} PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR={RUN_S}/cache/g0b_numba\n"
            f"export PYTHONPATH={site}:{rs}/src${{PYTHONPATH:+:$PYTHONPATH}}\n"
            + ("export CUDA_VISIBLE_DEVICES=\"\"\n" if mode == "dry" else ""))
    for p in RUN.iterdir():
        n = p.name
        if n in COPY or n in WRAP or n in ("data", "results", "paper") or n in FRESH_TOP:
            continue
        if n.startswith(("results_before", "paper_before")) or n == ".git":
            continue
        os.symlink(p, root / n)
    for n in FRESH_TOP:
        if (root / n).exists() or (root / n).is_symlink():
            continue
        if n == "logs" and link_logs is not None:
            Path(link_logs).mkdir(parents=True, exist_ok=True)
            os.symlink(Path(link_logs).resolve(), root / n)
        elif n == "scratch" and mode == "real":
            # fragments of review_tables (scratch/v4) / review_controls (scratch/v3) must survive from stage to stage
            shared = RUN / "scratch/g0b/out/real_shared_scratch"
            shared.mkdir(parents=True, exist_ok=True)
            os.symlink(shared, root / n)
        else:
            (root / n).mkdir()
    # data
    (root / "data").mkdir()
    for p in (RUN / "data").iterdir():
        if p.name in DATA_SPLIT:
            (root / "data" / p.name).mkdir()
            for q in p.iterdir():
                rel = f"{p.name}/{q.name}"
                if rel in DATA_HIDE or q.name.endswith(DATA_HIDE_SUFFIX):
                    continue
                if rel in DATA_VIEWS:
                    _data_view(q, root / "data" / rel, DATA_VIEWS[rel])
                    continue
                tgt = RUN / "data" / DATA_MAP[rel] if rel in DATA_MAP else q
                os.symlink(tgt, root / "data" / rel)    # may dangle (valid set not built yet) -> loud FileNotFound
        else:
            os.symlink(p, root / "data" / p.name)
    # results
    res = root / "results"
    res.mkdir(exist_ok=True)
    out_results = Path(out_results).resolve() if out_results else res
    made = {}
    for p in sorted((RUN / "results").iterdir()):
        n = p.name
        c = classify(n)
        if (res / n).is_symlink() and c != "jtree":
            (res / n).unlink()
        if c in ("unaffected", "special"):
            os.symlink(p, res / n)
        elif c == "jtree" and mode == "real" and not n.startswith(J3_PREFIX) and _tree_incomplete(n):
            # [exp-G0C] a valid job tree that is still being re-run (MISSING.txt not empty, e.g. J6 / runlevel while
            # the chain runs) is left OUT of a real overlay: before, its partial runs/ were linked and readable, so a
            # step that read them would have produced a silently partial real result
            if (res / n).is_symlink():
                (res / n).unlink()
            made[n] = ("hidden (valid tree incomplete)", str(jtree_source(n)))
        elif c == "jtree":
            src = jtree_source(n)
            a = (out_results if mode == "dry" else RUN / "results/gpu0_rerun/g0b_assembled") / n
            a.mkdir(parents=True, exist_ok=True)
            # link to the valid-tree PATH, never to its resolved target: the owner rebuilds the trees by an atomic
            # swap through temporary directories, so resolved targets go stale (found in the first real S-C1)
            for q in list(a.iterdir()):
                if q.is_symlink():
                    q.unlink()
                elif n.startswith(J3_PREFIX) and q.is_dir() and (src / q.name).exists():
                    shutil.rmtree(q)      # an input entry's link farm (input names never collide with outputs)
            for q in src.iterdir():
                if q.name in ("MISSING.txt", "README.txt") or q.name in JTREE_REGENERATED.get(n, ()):
                    continue
                if n.startswith(J3_PREFIX) and (src / q.name).is_dir():
                    # [exp-G0C] J3 trees (table1_*) as a link farm: real directories, files linked through the valid
                    # path. Python 3.11's Path.rglob does not descend into symlinked directories, so with linked
                    # entries scripts/audit_sanity.py (rglob('result.json')) silently found none of the cpuseed0 /
                    # gpu_seed0 / official cells (dry S-A, 2026-11-20 22:10: sanity_gate.csv 5 rows instead of 32)
                    _link_farm(src / q.name, a / q.name)
                    continue
                os.symlink(src / q.name, a / q.name)
            if a.parent != res and not (res / n).is_symlink():
                os.symlink(a, res / n)
            made[n] = ("jtree", str(a))
        else:
            if mode == "dry":
                (res / n).mkdir(exist_ok=True) if p.is_dir() else None
                made[n] = ("fresh", str(res / n))
            else:
                # real mode: only affected entries that are (being) rebuilt are visible; a stale GPU-0-derived
                # directory is left OUT of the overlay, so an optional input reads as absent and a required one
                # fails with FileNotFoundError (found in the first real S-B: rep_analysis read the stale
                # results/opvalue_own/summary.md, refused by the hook, R5)
                ok = ((p / ".g0b_rebuilding").exists() or (p / "REBUILT_FROM_VALID.txt").exists()) if p.is_dir() else \
                    (RUN / "results/gpu0_rerun/g0b_rebuilt_files" / n).exists()
                if ok:
                    os.symlink(p, res / n)
                    made[n] = ("real", str(p))
                else:
                    made[n] = ("hidden (stale, not rebuilt yet)", str(p))
    paper = root / "paper"
    if paper.exists():
        shutil.rmtree(paper) if mode == "real" else None
    paper.mkdir(exist_ok=True)
    for p in (RUN / "paper").iterdir():
        if p.name != "figures" and not (paper / p.name).exists():
            os.symlink(p, paper / p.name)
    (paper / "figures" / "data").mkdir(parents=True, exist_ok=True)
    if (RUN / "paper/figures/README.md").exists():
        shutil.copy2(RUN / "paper/figures/README.md", paper / "figures/README.md")
    info = dict(built=time.strftime("%F %T"), mode=mode, stage=stage, root=rs, results=made,
                data={k: v for k, v in DATA_MAP.items()}, valid_sets=valid_set_info())
    (root / "G0B_OVERLAY.json").write_text(json.dumps(info, indent=1))
    return info


def _data_view(src: Path, dst: Path, kind: str):
    dst.mkdir(parents=True)
    if kind == "set_gpu1":   # [exp-G0E] src is ONE episode set, every record GPU 1: all entries linked but checks.json
        bad = [r.get("key") for r in _read_jsonl(src / "episodes.jsonl") if str(r.get("gpu")) != "1"]
        assert not bad, f"{src}: records with gpu != '1': {bad[:3]}"
        for y in sorted(src.iterdir()):
            if y.name != "checks.json":
                os.symlink(y, dst / y.name)
        return
    for x in sorted(src.iterdir()):
        if not x.is_dir() or x.name.endswith("_gpu1"):
            continue                                   # checks.json etc.: outputs, written fresh in the view
        if kind == "subsets_gpu1":
            g = src / (x.name + "_gpu1")
            if g.exists():
                os.symlink(g, dst / x.name)            # incomplete re-runs read as incomplete (never the GPU-0 set)
        else:
            recs = _read_jsonl(x / "episodes.jsonl")
            if all(str(r.get("gpu")) == "1" for r in recs):
                os.symlink(x, dst / x.name)
            else:
                v = dst / x.name
                v.mkdir()
                for y in x.iterdir():
                    if y.name != "episodes.jsonl":
                        os.symlink(y, v / y.name)
                with open(v / "episodes.jsonl", "w") as fh:
                    for r in recs:
                        if str(r.get("gpu")) == "1":
                            fh.write(json.dumps(r) + "\n")
                (v / "G0B_FILTERED.txt").write_text(f"GPU-1 records of {x} only ({sum(str(r.get('gpu')) == '1' for r in recs)} "
                                                     f"of {len(recs)}); scripts/g0b_valid.py\n")


def valid_set_info():
    out = {}
    for k, v in DATA_MAP.items():
        d = RUN / "data" / v
        vs = d / "valid_set.json"
        bi = d / "build_info.json"
        rec = dict(exists=d.exists())
        for f in (vs, bi):
            if f.exists():
                j = json.loads(f.read_text())
                rec.update({x: j.get(x) for x in ("built", "planned", "present", "included", "missing", "complete",
                                                     "rerun_complete_file", "n_planned", "n_present", "n_missing")
                            if x in j})
        if "present" not in rec and "included" in rec:
            rec["present"] = rec["included"]
        if d.exists() and rec.get("present") is None:          # sets without a provenance file: count the records
            keys = {r["key"] for r in _read_jsonl(d / "episodes.jsonl") if not r.get("error") and "key" in r}
            rec["present"] = len(keys)
            rec["planned"] = len(_read_jsonl(d / "plan.jsonl")) or None
            rec["missing"] = (rec["planned"] - len(keys)) if rec["planned"] else None
        rec["COMPLETE_rerun"] = (RUN / "data" / (k + "_gpu1") / "COMPLETE").exists() or (d / "COMPLETE").exists()
        out[k] = rec
    for g in ["J1", "J2", "J3", "J4", "J5", "J6"]:
        m = VALID_TREES / g / "MISSING.txt"
        out[f"valid/{g}"] = dict(exists=m.exists(),
                                 missing=(len([l for l in m.read_text().splitlines() if l.strip()]) if m.exists() else None),
                                 built=time.strftime("%F %T", time.localtime(m.stat().st_mtime)) if m.exists() else None)
    return out


def build_snapshot_overlay(root: Path, writable=(), empty=()):
    """For equivalence proofs only (switch OFF, no hook): an overlay whose results/ entries are the SNAPSHOT
    (results_before_gpu0_rerun/) read-only links, except `writable` (fresh copies of the snapshot directory) and
    `empty` (fresh empty directories); data/ = the real, original data (as the snapshot was built). Outputs stay in
    <root>/results."""
    root = Path(root).resolve()
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    rs = str(root)
    for n in COPY:
        _rewrite_copy(RUN / n, root / n, rs)
    for n in WRAP:
        (root / n).write_text(f"# [exp-G0B] snapshot overlay (switch OFF)\nsource {RUN_S}/{n} \"$@\"\nexport RUN_DIR={rs}\n"
                              f"unset AP_VALID\nexport PYTHONPATH={rs}/src${{PYTHONPATH:+:$PYTHONPATH}} PYTHONDONTWRITEBYTECODE=1 "
                              f"NUMBA_CACHE_DIR={RUN_S}/cache/g0b_numba CUDA_VISIBLE_DEVICES=\"\"\n")
    for p in RUN.iterdir():
        if p.name in COPY or p.name in WRAP or p.name in ("results", "paper", "logs", "scratch", ".git") \
                or p.name.startswith(("results_before", "paper_before")):
            continue
        os.symlink(p, root / p.name)
    for n in ("logs", "scratch"):
        (root / n).mkdir()
    os.symlink(RUN / "paper_before_gpu0_rerun", root / "paper")
    snap = RUN / "results_before_gpu0_rerun"
    (root / "results").mkdir()
    for p in snap.iterdir():
        if p.name in writable:
            shutil.copytree(p, root / "results" / p.name, symlinks=True)
            subprocess_chmod = __import__("subprocess").run(["chmod", "-R", "u+w", str(root / "results" / p.name)])
        elif p.name in empty:
            (root / "results" / p.name).mkdir()
        else:
            os.symlink(p, root / "results" / p.name)
    (root / "G0B_OVERLAY.json").write_text(json.dumps(dict(mode="snapshot", built=time.strftime("%F %T"),
                                                          writable=list(writable), empty=list(empty)), indent=1))


def dry_subset(root: Path, camps=("campaign1", "campaign2")):
    """DRY RUNS ONLY: replace the overlay's SmolVLA campaign 1 / 2 by the scenes (bench, task, init) whose campaign-1
    noise seeds 0 AND 1 are both present in the valid set (the twin table needs both), campaign 2 restricted to the
    same scenes. Lets the replicate pipelines run end to end on partial data; never used by a real stage."""
    root = Path(root).resolve()
    assert json.loads((root / "G0B_OVERLAY.json").read_text())["mode"] == "dry", "dry overlays only"
    src = {c: RUN / "data/smolvla_nominal" / f"{c}_valid" for c in camps}
    rec = {c: _read_jsonl(src[c] / "episodes.jsonl") for c in camps}
    seeds = {}
    for r in rec["campaign1"]:
        seeds.setdefault((r["bench"], r["task"], r["init"]), set()).add(r["seed"])
    keep = {g for g, v in seeds.items() if {0, 1} <= v}
    tasks0 = {(b, t) for (b, t, i) in keep if int(i) == 0}          # rep_analysis needs init 0 of every task
    keep = {g for g in keep if (g[0], g[1]) in tasks0}
    out = {}
    for c in camps:
        d = root.parent / "subset_data" / c
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        for f in ["plan.jsonl", "units.jsonl", "meta.json", "launches.txt", "valid_set.json"]:
            if (src[c] / f).exists():
                shutil.copy2(src[c] / f, d / f)
        os.symlink(src[c] / "episodes", d / "episodes")
        kept = [r for r in rec[c] if (r["bench"], r["task"], r["init"]) in keep]
        with open(d / "episodes.jsonl", "w") as fh:
            for r in kept:
                fh.write(json.dumps(r) + "\n")
        link = root / "data/smolvla_nominal" / c
        link.unlink()
        os.symlink(d, link)
        out[c] = (len(kept), len(rec[c]))
    (root.parent / "subset_data" / "SUBSET.json").write_text(json.dumps(dict(scenes=len(keep), kept=out), indent=1))
    return len(keep), out


def inputs_lines():
    out = []
    for k, v in valid_set_info().items():
        if k.startswith("valid/"):
            out.append(f"  results/gpu0_rerun/{k}: {'built ' + str(v.get('built')) if v.get('exists') else 'not built'}; "
                       f"jobs missing: {v.get('missing')}")
        else:
            vd = DATA_MAP[k]
            pres = v.get("present", v.get("n_present"))
            plan = v.get("planned", v.get("n_planned"))
            out.append(f"  data/{k} -> data/{vd}: " + (f"{pres} of {plan} keys present, missing "
                       f"{v.get('missing', v.get('n_missing'))}, built {v.get('built')}, re-run COMPLETE file: "
                       f"{v.get('COMPLETE_rerun')}" if v.get("exists") else "not built"))
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ partial-data labels
BANNER_TAG = "PARTIAL"     # dry runs: "PARTIAL DATA — dry run ..."; real partial outputs: "PARTIAL — campaign 1: ..."
TABLE_EXT = (".csv", ".tsv", ".md", ".json", ".jsonl", ".txt")


def partial_banner():
    info = valid_set_info()
    parts, n, N = [], 0, 0
    for k, v in info.items():
        if k.startswith("valid/"):
            if v.get("missing"):
                parts.append(f"{k} {v['missing']} jobs missing")
            continue
        pres = v.get("present", v.get("n_present"))
        plan = v.get("planned", v.get("n_planned"))
        if v.get("exists") and pres is not None and plan:
            n += int(pres)
            N += int(plan)
            if int(pres) < int(plan):
                parts.append(f"{k} {pres}/{plan}")
    return (f"PARTIAL DATA — dry run on {n} of {N} keys, not a result "
            f"({time.strftime('%F %T')}; incomplete inputs: {'; '.join(parts) or 'none'})")


def _label_file(p: Path, banner: str, on: bool):
    ext = p.suffix.lower()
    if not os.access(p, os.W_OK):            # e.g. a configuration file copied with its read-only mode
        os.chmod(p, p.stat().st_mode | 0o200)
    try:
        t = p.read_text()
    except (UnicodeDecodeError, OSError):
        return False
    first, _, rest = t.partition("\n")
    if ext in (".csv", ".tsv", ".md", ".txt"):
        isb = lambda line: line.lstrip("#* ").startswith(BANNER_TAG)   # noqa: E731
        has = isb(first)
        if on and not has:
            p.write_text(("# " if ext != ".md" else "**") + banner + ("**" if ext == ".md" else "") + "\n" + t)
            return True
        if not on and has:
            while isb(first):                     # also removes banners stacked by the earlier md bug
                first, _, rest = rest.partition("\n")
            p.write_text(first + ("\n" + rest if rest or t.endswith("\n") else ""))
            return True
    elif ext == ".jsonl":
        has = first.startswith('{"_PARTIAL_DATA"')
        if on and not has:
            p.write_text(json.dumps({"_PARTIAL_DATA": banner}, ensure_ascii=False) + "\n" + t)
            return True
        if not on and has:
            p.write_text(rest)
            return True
    elif ext == ".json":
        try:
            j = json.loads(t)
        except Exception:
            return False
        has = isinstance(j, dict) and "_PARTIAL_DATA" in j
        if on and not has:
            j = {"_PARTIAL_DATA": banner, **j} if isinstance(j, dict) else {"_PARTIAL_DATA": banner, "_wrapped": j}
            p.write_text(json.dumps(j, indent=1, ensure_ascii=False))
            return True
        if not on and has:
            j = j["_wrapped"] if "_wrapped" in j else {k: v for k, v in j.items() if k != "_PARTIAL_DATA"}
            p.write_text(json.dumps(j, indent=1, ensure_ascii=False))
            return True
    return False


def label_dir(d: Path, banner: str, on: bool):
    """(Un)label every table file under a REAL result directory d (no symlinks followed) and write / remove
    d/PARTIAL.txt. Used by g0b_rebuild.sh for outputs of a real stage built on an incomplete valid set."""
    d = Path(d).resolve()
    n = 0
    for dp, dn, fn in os.walk(d):
        dn[:] = [x for x in dn if not os.path.islink(os.path.join(dp, x))]
        for f in fn:
            q = Path(dp) / f
            if q.is_symlink() or q.suffix.lower() not in TABLE_EXT or q.stat().st_size > 50_000_000:
                continue
            if f in ("REBUILT_FROM_VALID.txt", "REBUILD_INCOMPLETE.txt", ".g0b_rebuilding", "PARTIAL.txt"):
                continue
            n += _label_file(q, banner, on)
    if on:
        (d / "PARTIAL.txt").write_text(banner + "\n")
    elif (d / "PARTIAL.txt").exists():
        (d / "PARTIAL.txt").unlink()
    return n


def campaign1_partial_banner():
    v = valid_set_info()["smolvla_nominal/campaign1"]
    return (f"PARTIAL — campaign 1: {v.get('present')} of {v.get('planned')} keys (valid set built {v.get('built')}; "
            "LIBERO-10 1,000 of 1,000 keys: final; spatial / goal / object incomplete) — overwritten by stage S-C1")


def dry_label(root: Path, on: bool):
    """Label (on) / unlabel (off) every table file written by a dry run under <root>/results and <root>/paper (real
    files only, never through a symlink): first line 'PARTIAL DATA — dry run on n of N keys, not a result'. The
    master labels at the end of every dry invocation and unlabels at its start, so that tables at rest are always
    labelled while the next dry stage can read them."""
    root = Path(root).resolve()
    assert json.loads((root / "G0B_OVERLAY.json").read_text())["mode"] == "dry", "dry overlays only"
    banner = partial_banner()
    n = 0
    for top in ("results", "paper"):
        for dp, dn, fn in os.walk(root / top):
            dn[:] = [d for d in dn if not os.path.islink(os.path.join(dp, d))]
            for f in fn:
                q = Path(dp) / f
                if q.is_symlink() or q.suffix.lower() not in TABLE_EXT or q.stat().st_size > 50_000_000:
                    continue
                if f in ("REBUILT_FROM_VALID.txt", "REBUILD_INCOMPLETE.txt", ".g0b_rebuilding"):
                    continue
                n += _label_file(q, banner, on)
    return n, banner


# ------------------------------------------------------------------------------------------------ CLI
def main():
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("index")
    o = sub.add_parser("overlay")
    o.add_argument("root")
    o.add_argument("--mode", default="dry", choices=["dry", "real"])
    o.add_argument("--stage", default="test")
    o.add_argument("--logs", default=None)
    sub.add_parser("status")
    sn = sub.add_parser("snapshot-overlay")
    sn.add_argument("root")
    sn.add_argument("--writable", default="")
    sn.add_argument("--empty", default="")
    pl = sub.add_parser("partial-label")
    pl.add_argument("dir")
    pl.add_argument("--banner", default=None)
    pl.add_argument("--campaign1", action="store_true", help="banner = campaign-1 partial banner")
    pl.add_argument("--off", action="store_true")
    dl = sub.add_parser("dry-label")
    dl.add_argument("root")
    dl.add_argument("--off", action="store_true")
    ds = sub.add_parser("dry-subset")
    ds.add_argument("root")
    a = ap.parse_args()
    if a.cmd == "index":
        build_index()
    elif a.cmd == "overlay":
        info = build_overlay(Path(a.root), a.mode, a.stage, link_logs=Path(a.logs) if a.logs else None)
        print(json.dumps({k: v for k, v in info.items() if k != "results"}, indent=1))
    elif a.cmd == "snapshot-overlay":
        build_snapshot_overlay(Path(a.root), [x for x in a.writable.split(",") if x], [x for x in a.empty.split(",") if x])
        print(f"snapshot overlay {a.root}")
    elif a.cmd == "partial-label":
        b = a.banner or (campaign1_partial_banner() if a.campaign1 else None)
        if not a.off and not b:
            sys.exit("--banner or --campaign1 needed")
        if a.off:
            b = (Path(a.dir) / "PARTIAL.txt").read_text().strip() if (Path(a.dir) / "PARTIAL.txt").exists() else ""
        n = label_dir(Path(a.dir), b, not a.off)
        print(f"{'unlabelled' if a.off else 'labelled'} {n} files in {a.dir}" + ("" if a.off else f": {b}"))
    elif a.cmd == "dry-label":
        n, b = dry_label(Path(a.root), not a.off)
        print(f"{'unlabelled' if a.off else 'labelled'} {n} files" + ("" if a.off else f": {b}"))
    elif a.cmd == "dry-subset":
        print(dry_subset(Path(a.root)))
    elif a.cmd == "status":
        print(json.dumps(valid_set_info(), indent=1))


if __name__ == "__main__":
    main()
