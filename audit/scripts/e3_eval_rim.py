"""[exp-E3] Round 8, experiment R1: the FROZEN rehearsal-informed monitor (results/method_own/configs/rim.json) on the
LOCKED LIBERO-10 scenes of the own-rollout protocol, once (rule DR-R1, prediction Q46). PREPARED by [exp-E3] (ce103d5),
EXTENDED by [exp-R1] before any number on the locked scenes (list of changes at the end of this docstring; the
original is `git show ce103d5:scripts/e3_eval_rim.py`, copy in scratch/r1/orig_e3_eval_rim.py).

  source env.sh; export CUDA_VISIBLE_DEVICES=""
  nice -n 15 python -B scripts/e3_eval_rim.py --dry-run-guard [--token H]  checks only (no locked episode read; exit 1
                                                                           if a guard fails)
  nice -n 15 python -B scripts/e3_eval_rim.py --selftest                   DEVELOPMENT scenes only (lock guard on):
                                                                           (A) exact reproduction of rim_dev.json through
                                                                           this script's metric code, (B) the frozen
                                                                           config through the full R1 path (in-sample:
                                                                           not a result); output scratch/r1/
  nice -n 15 python -B scripts/e3_eval_rim.py --token <HEAD hash>          THE run (refused if results/method_own/
                                                                           eval_rim/RESULT.json exists; a crashed run is
                                                                           resumed with the SAME token: saved scores are
                                                                           loaded, not recomputed)
  python -B scripts/e3_eval_rim.py --render                                eval_rim.md again from RESULT.json
Guards (THE run): run token = HEAD; valid sets and protocol complete; configs/rim.json present, its all_gbt pickle md5
unchanged, and rim.json committed (HEAD's tree is checked through the frozen-config md5 written into the result);
campaign 8 COMPLETE (every planned key of plan.jsonl has a finished GPU-1 record: 1,000 = 500 scenes x seeds 2, 3);
campaign 4 1 mm / 3 mm complete on GPU 1; J7_COMPLETE in results/own/audit/runs; results/rep_probes rebuilt from
valid data (the retrained probes' scores of the campaign-2 replicates).
Evaluated: exact-replicate set E of the locked LIBERO-10 scenes (campaigns 1 + 2), excluding any rollout that shares
its noise seed with a rehearsal used for it (as on development data); 3 mm with m = 3 = campaign 4 seed 0 + campaign 8
seeds 2, 3 (evaluated seeds 1, 4, 5), using the frozen 3 mm m = 2 parameters (kappa and the weights are per twin
error; r handles any m). Tasks never seen in development (the unseen-locked tasks) get the pooled task rate.
Baselines: ActProbe, SAFE-MLP, SAFE-LSTM retrained on the valid own rollouts: seed-ensemble per-call scores from the
rebuilt results/rep_probes cache (each scene scored by the seen-fold model whose test part held it; for the
unseen-locked tasks that model saw other scenes of the task: in the baselines' favour). STAC-Single, lookup.
Metrics: same-task still-running AUROC at q = 0 / .25 / .50 per row; differences RIM - ActProbe, - SAFE-LSTM, - STAC
with scene and task intervals, always on the same episodes; pooled paper metric; DR-M5 frontier (halves of the locked
scenes: parameters on one, evaluation on the other, both directions) of gate + timer + alarm on the composed score
against gate + timer + ActProbe / SAFE-LSTM / STAC-Single alarm, rehearsal free and charged (convention of
scripts/e3_rim_dev.py); false-alarm spread. Q46 (a)-(f) laid out as numbers (no verdicts).
Out: results/method_own/eval_rim/{RESULT.json, eval_rim.md}.

CHANGES BY [exp-R1] (2026-11-21, before any number on the locked scenes; method src/method_own/rim.py, the frozen
configs/rim.json and its all_gbt pickle untouched; every frozen row is applied exactly as configured):
  (1) Conventions of the round-7 test evaluation (scripts/e3_eval.py as extended by [exp-E3c]) for the learned
      baselines: (a) window scores of ActProbe / SAFE-MLP / SAFE-LSTM (seed ensemble and every single seed) are
      TIE-SNAPPED at 1e-6 (EV.snap, cv_lib convention) over the evaluated episodes of one scoring unit before
      within-task ranking; RIM and STAC-Single are not snapped (as in e3_eval); the pooled metric uses raw windows (as
      e3_eval); the frontier uses raw per-call scores (as e3_eval); (b) PAIRS ARE FORMED INSIDE ONE SCORING UNIT = the
      seen fold whose model scored the scene in results/rep_probes (seen_4 holds the 80 locked scenes of the 8
      development tasks + 20 scenes of the 2 unseen-locked tasks, seen_0..3 hold 20 scenes each of the 2 unseen-locked
      tasks): no pair compares scores of two different probe models (e3_eval: 'pairs are formed inside one fold').
      The same units are used for RIM and for every reference, so all differences are on the same pairs. The alarm
      threshold (false-alarm spread) and the frontier's parameter choice are per unit too (one selection / evaluation
      half split inside each unit: per task, the unit's scenes in init order alternately). The prepared script used
      one unit for all locked episodes; its same-task AUROC is reported as a secondary column ('1 unit').
      (c) seed-mean references '<det>_seedmean' = mean over the three seeds of the statistic, recomputed per bootstrap
      draw (AUROC) / mean of the three seeds' frontier curves per draw (as e3_eval); main reference = seed ensemble.
  (2) Every row's per-call composed score, prior-only score, rehearsal counts and durations, the evidence arrays
      (STAC-Single, all_gbt), the baselines' per-call scores (ensemble and seeds) and the episode table (outcome,
      length, unit, half, task status) are saved under results/method_own/eval_rim/scores/ before any metric; a
      resumed run loads them. RUN_STARTED.json (token, start time from the clock, guards) is written when THE run
      starts; a second start needs the same token (resume rule of e3_eval: token an ancestor of HEAD and none of the
      evaluation code changed since).
  (3) Guards: all checks listed in --dry-run-guard output, which now exits 1 if any fails: + frozen files unchanged
      since ce103d5 and committed (git diff), + campaign4_valid complete on GPU 1 with its 1 / 3 mm records identical
      to campaign 4's, + results/pre marker, + the three probe caches cover every locked LIBERO-10 episode with the
      same scoring fold, + RESULT.json / RUN_STARTED.json state.
  (4) Rows (frozen parameters, mapping explicit in CFG_OF): as prepared, plus 'disp_10mm_valid' = the 10 mm twin on
      EVERY scene from data/smolvla_nominal/campaign4_valid (complete since 01:24 today: original GPU-1 + GPU-1 re-runs
      of the GPU-0 keys with identical scene) with the frozen 10 mm parameters (fitted on the GPU-1 subset of the
      development scenes); the subset row is kept. 'geometry_pre_on_3mmset' (supplementary, panel only) = the frozen
      geometry row on the episodes of the 3 mm m = 1 row, for a same-episode reading of Q46 (f). No frozen row exists
      for 0.1 mm (campaign 4 has the data; nothing is fitted here). Primary flags = configs/rim.json primary_by_dev;
      disp_3mm_m3 inherits the flag of disp_3mm_m2 and disp_10mm_valid that of disp_10mm_subset (marked 'inherited').
  (5) References and outputs added: SAFE-MLP and the seed means in the AUROC differences; frontier against gate +
      timer + {ActProbe, ActProbe seed mean, SAFE-LSTM (+ seed mean), SAFE-MLP (+ seed mean), STAC-Single} alarm and
      gate + timer alone, free and charged, with TASK-level intervals (FR.draws_matrix, identical to
      e3_rim_dev / frontier.cell) and SCENE-level intervals (held-out sums by scene column, MO.Boot scene draws, as
      e3_eval.frontier_cell; the charge is recomputed in every draw of either kind); break-even simulator speed-up per
      reference; pooled metric of every reference and its difference with intervals (EV.pooled_stat); false-alarm
      spread of every reference; counts of episodes / failures / scenes / tasks and the unseen-locked tasks per row;
      paired row-vs-row differences for Q46 (c) (m = 3 vs m = 1 on the same episodes) with intervals; DR-R1 and Q46
      (a)-(f) as numbers with registered thresholds / ranges, inside / outside computed mechanically.
  (6) Evidence scored once per episode (all_gbt scoring is per episode, batch-independent), not once per row.
  (7) Frontier curves in up to 4 worker processes (fork), each curve computed once per (episode set, seed) and shared
      by the rows on that set; the bootstrap seed of an episode set = MO.BOOT_SEED + 1100 + index of its first source
      in SRC_ORDER (the prepared script: per source).
  (8) Selftest replaced: (A) re-fits the development cross-fit exactly as scripts/e3_rim_dev.py (same parts, halves,
      seeds; campaign-8 records restricted to those finished before the development run, 2026-11-20 12:00) and runs
      THIS script's evaluate() on it -> must equal results/method_own/rim_dev.json for every row (asserted); also
      re-fits the frozen parameters from the same data and compares them with rim.json; (B) the frozen config through
      the full R1 code path on development scenes (frozen pickle, scoring units, probes from the rep cache, tie snap,
      seed means, both interval kinds, saving), in-sample for the frozen config: not a result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "scripts"))
sys.path.insert(0, str(RUN / "src"))
import e3_eval as EV  # noqa: E402
import e3_rim_dev as RD  # noqa: E402
import e3_screen as SC  # noqa: E402
from method_own import decision as DC  # noqa: E402
from method_own import featx as FX  # noqa: E402
from method_own import frontier as FR  # noqa: E402
from method_own import metrics as MO  # noqa: E402
from method_own import protocol as PR  # noqa: E402
from method_own import repset as RS  # noqa: E402
from method_own import rim as RM  # noqa: E402
from method_own import store as ST  # noqa: E402

OUT = RUN / "results/method_own/eval_rim"
CFG = RUN / "results/method_own/configs/rim.json"
NOM = RUN / "data/smolvla_nominal"
SCR = RUN / "scratch/r1"
FREEZE_COMMIT = "ce103d5"
FROZEN_PATHS = ["results/method_own/configs/rim.json", "src/method_own/rim.py"]
RESUME_PATHS = ["scripts/e3_eval_rim.py", "scripts/e3_eval.py", "scripts/e3_rim_dev.py", "scripts/e3_screen.py",
                "src/method_own", "scripts/opv_analysis2.py", "scripts/opv_analysis.py", "scripts/rep_common.py",
                "results/method_own/configs/rim.json"]
DEV_C8_CUTOFF = 1795147200          # 2026-11-20 12:00 CST: campaign-8 records the development run (12:07) could see
BASES = list(EV.BASE)               # actprobe, safe_mlp, safe_lstm
SEEDS = EV.SEEDS
N_PROC = 4
# row source -> frozen config row stem (rim_<stem>_<evidence>)
CFG_OF = {"exact_m1": "exact_m1", "exact_m2": "exact_m2", "exact_m4": "exact_m4", "disp_1mm": "disp_1mm",
          "disp_3mm": "disp_3mm", "disp_3mm_m2": "disp_3mm_m2", "disp_3mm_m1_on_m2set": "disp_3mm_m1_on_m2set",
          "disp_3mm_m3": "disp_3mm_m2", "disp_3mm_m1_on_m3set": "disp_3mm", "disp_10mm_valid": "disp_10mm_subset",
          "disp_10mm_subset": "disp_10mm_subset", "geometry_pre": "geometry_pre", "geometry_pre_on_3mmset": "geometry_pre"}
SRC_ORDER = list(CFG_OF)
PANEL_ONLY = {"geometry_pre_on_3mmset"}
PRIMARY_INHERIT = {"disp_3mm_m3": "disp_3mm_m2", "disp_10mm_valid": "disp_10mm_subset"}
EVIDENCES = ("stac", "all_gbt")
AUC_REFS = ["stac_single", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_lstm_seedmean", "safe_mlp",
            "safe_mlp_seedmean"]
FR_REFS = ["actprobe", "actprobe_seedmean", "safe_lstm", "safe_lstm_seedmean", "safe_mlp", "safe_mlp_seedmean",
           "stac_single", "gate_timer"]
TAGS = (("run0", 1e-9), ("run25", 0.25), ("run50", 0.50))


def is_probe(name):
    return EV.is_probe(name)


def git(*args):
    return subprocess.run(["git", "-C", str(RUN), *args], capture_output=True, text=True)


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


# ============================================================================================== data / guards
def c8_records(cutoff=None):
    """campaign 8: {(task, init, seed): (fail, n_calls)} (asserts of e3_rim_dev.twin_records); cutoff: t_end < cutoff."""
    c8 = {}
    for line in open(NOM / "campaign8/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        assert str(r.get("gpu")) == "1" and not r.get("error") and r["success"] is not None
        assert float(r["perturb_mm"]) == 3.0 and r.get("dxdy_equal_c4") is True
        if cutoff is not None and float(r["t_end"]) >= cutoff:
            continue
        c8[(r["task"], int(r["init"]), int(r["seed"]))] = (int(not r["success"]), int(r["n_calls"]))
    return c8


def c8_complete():
    plan = {json.loads(l)["key"] for l in open(NOM / "campaign8/plan.jsonl") if l.strip()}
    done = set()
    for line in open(NOM / "campaign8/episodes.jsonl"):
        if line.strip():
            r = json.loads(line)
            if str(r.get("gpu")) == "1" and not r.get("error") and r.get("success") is not None:
                done.add(r["key"])
    return plan <= done, len(plan & done), len(plan)


def c4_valid(c4):
    """campaign4_valid: every planned key of every level on GPU 1, seed 0; its 1 / 3 mm records equal to campaign 4's."""
    vs = json.loads((NOM / "campaign4_valid/valid_set.json").read_text())
    assert vs["complete"] and vs["missing"] == 0, "campaign4_valid not complete"
    planned = defaultdict(set)
    for line in open(NOM / "campaign4_valid/plan.jsonl"):
        if line.strip():
            p = json.loads(line)
            planned[float(p["perturb_mm"])].add(p["key"])
    c4v, got = defaultdict(dict), defaultdict(set)
    for line in open(NOM / "campaign4_valid/episodes.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        assert str(r.get("gpu")) == "1" and not r.get("error") and r["success"] is not None and int(r["seed"]) == 0
        lv = float(r["perturb_mm"])
        c4v[lv][(r["task"], int(r["init"]))] = (int(not r["success"]), int(r["n_calls"]))
        got[lv].add(r["key"])
    for lv in planned:
        assert planned[lv] == got[lv], f"campaign4_valid {lv} mm: planned keys missing"
    for lv in (1.0, 3.0):
        assert c4v[lv] == c4[lv], f"campaign4_valid {lv} mm records differ from campaign 4's GPU-1 records"
    return c4v, {lv: len(v) for lv, v in got.items()}


def rep_folds(keys=None):
    """{uid: scoring fold} of the rebuilt probe caches (asserted equal across the three detectors)."""
    fo = None
    for b in BASES:
        z = np.load(EV.REP_DIR[0] / EV.REP_CACHE[b], allow_pickle=False)
        f = dict(zip(map(str, z["keys"]), map(str, z["fold"])))
        if fo is None:
            fo = f
        else:
            assert f == fo, f"probe caches disagree on keys / scoring folds ({b})"
    return fo if keys is None else {k: fo[k] for k in keys}


def guards(token, dry):
    """Returns (lock, devd, cfg, msgs, checks{name: bool}, resumed). THE run asserts every check."""
    checks, msgs = {}, []
    resumed = False
    started = OUT / "RUN_STARTED.json"
    head = EV.head_commit()
    if not dry and started.exists():
        prev = json.loads(started.read_text())
        assert prev["token"] == token, f"a run with token {prev['token']} was started; resume only with that token"
        resumed = True
    tok = token
    if resumed and not head.startswith(token):
        anc = git("merge-base", "--is-ancestor", token, "HEAD").returncode == 0
        same = git("diff", "--quiet", token, "--", *RESUME_PATHS).returncode == 0
        clean = git("diff", "--quiet", "HEAD", "--", *RESUME_PATHS).returncode == 0
        assert anc and same and clean, f"resume: token {token} not an ancestor of HEAD {head} with unchanged code"
        msgs.append(f"run token {token} (RESUMED at HEAD {head}; evaluation code unchanged since the token)")
        tok = None
    lock, devd, m0, j7, rp_ok = EV.guards(tok, need_j7=False)
    msgs += m0
    checks["token = HEAD"] = (token is not None and head.startswith(token) and len(token) >= 7) or (resumed and tok is None)
    if token is None:
        msgs.append(f"no token given (HEAD = {head})")
    checks["J7_COMPLETE"] = j7
    checks["rep_probes rebuilt"] = rp_ok
    cfg = json.loads(CFG.read_text())
    pk = RUN / cfg["all_gbt_pickle"]
    checks["all_gbt pickle md5 = config"] = md5(pk) == cfg["all_gbt_md5"]
    msgs.append(f"frozen config {CFG.relative_to(RUN)} md5 {md5(CFG)} (frozen {cfg['frozen']}); pickle md5 {md5(pk)}")
    d1 = git("diff", "--quiet", FREEZE_COMMIT, "--", *FROZEN_PATHS).returncode == 0
    d2 = git("diff", "--quiet", "HEAD", "--", *FROZEN_PATHS).returncode == 0
    checks[f"rim.json + rim.py unchanged since {FREEZE_COMMIT} and committed"] = d1 and d2
    ok8, n8, N8 = c8_complete()
    checks["campaign 8 complete on GPU 1"] = ok8
    msgs.append(f"campaign 8: {n8} of {N8} planned keys finished on GPU 1")
    try:
        c4, _, n_lv = RD.twin_records()
        _, n_v = c4_valid(c4)
        checks["campaign 4: 1 / 3 mm complete on GPU 1; campaign4_valid complete, 1 / 3 mm identical"] = True
        msgs.append(f"campaign 4 GPU-1 records per level {n_lv}; campaign4_valid per level {n_v}")
    except AssertionError as ex:
        checks["campaign 4: 1 / 3 mm complete on GPU 1; campaign4_valid complete, 1 / 3 mm identical"] = False
        msgs.append(f"campaign 4 check FAILED: {ex}")
    try:
        pre, pmark = RD.pre_prior()
        checks["results/pre rebuilt (geometry predictor)"] = True
        msgs.append(f"results/pre: {pmark}; preds_seed0.npz md5 {md5(RUN / 'results/pre/main/preds_seed0.npz')}")
    except Exception as ex:  # noqa: BLE001
        pre = None
        checks["results/pre rebuilt (geometry predictor)"] = False
        msgs.append(f"results/pre FAILED: {ex}")
    locked = set(lock["locked_uids"])
    idx, _ = ST.index()
    l10 = [r["uid"] for r in idx if r["suite"] == "libero_10" and r["uid"] in locked]
    fo = rep_folds()
    cov = all(u in fo for u in l10)
    checks["probe caches cover every locked LIBERO-10 episode (same fold in all three)"] = cov
    if cov:
        cnt = defaultdict(int)
        for u in l10:
            cnt[fo[u]] += 1
        msgs.append(f"locked LIBERO-10 episodes: {len(l10)} (campaigns 1 + 2); scoring units {dict(sorted(cnt.items()))}")
    if pre is not None:
        msgs.append(f"geometry predictor covers {sum(u in pre for u in l10)} of the locked LIBERO-10 episodes")
    checks["RESULT.json absent"] = not (OUT / "RESULT.json").exists()
    msgs.append(f"RUN_STARTED.json {'present' if started.exists() else 'absent'}")
    return lock, devd, cfg, msgs, checks, resumed


# ============================================================================================== sources / scores
def build_sources(eps, inE, c4, c4v, c8, pre):
    """{source: (uids, rehearsal {uid: (k, m)} or {uid: p}, durations {uid: rehearsal calls}, privileged, label)}."""
    src = RD.sources(eps, inE, c4, c8, pre)
    L10 = [u for u, e in eps.items() if e["suite"] == "libero_10" and inE.get(u)]
    key = lambda u: (eps[u]["task"], int(eps[u]["init"]))  # noqa: E731
    U, R, D = [], {}, {}
    for u in L10:
        if eps[u]["seed"] == 0 or key(u) not in c4v.get(10.0, {}):
            continue
        f, n = c4v[10.0][key(u)]
        U.append(u)
        R[u], D[u] = (f, 1), n
    src["disp_10mm_valid"] = (U, R, D, True, "10 mm twin, m = 1 (campaign4_valid: every scene)")
    U, R, D = [], {}, {}
    for u in L10:
        if eps[u]["seed"] in (0, 2, 3):
            continue
        k2, k3 = (*key(u), 2), (*key(u), 3)
        if key(u) not in c4[3.0] or k2 not in c8 or k3 not in c8:
            continue
        (f1, n1), (f2, n2), (f3, n3) = c4[3.0][key(u)], c8[k2], c8[k3]
        U.append(u)
        R[u], D[u] = (f1 + f2 + f3, 3), n1 + n2 + n3
    src["disp_3mm_m3"] = (U, R, D, True, "3 mm twin, m = 3 (campaign 4 + campaign 8 seeds 2, 3)")
    src["disp_3mm_m1_on_m3set"] = (U, {u: src["disp_3mm"][1][u] for u in U}, {u: src["disp_3mm"][2][u] for u in U}, True,
                                   "3 mm, m = 1, on the m = 3 episode set")
    U = [u for u in src["disp_3mm"][0] if u in pre]
    src["geometry_pre_on_3mmset"] = (U, {u: pre[u] for u in U}, {u: 0 for u in U}, False,
                                     "scene-geometry predictor of Paper B on the 3 mm m = 1 episode set (supplementary)")
    return {k: src[k] for k in SRC_ORDER if k in src}


def evidence(eps, uids, gbt, path=None):
    """{'stac_raw': {uid: STAC-Single per call}, 'all_gbt': {uid: frozen all_gbt per call}} (saved / loaded at path)."""
    if path is not None and path.exists():
        z = load_arrays(path)
        return {"stac_raw": z["stac_raw"], "all_gbt": z["all_gbt"]}
    stac = {u: np.asarray(FX.stac(eps[u]), float) for u in uids}
    ctx = SC.Ctx("seen", 99, None)
    sc = gbt.score([SC.strip(eps[u]) for u in uids], ctx)
    g = {}
    for u, s in zip(uids, sc):
        s = np.asarray(s, float)
        assert s.shape == (eps[u]["n_calls"],) and np.isfinite(s).all(), u
        g[u] = s
    out = {"stac_raw": stac, "all_gbt": g}
    if path is not None:
        save_arrays(path, out)
    return out


def save_arrays(path, named, extra=None):
    """named: {name: {uid: 1-d array}} over the SAME uid set; extra: {name: per-uid scalar dict or array}."""
    keys = sorted(next(iter(named.values())))
    out = {"keys": np.array(keys, dtype=str)}
    lens = None
    for n, d in named.items():
        arrs = [np.asarray(d[k], float) for k in keys]
        ln = np.array([len(a) for a in arrs], np.int64)
        assert lens is None or (ln == lens).all()
        lens = ln
        out[f"v_{n}"] = np.concatenate(arrs) if arrs else np.zeros(0)
    out["off"] = np.concatenate([[0], np.cumsum(lens)]).astype(np.int64)
    for n, d in (extra or {}).items():
        out[f"x_{n}"] = np.array([d[k] for k in keys]) if isinstance(d, dict) else np.asarray(d)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **out)
    os.replace(tmp, path)


def load_arrays(path):
    z = np.load(path, allow_pickle=False)
    keys = [str(k) for k in z["keys"]]
    off = z["off"]
    out = {}
    for f in z.files:
        if f.startswith("v_"):
            v = z[f]
            out[f[2:]] = {k: np.asarray(v[off[j]:off[j + 1]], float) for j, k in enumerate(keys)}
        elif f.startswith("x_"):
            out[f[2:]] = {k: z[f][j].item() if z[f].ndim == 1 else z[f][j] for j, k in enumerate(keys)}
    return out


def frozen_row_scores(eps, U, R, c, ev):
    """Frozen RIM row on episodes U: composed per-call score and prior-only score."""
    model = RM.RIM.from_config(c)
    if c["evidence"] == "stac":
        evid = {u: np.log1p(ev["stac_raw"][u] / c["stac_q"]) for u in U}
    else:
        evid = {u: ev["all_gbt"][u] for u in U}
    comp = {u: np.asarray(model.score(eps[u], R, evid[u]), float) for u in U}
    prior = {u: np.asarray(model.prior_only(eps[u], R), float) for u in U}
    pooled = sorted({eps[u]["task"] for u in U if eps[u]["task"] not in model.p})
    return comp, prior, pooled


def probe_refs(uids):
    """{name: {uid: per-call}} for the three probes: seed ensemble and seeds, from the rebuilt rep cache."""
    folds = {f"seen_{k}": None for k in range(5)}
    out = {}
    us = set(uids)
    for b in BASES:
        for which, nm in [("ens", b)] + [(f"s{s}", f"{b}_seed{s}") for s in SEEDS]:
            per_fold = EV.rep_probe_scores(b, folds, which)
            d = {u: np.asarray(s, float) for f in per_fold.values() for u, s in f.items() if u in us}
            assert len(d) == len(us), (nm, len(d), len(us))
            out[nm] = d
    return out


# ============================================================================================== metrics
def window_units(S, units, eps, q, probe):
    un = []
    for p in units:
        e_ = [eps[u] for u in p]
        v = MO.window([S[u] for u in p], MO.cut(e_, q)[0])
        un.append((EV.snap(v) if probe else v, e_))
    return un


def auroc(S, units, eps, q, bt, probe):
    return MO.stat(EV.same_task_blocks(window_units(S, units, eps, q, probe), q), "all", bt)


def seedmean_stat(sts):
    return dict(value=float(np.mean([s["value"] for s in sts])), pairs=sts[0]["pairs"],
                boot_scene=np.mean([s["boot_scene"] for s in sts], 0), boot_task=np.mean([s["boot_task"] for s in sts], 0))


def ref_stats(fun, refs):
    """fun(scores, probe) -> stat dict for every reference incl. seed means."""
    st = {}
    for rn, S in refs.items():
        st[rn] = fun(S, is_probe(rn))
    for b in BASES:
        ks = [f"{b}_seed{s}" for s in SEEDS]
        if all(k in st for k in ks):
            st[f"{b}_seedmean"] = seedmean_stat([st[k] for k in ks])
    return st


def diff_block(out, prefix, sv, srs):
    for rn in AUC_REFS:
        if rn not in srs:
            continue
        sr = srs[rn]
        out[f"{rn}_{prefix}"] = sr["value"]
        out[f"d_{rn}_{prefix}"] = sv["value"] - sr["value"]
        out[f"d_{rn}_{prefix}_scene"] = MO.interval(sv["boot_scene"] - sr["boot_scene"])
        out[f"d_{rn}_{prefix}_task"] = MO.interval(sv["boot_task"] - sr["boot_task"])


def scene_weights(U, eps):
    scene_task = {eps[u]["scene"]: eps[u]["task"] for u in U}
    bt = MO.Boot(scene_task)
    return bt, bt.scenes


def evaluate(eps, units, halves, comp, prior, D, refs, seed, curves=None, single_unit=True, keep_boot=False):
    """Frozen (or cross-fitted) RIM scores on the episodes of `units` (pairs inside a unit; one fitted model or one
    scoring fold per unit); halves: [(A, B)] per unit (alarms and frontier: parameters on one half, evaluation on the
    other, both directions). refs: {name: {uid: per-call}}; curves: {name: (C_task, C_scene)} frontier curves of 'rim'
    and the references (None: no frontier)."""
    U = [u for p in units for u in p]
    scene_task = {eps[u]["scene"]: eps[u]["task"] for u in U}
    bt = MO.Boot(scene_task)
    tasks_all = sorted(set(scene_task.values()))
    out = dict(n_eps=len(U), n_fail=int(sum(eps[u]["label"] for u in U)), n_scenes=len(scene_task),
               n_tasks=len(tasks_all), n_units=len(units), unit_sizes=[len(p) for p in units])
    boots = {}
    for tag, q in TAGS:
        S = prior if tag == "run0" else comp
        sv = auroc(S, units, eps, q, bt, False)
        out[tag], out[f"{tag}_pairs"] = sv["value"], sv["pairs"]
        out[f"{tag}_scene"], out[f"{tag}_task"] = MO.interval(sv["boot_scene"]), MO.interval(sv["boot_task"])
        boots[tag] = (sv["boot_scene"], sv["boot_task"])
        srs = ref_stats(lambda X, pr: auroc(X, units, eps, q, bt, pr), refs)
        diff_block(out, tag, sv, srs)
        if single_unit and len(units) > 1 and tag == "run25":
            sv1 = auroc(S, [U], eps, q, bt, False)
            out["run25_1unit"] = sv1["value"]
            srs1 = ref_stats(lambda X, pr: auroc(X, [U], eps, q, bt, pr), refs)
            o1 = {}
            diff_block(o1, "run25", sv1, srs1)
            out.update({k.replace("run25", "run25_1unit"): v for k, v in o1.items()})
    # pooled (paper) metric: all failure-success pairs of a unit, q .25, raw windows (e3_eval convention)
    pw = lambda X: [(MO.window([X[u] for u in p], MO.cut([eps[u] for u in p], 0.25)[0]), [eps[u] for u in p]) for p in units]  # noqa: E731
    pv = EV.pooled_stat(pw(comp), bt)
    out["paper"] = pv["value"]
    out["paper_scene"], out["paper_task"] = MO.interval(pv["boot_scene"]), MO.interval(pv["boot_task"])
    prs = ref_stats(lambda X, pr: EV.pooled_stat(pw(X), bt), refs)
    diff_block(out, "paper", pv, prs)
    # false-alarm spread (alpha .15, tau from one half's successes, alarms on the other, both directions, per unit)
    def far(X):
        hp = []
        for A, B in halves:
            a_ = ([X[u] for u in A], [eps[u] for u in A])
            b_ = ([X[u] for u in B], [eps[u] for u in B])
            hp += [(a_, b_), (b_, a_)]
        return {k: v for k, v in MO.alarms(hp).items()}
    out["alarms"] = far(comp)
    out["far_sd"], out["far_max"] = out["alarms"]["far_sd"], out["alarms"]["far_max"]
    out["alarms_refs"] = {rn: far(X) for rn, X in refs.items() if "_seed" not in rn}
    # rehearsal charge per draw (task draws: FR.draws_matrix as frontier.cell; scene draws: MO.Boot scenes in task)
    rec = SC.rec_of(eps, U)
    tasks = sorted({rec[i]["task_id"] for i in U})
    Wt = FR.draws_matrix(len(tasks), seed)
    Rt = np.array([sum(D[u] for u in U if eps[u]["task"] == t) for t in tasks], float)
    Ft = np.array([sum(eps[u]["n_calls"] for u in U if eps[u]["task"] == t and eps[u]["label"] == 1) for t in tasks], float)
    charge_t = 100 * (Wt @ Rt) / (Wt @ Ft)
    six = {g: j for j, g in enumerate(bt.scenes)}
    Rg, Fg = np.zeros(len(bt.scenes)), np.zeros(len(bt.scenes))
    for u in U:
        j = six[eps[u]["scene"]]
        Rg[j] += D[u]
        Fg[j] += eps[u]["n_calls"] * (eps[u]["label"] == 1)
    Ws = np.vstack([np.ones((1, len(bt.scenes))), bt.Wi])
    with np.errstate(invalid="ignore", divide="ignore"):
        charge_s = 100 * (Ws @ Rg) / (Ws @ Fg)
    out["charge_points"] = float(charge_t[0])
    out["rehearsal_calls_per_attempt"] = float(np.mean([D[u] for u in U]))
    if curves is not None:
        Cv_t, Cv_s = curves["rim"]
        out["fr_level_free"] = float(Cv_t[0].mean())
        out["fr_point_task_vs_scene_maxdiff"] = float(np.nanmax(np.abs(Cv_t[0] - Cv_s[0])))
        for rn in FR_REFS:
            if rn not in curves:
                continue
            Cr_t, Cr_s = curves[rn]
            free, ch = FR.summary(Cv_t, Cr_t), FR.summary(Cv_t - charge_t[:, None], Cr_t)
            free_s, ch_s = FR.summary(Cv_s, Cr_s), FR.summary(Cv_s - charge_s[:, None], Cr_s)
            for k in ("primary", "at5", "at10"):
                free[f"{k}_scene_ci"], ch[f"{k}_scene_ci"] = free_s[f"{k}_ci"], ch_s[f"{k}_ci"]
                free[f"{k}_task_ci"], ch[f"{k}_task_ci"] = free[f"{k}_ci"], ch[f"{k}_ci"]
            free["ref_level"] = float(Cr_t[0].mean())
            out[f"fr_free_vs_{rn}"], out[f"fr_charged_vs_{rn}"] = free, ch
            out[f"breakeven_vs_{rn}"] = (float(charge_t[0] / free["primary"]) if free["primary"] > 0 and charge_t[0] > 0
                                         else None)
    if keep_boot:
        out["_boots"] = boots
    return out


# ============================================================================================== frontier curves
_G = {}


def scene_tables(halves, rec, S, scene_ix):
    rule = "gate+X_global OR timer" if S is not None else "gate+timer"
    n = len(scene_ix)
    out = []
    for direction in (0, 1):
        units = []
        for j, (A, B) in enumerate(halves):
            sel, ev = (A, B) if direction == 0 else (B, A)
            units.append(dict(name=f"p{j}", train=sel, val=sel, test=ev))
        dets = {} if S is None else {"X": {u["name"]: {"val": [S[i] for i in u["val"]], "test": [S[i] for i in u["test"]]}
                                           for u in units}}
        St = DC._setting("e3", "seen", units, rec, dets)
        colix = {f"{u['name']}|{sp}": np.array([scene_ix[rec[i]["scene"]] for i in u[g]], dtype=int)
                 for u in units for sp, g in (("val_loo", "val"), ("test", "test"))}
        out.append((EV.candidates_cols(St, rule, units, colix, rec), EV.totals_cols(units, colix, rec, n)))
    return out


def curve_job(job):
    """job = (set_key, name): frontier curves (task draws, scene draws) of gate + timer (+ alarm on scores `name`)."""
    sk, name = job
    U, halves, seed = _G["sets"][sk]
    eps = _G["eps"]
    S = None if name == "gate_timer" else _G["scores"][(sk, name)] if (sk, name) in _G["scores"] else _G["scores"][name]
    rec = {i: dict(task_id=eps[i]["task"], label=int(eps[i]["label"]), length=int(eps[i]["n_calls"]), scene=eps[i]["scene"])
           for i in U}
    tasks = sorted({rec[i]["task_id"] for i in U})
    W = FR.draws_matrix(len(tasks), seed)
    Ct, cov, L0, S0 = FR.rule_curves(FR.tables("seen", halves, rec, S, S is not None, tasks), W)
    bt, scenes = scene_weights(U, eps)
    six = {g: j for j, g in enumerate(scenes)}
    Ws = np.vstack([np.ones((1, len(scenes))), bt.Wi])
    Cs, _, _, _ = FR.rule_curves(scene_tables(halves, rec, S, six), Ws)
    return sk, name, Ct, Cs, dict(loss=L0.tolist(), saved=S0.tolist(), coverage=float(cov[0]))


def compute_curves(jobs, log, nproc=N_PROC):
    res = {}
    t0 = time.time()
    if nproc > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(min(nproc, len(jobs))) as pool:
            for k, (sk, name, Ct, Cs, pts) in enumerate(pool.imap_unordered(curve_job, jobs)):
                res[(sk, name)] = (Ct, Cs, pts)
                if (k + 1) % 10 == 0 or k + 1 == len(jobs):
                    log(f"  frontier curves {k + 1} / {len(jobs)} ({time.time() - t0:.0f} s)")
    else:
        for j in jobs:
            sk, name, Ct, Cs, pts = curve_job(j)
            res[(sk, name)] = (Ct, Cs, pts)
    return res


def ref_curves(res, sk):
    """{ref: (C_task, C_scene)} for set sk incl. seed means (mean of the seeds' curves per draw)."""
    out = {}
    for (k, name), (Ct, Cs, _) in res.items():
        if k == sk and not name.startswith("row:"):
            out[name] = (Ct, Cs)
    for b in BASES:
        ks = [f"{b}_seed{s}" for s in SEEDS]
        if all(x in out for x in ks):
            out[f"{b}_seedmean"] = (np.mean([out[x][0] for x in ks], 0), np.mean([out[x][1] for x in ks], 0))
    return out


# ============================================================================================== units / halves
def units_halves(U, eps, unit_of):
    """Units = scoring folds (sorted); halves inside a unit: per task, the unit's scenes in init order alternately."""
    by = defaultdict(list)
    for u in U:
        by[unit_of[u]].append(u)
    names = sorted(by)
    units, halves = [], []
    for f in names:
        p = sorted(by[f])
        sc = defaultdict(set)
        for u in p:
            sc[eps[u]["task"]].add(eps[u]["scene"])
        h = {}
        for t, gs in sc.items():
            for j, g in enumerate(sorted(gs, key=lambda g: int(g.rsplit("|init", 1)[1]))):
                h[g] = j % 2
        units.append(p)
        halves.append(([u for u in p if h[eps[u]["scene"]] == 0], [u for u in p if h[eps[u]["scene"]] == 1]))
    return names, units, halves


# ============================================================================================== the R1 path
def r1_path(eps, inE, cfg, gbt, src, refs, unit_of, sdir, log, tag):
    """Frozen rows on the episodes of `src`, saving scores to sdir. Returns {row: result}."""
    allU = sorted({u for s in src.values() for u in s[0]})
    ev = evidence(eps, allU, gbt, sdir / "evidence.npz")
    log(f"{tag}: evidence ready for {len(allU)} episodes")
    if not (sdir / "references.npz").exists():
        save_arrays(sdir / "references.npz", {k: {u: refs[k][u] for u in allU} for k in refs})
    sets, rows, set_of = {}, {}, {}
    for i, sname in enumerate(SRC_ORDER):
        if sname not in src:
            continue
        U, R, D, priv, label = src[sname]
        U = sorted(U)
        if not U:
            continue
        sk = tuple(U)
        if sk not in set_of:
            set_of[sk] = f"set{len(set_of)}"
            names, units, halves = units_halves(U, eps, unit_of)
            sets[set_of[sk]] = dict(U=U, names=names, units=units, halves=halves, seed=MO.BOOT_SEED + 1100 + i, first=sname)
        for evn in EVIDENCES:
            ck = f"rim_{CFG_OF[sname]}_{evn}"
            c = cfg["rows"][ck]
            assert c["evidence"] == evn
            row = f"rim_{sname}_{evn}"
            p = sdir / f"row_{row}.npz"
            if p.exists():
                z = load_arrays(p)
                comp, prior = z["comp"], z["prior"]
                assert sorted(comp) == U, f"saved scores of {row} are not on the row's episodes"
                pooled = sorted({eps[u]["task"] for u in U if eps[u]["task"] not in c["task_prior"]})
                log(f"{tag}: {row} scores loaded (resume)")
            else:
                comp, prior, pooled = frozen_row_scores(eps, U, R, c, ev)
                reh = {u: (R[u][0] if isinstance(R[u], tuple) else float(R[u])) for u in U}
                save_arrays(p, {"comp": comp, "prior": prior},
                            extra={"reh_k_or_p": reh, "reh_m": {u: (R[u][1] if isinstance(R[u], tuple) else 0) for u in U},
                                   "reh_calls": {u: D[u] for u in U}})
            prim_src = PRIMARY_INHERIT.get(sname, sname)
            pb = cfg["primary_by_dev"].get(prim_src, {})
            rows[row] = dict(source=sname, evidence=evn, privileged=priv, label=label, config_row=ck, set=set_of[sk],
                             primary_same_task=(pb.get("same_task") == f"rim_{prim_src}_{evn}"),
                             primary_decision=(pb.get("decision") == f"rim_{prim_src}_{evn}"),
                             primary_inherited=(sname in PRIMARY_INHERIT), pooled_rate_tasks=pooled,
                             _comp=comp, _prior=prior, _D={u: D[u] for u in U})
    log(f"{tag}: {len(rows)} rows scored and saved; {len(sets)} episode sets")
    # frontier curves: every row's composed score + every reference per set
    scores = {}
    jobs = []
    for row, r in rows.items():
        if r["source"] in PANEL_ONLY:
            continue
        scores[(r["set"], f"row:{row}")] = r["_comp"]
        jobs.append((r["set"], f"row:{row}"))
    need = sorted({r["set"] for r in rows.values() if r["source"] not in PANEL_ONLY})
    for sk in need:
        for rn in refs:
            jobs.append((sk, rn))
        jobs.append((sk, "gate_timer"))
    _G.update(eps=eps, sets={k: (v["U"], v["halves"], v["seed"]) for k, v in sets.items()}, scores={**scores, **refs})
    log(f"{tag}: {len(jobs)} frontier curves ({N_PROC} workers)")
    cres = compute_curves(jobs, log)
    out = {}
    for row, r in rows.items():
        s = sets[r["set"]]
        curves = None
        if r["source"] not in PANEL_ONLY:
            curves = ref_curves(cres, r["set"])
            Ct, Cs, pts = cres[(r["set"], f"row:{row}")]
            curves["rim"] = (Ct, Cs)
        res = evaluate(eps, s["units"], s["halves"], r["_comp"], r["_prior"], r["_D"], refs, s["seed"], curves,
                       keep_boot=True)
        res["units"] = s["names"]
        res["tasks"] = sorted({eps[u]["task"] for u in s["U"]})
        if curves is not None:
            res["fr_points"] = pts
        out[row] = {k: v for k, v in r.items() if not k.startswith("_")} | res
        log(f"{tag}: {row} n={res['n_eps']} done")
    # paired row differences (same episodes, same bootstrap draws): Q46 (c) and the m = 2 analogue
    for a, b in (("disp_3mm_m3", "disp_3mm_m1_on_m3set"), ("disp_3mm_m2", "disp_3mm_m1_on_m2set")):
        for evn in EVIDENCES:
            ra, rb = out.get(f"rim_{a}_{evn}"), out.get(f"rim_{b}_{evn}")
            if not ra or not rb or ra["set"] != rb["set"]:
                continue
            for tg in ("run0", "run25", "run50"):
                (sa, ta), (sb, tb) = ra["_boots"][tg], rb["_boots"][tg]
                ra[f"d_{b}_{tg}"] = ra[tg] - rb[tg]
                ra[f"d_{b}_{tg}_scene"], ra[f"d_{b}_{tg}_task"] = MO.interval(sa - sb), MO.interval(ta - tb)
    for r in out.values():
        r.pop("_boots", None)
    return out, {k: {kk: vv for kk, vv in v.items() if kk not in ("U", "units", "halves")} | dict(n=len(v["U"]))
                 for k, v in sets.items()}


# ============================================================================================== Q46 / DR-R1
def inside(v, lo=None, hi=None):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return None
    return bool((lo is None or v >= lo) and (hi is None or v <= hi))


def registered(res):
    """DR-R1 conditions and Q46 (a)-(f) as numbers (no verdicts)."""
    g = lambda r, k: res.get(r, {}).get(k)  # noqa: E731
    dr, q = [], []
    for sname in ("disp_3mm", "disp_3mm_m2", "disp_3mm_m3"):
        for evn in EVIDENCES:
            r = f"rim_{sname}_{evn}"
            if r not in res:
                continue
            fc = g(r, "fr_charged_vs_actprobe") or {}
            ent = dict(row=r, primary=res[r]["primary_same_task"], inherited=res[r]["primary_inherited"])
            for rn in ("actprobe", "actprobe_seedmean", "safe_lstm", "safe_lstm_seedmean"):
                ci = g(r, f"d_{rn}_run25_task")
                ent[f"run25_minus_{rn}"] = dict(value=g(r, f"d_{rn}_run25"), task_ci=ci, scene_ci=g(r, f"d_{rn}_run25_scene"),
                                                above_zero=inside(g(r, f"d_{rn}_run25"), 0), task_ci_excludes_zero=(ci[0] > 0) if ci else None)
            for rn in ("actprobe", "actprobe_seedmean"):
                fc = g(r, f"fr_charged_vs_{rn}") or {}
                ff = g(r, f"fr_free_vs_{rn}") or {}
                ent[f"frontier_charged_vs_{rn}"] = dict(value=fc.get("primary"), task_ci=fc.get("primary_task_ci"),
                                                        scene_ci=fc.get("primary_scene_ci"),
                                                        task_ci_excludes_zero=(fc["primary_task_ci"][0] > 0) if fc else None,
                                                        scene_ci_excludes_zero=(fc["primary_scene_ci"][0] > 0) if fc else None)
                ent[f"frontier_free_vs_{rn}"] = dict(value=ff.get("primary"), task_ci=ff.get("primary_task_ci"),
                                                     scene_ci=ff.get("primary_scene_ci"))
            dr.append(ent)
    for evn in EVIDENCES:
        pri = lambda s: res.get(f"rim_{s}_{evn}", {}).get("primary_same_task")  # noqa: E731
        a = f"rim_exact_m1_{evn}"
        q.append(dict(part="(a)", row=a, primary=pri("exact_m1"), what="d run25 vs ActProbe (ens)", value=g(a, "d_actprobe_run25"),
                      task_ci=g(a, "d_actprobe_run25_task"), scene_ci=g(a, "d_actprobe_run25_scene"), range=">= 8",
                      inside=inside(g(a, "d_actprobe_run25"), 8), seedmean_value=g(a, "d_actprobe_seedmean_run25")))
        b = f"rim_disp_3mm_{evn}"
        v, ci = g(b, "d_actprobe_run25"), g(b, "d_actprobe_run25_task")
        q.append(dict(part="(b)", row=b, primary=pri("disp_3mm"), what="d run25 vs ActProbe (ens)", value=v, task_ci=ci,
                      scene_ci=g(b, "d_actprobe_run25_scene"), range="+2 to +7 and task interval excluding zero",
                      inside=(inside(v, 2, 7) and (ci[0] > 0 or ci[1] < 0)) if ci else None,
                      value_in_range=inside(v, 2, 7), task_ci_excludes_zero=(ci[0] > 0 or ci[1] < 0) if ci else None,
                      seedmean_value=g(b, "d_actprobe_seedmean_run25")))
        c = f"rim_disp_3mm_m3_{evn}"
        v = g(c, "d_disp_3mm_m1_on_m3set_run25")
        q.append(dict(part="(c)", row=c, primary=pri("disp_3mm_m3"), what="run25(m = 3) - run25(m = 1), same episodes",
                      value=v, task_ci=g(c, "d_disp_3mm_m1_on_m3set_run25_task"),
                      scene_ci=g(c, "d_disp_3mm_m1_on_m3set_run25_scene"), range=">= 2", inside=inside(v, 2),
                      m3=g(c, "run25"), m1=g(f"rim_disp_3mm_m1_on_m3set_{evn}", "run25")))
        v = g(c, "run0")
        q.append(dict(part="(d)", row=c, primary=pri("disp_3mm_m3"), what="run0 (prior only, q = 0)", value=v,
                      task_ci=g(c, "run0_task"), scene_ci=g(c, "run0_scene"), range="60 to 68", inside=inside(v, 60, 68),
                      refs_run0={rn: g(c, f"{rn}_run0") for rn in AUC_REFS}))
        for fr, lo, hi in (("free", 2, 8), ("charged", -2, 5)):
            f_ = g(c, f"fr_{fr}_vs_actprobe") or {}
            q.append(dict(part="(e)", row=c, primary=pri("disp_3mm_m3"), what=f"frontier {fr} vs gate + timer + ActProbe (ens)",
                          value=f_.get("primary"), task_ci=f_.get("primary_task_ci"), scene_ci=f_.get("primary_scene_ci"),
                          range=f"{lo:+d} to {hi:+d}", inside=inside(f_.get("primary"), lo, hi)))
        for geo, three in ((f"rim_geometry_pre_{evn}", f"rim_disp_3mm_{evn}"), (f"rim_geometry_pre_on_3mmset_{evn}", f"rim_disp_3mm_{evn}")):
            gv, tv = g(geo, "d_stac_single_run25"), g(three, "d_stac_single_run25")
            q.append(dict(part="(f)", row=f"{geo} vs {three}", primary=pri("disp_3mm"),
                          what="gain over STAC-Single at q .25: geometry prior vs one 3 mm rehearsal",
                          value=gv, three_mm=tv, threshold=(0.5 * tv) if tv is not None else None,
                          range="geometry < 0.5 x (3 mm gain)", inside=(gv < 0.5 * tv) if gv is not None and tv is not None else None,
                          same_episodes=("on_3mmset" in geo), geo_task_ci=g(geo, "d_stac_single_run25_task")))
    return dict(dr_r1=dr, q46=q)


# ============================================================================================== render
def F(x, s=True, nd=1):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if s else f"{x:.{nd}f}"


def CI(c):
    if not c or c[0] is None or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in c):
        return "[–]"
    return f"[{c[0]:+.1f}, {c[1]:+.1f}]"


def render(out, path, title="R1: frozen RIM on the locked LIBERO-10 scenes"):
    m = out["meta"]
    rows = out["rows"]
    L = [f"# {title}", "", f"[exp-R1] scripts/e3_eval_rim.py; token {m.get('token')}; started {m.get('started')}; finished "
         f"{m.get('finished')}; {m.get('seconds')} s. LOCKED-SCENE EVALUATION (one run)." if m.get("mode") == "run" else
         f"SELFTEST on DEVELOPMENT scenes (frozen config in-sample: NOT a result); {m.get('finished')}", "",
         "## Guards", ""] + [f"- {x}" for x in m.get("guards", [])] + [""]
    if m.get("checks"):
        L += ["| check | pass |", "|---|---|"] + [f"| {k} | {v} |" for k, v in m["checks"].items()] + [""]
    L += ["## Conventions", ""] + [f"- {x}" for x in m.get("conventions", [])] + [""]
    L += ["## Same-task still-running AUROC (pairs inside a scoring unit); differences on the same episodes [scene] [task]", "",
          "Rows marked P need a simulator copy of the scene; * = primary by development (configs/rim.json; (i) = inherited). "
          "run0 = prior only, before the first action.", "",
          "| row | P | * | eps (fail) / scenes / tasks | run0 | run25 [task] | run50 | d STAC run25 | d ActProbe ens run25 | "
          "d ActProbe seed-mean | d SAFE-LSTM ens | d SAFE-LSTM seed-mean | d SAFE-MLP ens | run25 1 unit (d AP) |",
          "|" + "---|" * 14]
    for n, r in rows.items():
        star = ("*" + ("(i)" if r.get("primary_inherited") else "")) if r.get("primary_same_task") else ""
        L.append(f"| {n} | {'P' if r['privileged'] else ''} | {star} | {r['n_eps']} ({r['n_fail']}) / {r['n_scenes']} / {r['n_tasks']} | "
                 f"{F(r['run0'], False)} | {F(r['run25'], False)} {CI(r['run25_task'])} | {F(r['run50'], False)} | "
                 + " | ".join(f"{F(r.get(f'd_{rn}_run25'))} {CI(r.get(f'd_{rn}_run25_scene'))} {CI(r.get(f'd_{rn}_run25_task'))}"
                              for rn in ("stac_single", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_lstm_seedmean", "safe_mlp"))
                 + f" | {F(r.get('run25_1unit'), False)} ({F(r.get('d_actprobe_run25_1unit'))}) |")
    L += ["", "### References on the same episodes (levels)", "",
          "| episode set (first row) | STAC run0 / run25 / run50 | ActProbe ens | ActProbe seed-mean | SAFE-LSTM ens | SAFE-LSTM seed-mean | SAFE-MLP ens |",
          "|---|---|---|---|---|---|---|"]
    seen = set()
    for n, r in rows.items():
        if r["set"] in seen:
            continue
        seen.add(r["set"])
        L.append(f"| {r['set']} ({n}, {r['n_eps']} eps) | " + " | ".join(
            " / ".join(F(r.get(f"{rn}_{t}"), False) for t in ("run0", "run25", "run50"))
            for rn in ("stac_single", "actprobe", "actprobe_seedmean", "safe_lstm", "safe_lstm_seedmean", "safe_mlp")) + " |")
    L += ["", "## run0 / run50 differences and the pooled metric", "",
          "| row | d STAC run0 | d ActProbe run0 | d STAC run50 [task] | d ActProbe run50 [task] | d SAFE-LSTM run50 | paper [task] | "
          "d paper STAC | d paper ActProbe | d paper SAFE-LSTM | far sd (STAC / AP / LSTM) | far max |", "|" + "---|" * 12]
    for n, r in rows.items():
        ar = r.get("alarms_refs", {})
        L.append(f"| {n} | {F(r.get('d_stac_single_run0'))} | {F(r.get('d_actprobe_run0'))} | {F(r.get('d_stac_single_run50'))} "
                 f"{CI(r.get('d_stac_single_run50_task'))} | {F(r.get('d_actprobe_run50'))} {CI(r.get('d_actprobe_run50_task'))} | "
                 f"{F(r.get('d_safe_lstm_run50'))} | {F(r['paper'], False)} {CI(r['paper_task'])} | {F(r.get('d_stac_single_paper'))} | "
                 f"{F(r.get('d_actprobe_paper'))} {CI(r.get('d_actprobe_paper_task'))} | {F(r.get('d_safe_lstm_paper'))} | "
                 f"{F(r['far_sd'], False)} ({F(ar.get('stac_single', {}).get('far_sd'), False)} / {F(ar.get('actprobe', {}).get('far_sd'), False)} / "
                 f"{F(ar.get('safe_lstm', {}).get('far_sd'), False)}) | {F(r['far_max'], False)} |")
    L += ["", "## Decision frontier (DR-M5): gate + timer + alarm on the composed score minus gate + timer + reference alarm, "
          "mean over realised loss 3-12 %, points; [task] [scene] intervals", "",
          "| row | level | vs ActProbe ens free | charged | vs ActProbe seed-mean free | charged | vs SAFE-LSTM ens free | charged | "
          "vs STAC free | charged | vs gate + timer free | charge | break-even x (vs AP / STAC) |", "|" + "---|" * 13]
    for n, r in rows.items():
        if "fr_free_vs_actprobe" not in r:
            continue
        cells = []
        for rn in ("actprobe", "actprobe_seedmean", "safe_lstm", "stac_single"):
            for k in ("free", "charged"):
                f_ = r.get(f"fr_{k}_vs_{rn}", {})
                cells.append(f"{F(f_.get('primary'))} {CI(f_.get('primary_task_ci'))} {CI(f_.get('primary_scene_ci'))}")
        gt = r.get("fr_free_vs_gate_timer", {})
        be = lambda rn: (f"{r[f'breakeven_vs_{rn}']:.1f}" if r.get(f"breakeven_vs_{rn}") else "–")  # noqa: E731
        L.append(f"| {n} | {F(r['fr_level_free'], False)} | " + " | ".join(cells) +
                 f" | {F(gt.get('primary'))} {CI(gt.get('primary_task_ci'))} | {r['charge_points']:.0f} | {be('actprobe')} / {be('stac_single')} |")
    if out.get("registered"):
        rg = out["registered"]
        L += ["", "## DR-R1 (3 mm) as numbers", "",
              "| row | * | run25 - ActProbe ens [task] | > 0 and task CI > 0 | run25 - SAFE-LSTM ens [task] | > 0 and task CI > 0 | "
              "frontier charged vs gate+timer+ActProbe [task] [scene] | task CI > 0 | scene CI > 0 | (seed-mean refs: AP / LSTM / frontier charged) |",
              "|" + "---|" * 10]
        for e in rg["dr_r1"]:
            a, s, f_ = e["run25_minus_actprobe"], e["run25_minus_safe_lstm"], e["frontier_charged_vs_actprobe"]
            am, sm, fm = e["run25_minus_actprobe_seedmean"], e["run25_minus_safe_lstm_seedmean"], e["frontier_charged_vs_actprobe_seedmean"]
            L.append(f"| {e['row']} | {'*' if e['primary'] else ''} | {F(a['value'])} {CI(a['task_ci'])} | {bool(a['above_zero']) and bool(a['task_ci_excludes_zero'])} | "
                     f"{F(s['value'])} {CI(s['task_ci'])} | {bool(s['above_zero']) and bool(s['task_ci_excludes_zero'])} | "
                     f"{F(f_['value'])} {CI(f_['task_ci'])} {CI(f_['scene_ci'])} | {f_['task_ci_excludes_zero']} | {f_['scene_ci_excludes_zero']} | "
                     f"{F(am['value'])} {CI(am['task_ci'])} / {F(sm['value'])} {CI(sm['task_ci'])} / {F(fm['value'])} {CI(fm['task_ci'])} |")
        L += ["", "## Q46 as numbers (registered range; inside / outside computed mechanically)", "",
              "| part | row | * | quantity | value | [task] | [scene] | registered | inside |", "|" + "---|" * 9]
        for e in rg["q46"]:
            extra = ""
            if e["part"] == "(f)":
                extra = f" (3 mm gain {F(e['three_mm'])}; half = {F(e['threshold'])})"
            if e["part"] == "(c)":
                extra = f" (m = 3 {F(e['m3'], False)}, m = 1 {F(e['m1'], False)})"
            L.append(f"| {e['part']} | {e['row']} | {'*' if e['primary'] else ''} | {e['what']}{extra} | {F(e['value'], e['part'] != '(d)')} | "
                     f"{CI(e.get('task_ci') or e.get('geo_task_ci'))} | {CI(e.get('scene_ci'))} | {e['range']} | {e['inside']} |")
    L += ["", "## Rows", ""]
    for n, r in rows.items():
        L.append(f"- {n}: {r['label']}; config row {r['config_row']}; units {r.get('units')} sizes {r.get('unit_sizes')}; "
                 f"tasks with the pooled rate (unseen-locked) {[t.split('/')[-1][:40] for t in r.get('pooled_rate_tasks', [])]}; "
                 f"rehearsal calls per attempt {r['rehearsal_calls_per_attempt']:.0f}")
    path.write_text("\n".join(L) + "\n")


def conventions():
    return [
        "Same-task still-running AUROC (src/method_own/metrics.py): window = running max over calls 0..ceil(q T_g)-1, "
        "pairs = failure x at-risk success of the same task, formed inside one scoring unit (the seen fold whose probe "
        "model scored the scene; the same units for RIM and every reference); run0 = q -> 0 (first call; RIM: prior only).",
        "Tie snapping at 1e-6 (EV.snap) of the learned probes' window scores (ActProbe, SAFE-MLP, SAFE-LSTM; seed ensemble "
        "and single seeds) over the evaluated episodes of a unit; RIM and STAC-Single unsnapped (round-7 e3_eval convention).",
        "Baselines: main = seed ensemble (mean of three seeds' per-call scores); seed mean = mean over seeds of the "
        "statistic per bootstrap draw (AUROC) or of the curves per draw (frontier).",
        "Intervals: 2,000 draws; scene-level = scenes resampled within task (pair weights w_g w_h, same scene w_g); "
        "task-level = tasks resampled with replacement (pair weight m_t) — one suite (LIBERO-10), so the panel bootstrap's "
        "'same task draw for every suite' issue does not arise; differences paired inside every draw.",
        "Pooled (paper) metric: all failure-success pairs inside a unit, q = .25, raw windows; RIM includes the task prior, "
        "the references do not (no Platt-with-prior row here).",
        "False-alarm spread: alpha .15, tau from one half's successes, alarms on the other half, both directions, per unit; "
        "sd over tasks with >= 5 successes.",
        "Frontier (DR-M5, src/method_own/frontier.py procedure): per unit two halves (per task, scenes in init order "
        "alternately; label-free), parameters on one half, evaluation on the other, both directions; primary = mean "
        "difference over realised loss 3-12 %; task-level draws = FR.draws_matrix (as e3_rim_dev), scene-level draws = "
        "MO.Boot scene weights on held-out sums by scene (as e3_eval.frontier_cell).",
        "CHARGED (e3_rim_dev convention): every evaluated attempt is preceded by its m rehearsal rollouts, each costing "
        "its own duration in policy calls at simulator real time, subtracted as failing time not saved (total rehearsal "
        "calls of all evaluated attempts / total failing calls, recomputed in every draw); reference uncharged; "
        "break-even speed-up = charge / free gain (point).",
        "Frozen parameters only (configs/rim.json, frozen 2026-11-20 12:15); unseen-locked tasks get the pooled rate; "
        "3 mm m = 3 uses the 3 mm m = 2 row; 10 mm (every scene, campaign4_valid) uses the 10 mm subset row; no 0.1 mm row "
        "exists in the frozen config.",
    ]


# ============================================================================================== main
def log_to(path):
    def log(msg):
        line = f"[{time.strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        if path:
            with open(path, "a") as fh:
                fh.write(line + "\n")
    return log


def dumps(o):
    return json.dumps(o, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else (None if x is None else str(x)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=None)
    ap.add_argument("--dry-run-guard", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    if a.selftest:
        return selftest()
    if a.render:
        out = json.loads((OUT / "RESULT.json").read_text())
        return render(out, OUT / "eval_rim.md")
    if not a.dry_run_guard:
        assert a.token, "THE run needs --token"
        assert not (OUT / "RESULT.json").exists(), "eval_rim/RESULT.json exists: R1 runs once"
    lock, devd, cfg, msgs, checks, resumed = guards(a.token, a.dry_run_guard)
    if a.dry_run_guard:
        print("DRY-RUN-GUARD (no locked episode read):")
        print("\n".join("  " + m for m in msgs))
        for k, v in checks.items():
            print(f"  [{'n/a (no --token)' if k == 'token = HEAD' and a.token is None else 'PASS' if v else 'FAIL'}] {k}")
        ok = all(v for k, v in checks.items() if k != "token = HEAD" or a.token is not None)
        print("ALL GUARDS PASS" if ok else "GUARD FAILURE")
        sys.exit(0 if ok else 1)
    bad = [k for k, v in checks.items() if not v]
    assert not bad, f"guards failed: {bad}"
    OUT.mkdir(parents=True, exist_ok=True)
    st = OUT / "RUN_STARTED.json"
    if not st.exists():
        st.write_text(dumps(dict(token=a.token, head=EV.head_commit(), started=time.strftime("%Y-%m-%d %H:%M:%S %Z"),
                                 pid=os.getpid(), guards=msgs, checks=checks)))
    started = json.loads(st.read_text())["started"]
    log = log_to(OUT / "run.log")
    log(f"THE run, token {a.token}{' (RESUMED: saved scores are loaded)' if resumed else ''}")
    locked = set(lock["locked_uids"])
    idx, _ = ST.index()
    l10 = [r["uid"] for r in idx if r["suite"] == "libero_10" and r["uid"] in locked]
    ST.set_lock([], name="none (R1 evaluation on the locked scenes)")
    eps = {u: ST.episode(u) for u in l10}
    inE, _ = RS.in_E(list(eps.values()))
    c4, c8, _ = RD.twin_records()
    c4v, _ = c4_valid(c4)
    pre, _ = RD.pre_prior()
    src = build_sources(eps, inE, c4, c4v, c8, pre)
    unit_of = rep_folds(l10)
    with open(RUN / cfg["all_gbt_pickle"], "rb") as fh:
        gbt = pickle.load(fh)
    allU = sorted({u for s in src.values() for u in s[0]})
    refs = probe_refs(allU)
    refs["stac_single"] = {u: np.asarray(FX.stac(eps[u]), float) for u in allU}
    sdir = OUT / "scores"
    # episode table (for re-derivation)
    sdir.mkdir(parents=True, exist_ok=True)
    with open(sdir / "episodes.tsv", "w") as fh:
        fh.write("uid\tcampaign\ttask\tinit\tseed\tscene\tin_E\tunit\tlabel\tn_calls\tlimit_calls\ttask_in_dev\n")
        tp = set(cfg["rows"]["rim_exact_m1_stac"]["task_prior"])
        for u in sorted(eps):
            e = eps[u]
            fh.write(f"{u}\t{e['campaign']}\t{e['task']}\t{e['init']}\t{e['seed']}\t{e['scene']}\t{int(bool(inE.get(u)))}\t"
                     f"{unit_of[u]}\t{int(e['label'])}\t{e['n_calls']}\t{e['limit_calls']}\t{int(e['task'] in tp)}\n")
    rows, sets = r1_path(eps, inE, cfg, gbt, src, refs, unit_of, sdir, log, "R1")
    out = dict(meta=dict(mode="run", token=a.token, head=EV.head_commit(), started=started,
                         finished=time.strftime("%Y-%m-%d %H:%M:%S %Z"), resumed=resumed, guards=msgs, checks=checks,
                         conventions=conventions(), frozen_config_md5=md5(CFG), all_gbt_md5=md5(RUN / cfg["all_gbt_pickle"]),
                         unseen_locked_tasks=sorted({eps[u]["task"] for u in l10} - set(cfg["rows"]["rim_exact_m1_stac"]["task_prior"])),
                         n_locked_l10=len(l10), sets=sets, seconds=round(time.time() - t0, 1),
                         earlier_reads="the locked LIBERO-10 episodes were read once on 2026-11-20 by the round-7 test "
                                       "evaluation of other variants (results/method_own/eval/); no RIM number was computed "
                                       "on them before this run; configs/rim.json was frozen before that read"),
               rows=rows)
    out["registered"] = registered(rows)
    (OUT / "RESULT.json").write_text(dumps(out))
    render(out, OUT / "eval_rim.md")
    log(f"written {OUT / 'RESULT.json'} md5 {md5(OUT / 'RESULT.json')} ({time.time() - t0:.0f} s)")


# ============================================================================================== selftest
def selftest():
    t0 = time.time()
    SCR.mkdir(parents=True, exist_ok=True)
    log = log_to(None)
    dev = json.loads((RUN / "results/method_own/rim_dev.json").read_text())["rows"]
    cfg = json.loads(CFG.read_text())
    lock, devd, rows, eps_all = SC.load_dev(RUN / "cache/e3/protocol", SC.SUITES)
    eps = {u: e for u, e in eps_all.items() if e["suite"] == "libero_10"}
    inE, _ = RS.in_E(list(eps.values()))
    c4, c8, _ = RD.twin_records()
    c4v, _ = c4_valid(c4)
    pre, _ = RD.pre_prior()
    # ---------------- (A) exact reproduction of the development cross-fit through evaluate()
    c8_dev = c8_records(DEV_C8_CUTOFF)
    log(f"(A) campaign-8 records before the development run: {len(c8_dev)} (dev run saw 367)")
    srcA = RD.sources(eps, inE, c4, c8_dev, pre)
    ev, gbt_new, frozen_fit_ev, stac_q_all = RD.evidences(rows, eps_all, inE)
    log(f"(A) development evidence re-fitted ({time.time() - t0:.0f} s)")
    resA, cmpA, params = {}, {}, {}
    jobs, scoresA, setsA, meta = [], {}, {}, {}
    for i, (sname, (U, R, D, priv, label)) in enumerate(srcA.items()):
        parts = [[u for u in U if rows[u]["part_seen"] == j] for j in (0, 1)]
        halves = [([u for u in p if rows[u]["half_seen"] == 0], [u for u in p if rows[u]["half_seen"] == 1]) for p in parts]
        seed = MO.BOOT_SEED + 700 + i
        setsA[sname] = (U, halves, seed)
        for evn in EVIDENCES:
            comp, prior = {}, {}
            for j in (0, 1):
                fit = [eps[u] for u in parts[1 - j]]
                m = RM.RIM().fit(fit, R, {u: ev[evn][j][0][u] for u in parts[1 - j]})
                for u in parts[j]:
                    comp[u] = m.score(eps[u], R, ev[evn][j][1][u])
                    prior[u] = m.prior_only(eps[u], R)
            name = f"rim_{sname}_{evn}"
            scoresA[(sname, name)] = comp
            jobs.append((sname, name))
            meta[name] = (sname, parts, halves, comp, prior, D, U, seed)
            # frozen parameters re-fitted from the same development data (as e3_rim_dev.main)
            evid = ({u: np.log1p(FX.stac(eps[u]) / stac_q_all) for u in U} if evn == "stac" else {u: frozen_fit_ev[u] for u in U})
            mf = RM.RIM().fit([eps[u] for u in U], R, evid)
            if name in cfg["rows"]:
                c = cfg["rows"][name]
                params[name] = dict(kappa=(mf.kappa, c["kappa"]), a=(mf.a, c["a"]), b=(mf.b, c["b"]), c=(mf.c, c["c"]))
        stac = {u: np.asarray(FX.stac(eps[u]), float) for u in U}
        scoresA[(sname, "stac_single")] = stac
        jobs += [(sname, "stac_single"), (sname, "gate_timer")]
    _G.update(eps=eps, sets=setsA, scores=scoresA)
    cres = compute_curves(jobs, log)
    worst = {}
    for name, (sname, parts, halves, comp, prior, D, U, seed) in meta.items():
        curves = {"rim": cres[(sname, name)][:2], "stac_single": cres[(sname, "stac_single")][:2],
                  "gate_timer": cres[(sname, "gate_timer")][:2]}
        r = evaluate(eps, parts, halves, comp, prior, D, {"stac_single": scoresA[(sname, "stac_single")]}, seed, curves,
                     single_unit=False)
        resA[name] = r
        d = dev[name]
        pairs = [("n_eps", r["n_eps"], d["n_eps"]), ("n_fail", r["n_fail"], d["n_fail"]), ("n_scenes", r["n_scenes"], d["n_scenes"]),
                 ("run0", r["run0"], d["run0"]), ("run25", r["run25"], d["run25"]), ("run50", r["run50"], d["run50"]),
                 ("stac_run25", r["stac_single_run25"], d["stac_run25"]), ("d_run25", r["d_stac_single_run25"], d["d_run25"]),
                 ("d_run25_scene_lo", r["d_stac_single_run25_scene"][0], d["d_run25_scene"][0]),
                 ("d_run25_task_hi", r["d_stac_single_run25_task"][1], d["d_run25_task"][1]),
                 ("d_run50", r["d_stac_single_run50"], d["d_run50"]), ("paper", r["paper"], d["paper"]),
                 ("stac_paper", r["stac_single_paper"], d["stac_paper"]), ("far_sd", r["far_sd"], d["far_sd"]),
                 ("fr_free", r["fr_free_vs_stac_single"]["primary"], d["fr_free"]["primary"]),
                 ("fr_free_lo", r["fr_free_vs_stac_single"]["primary_task_ci"][0], d["fr_free"]["primary_ci"][0]),
                 ("fr_free_at10", r["fr_free_vs_stac_single"]["at10"], d["fr_free"]["at10"]),
                 ("fr_charged", r["fr_charged_vs_stac_single"]["primary"], d["fr_charged"]["primary"]),
                 ("fr_charged_hi", r["fr_charged_vs_stac_single"]["primary_task_ci"][1], d["fr_charged"]["primary_ci"][1]),
                 ("charge", r["charge_points"], d["charge_points"]),
                 ("breakeven", r["breakeven_vs_stac_single"] or 0.0, d["breakeven_speedup"] or 0.0),
                 ("task_vs_scene_point", r["fr_point_task_vs_scene_maxdiff"], 0.0)]
        cmpA[name] = {k: (x, y, abs(x - y) if isinstance(x, (int, float)) and isinstance(y, (int, float)) else None) for k, x, y in pairs}
        worst[name] = max(v[2] for v in cmpA[name].values() if v[2] is not None and math.isfinite(v[2]))
        log(f"(A) {name}: max |this - rim_dev.json| = {worst[name]:.2e}")
    # frozen all_gbt: re-trained model vs the pickle on a few development episodes
    with open(RUN / cfg["all_gbt_pickle"], "rb") as fh:
        gbt = pickle.load(fh)
    probe = sorted(eps)[:40]
    ctx = SC.Ctx("seen", 99, None)
    g1 = gbt.score([SC.strip(eps[u]) for u in probe], ctx)
    g2 = gbt_new.score([SC.strip(eps[u]) for u in probe], ctx)
    gdiff = float(max(np.max(np.abs(np.asarray(x) - np.asarray(y))) for x, y in zip(g1, g2)))
    pdiff = {n: max(abs((v[0] or 0) - (v[1] or 0)) for v in p.values()) for n, p in params.items()}
    log(f"(A) re-fitted frozen parameters vs rim.json: max |diff| {max(pdiff.values()):.2e}; all_gbt re-trained vs pickle {gdiff:.2e}")
    # ---------------- (B) frozen config through the R1 path on development scenes (in-sample; not a result)
    srcB = build_sources(eps, inE, c4, c4v, c8, pre)
    allU = sorted({u for s in srcB.values() for u in s[0]})
    refs = probe_refs(allU)
    refs["stac_single"] = {u: np.asarray(FX.stac(eps[u]), float) for u in allU}
    unit_of = rep_folds(allU)
    sdir = SCR / "selftest_scores"
    for p in sdir.glob("*.npz"):
        p.unlink()
    rowsB, setsB = r1_path(eps, inE, cfg, gbt, srcB, refs, unit_of, sdir, log, "(B)")
    assert ST.denied_count() == 0
    # (B) resume path: reload the saved scores of one row and check identity
    zz = load_arrays(sdir / "row_rim_disp_3mm_all_gbt.npz")
    ev2 = load_arrays(sdir / "evidence.npz")
    U3 = sorted(srcB["disp_3mm"][0])
    c3, p3, _ = frozen_row_scores(eps, U3, srcB["disp_3mm"][1], cfg["rows"]["rim_disp_3mm_all_gbt"],
                                  {"stac_raw": ev2["stac_raw"], "all_gbt": ev2["all_gbt"]})
    rdiff = max(float(np.max(np.abs(c3[u] - zz["comp"][u]))) for u in U3)
    outB = dict(meta=dict(mode="selftest", finished=time.strftime("%Y-%m-%d %H:%M:%S %Z"), guards=["selftest (development scenes)"],
                          conventions=conventions(), sets=setsB, seconds=round(time.time() - t0, 1)), rows=rowsB)
    outB["registered"] = registered(rowsB)
    res = dict(A=dict(results=resA, compare=cmpA, worst=worst, params=params, param_maxdiff=pdiff, gbt_pickle_vs_retrained=gdiff,
                      c8_dev_records=len(c8_dev)), B=outB, B_resume_maxdiff=rdiff, seconds=round(time.time() - t0, 1))
    (SCR / "selftest.json").write_text(dumps(res))
    render(outB, SCR / "selftest_B.md", title="SELFTEST (B): frozen RIM on DEVELOPMENT scenes (in-sample, NOT a result)")
    bad = {n: w for n, w in worst.items() if w > 1e-6}
    log(f"(A) rows reproduced exactly (max diff <= 1e-6): {len(worst) - len(bad)} of {len(worst)}; not: {bad}")
    log(f"(B) {len(rowsB)} rows; resume reload max diff {rdiff:.2e}; 0 locked reads; scratch/r1/selftest.json, selftest_B.md "
        f"({time.time() - t0:.0f} s)")
    assert not bad, f"selftest (A): rows not reproduced: {bad}"
    assert rdiff < 1e-12
    print("SELFTEST OK")


if __name__ == "__main__":
    main()
