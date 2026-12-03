"""F2: event timelines + failure taxonomy for every finished campaign episode.

  python scripts/own_label_failures.py [--workers 3] [--version 2]

--version 3 (default, [exp-Ft]): rules of apdata.events (v3: fixture_collision, grasp slip), replay_v3 (adds
  object-fixture support contacts at t = 0), outputs *_v3.  --version 2: frozen v2 rules (apdata.events_v2), replay_v2,
  outputs *_v2.  --version 1: frozen v1 rules (apdata.events_v1), replay_v1, outputs *_v1.

A (incremental, MuJoCo, no rendering): replay every new episode's logged states (apdata.replay) ->
  results/own/replay_v1/<bench>/<episode>.npz  (+ _static/<task>.json per task)
B (incremental): event timeline (apdata.events.timeline) -> results/own/timeline_v1/<bench>/<episode>.json
C (always, all episodes): per-task stats from successes, labels -> results/own/labels_v1.jsonl, labels_v1.md
Deadline-based t_fail values depend on the slowest successful episode of the task, so C is recomputed on every run.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apdata import common as C  # noqa: E402
from apdata import events as EV  # noqa: E402  (rebound to events_v1 by --version 1)

REPLAY_VERSION = 3
V = 3
import hashlib  # noqa: E402


def _tl_version(mod):
    # timelines are recomputed whenever the rules module changes (version string carries its md5)
    return f"{V}-" + hashlib.md5(Path(mod.__file__).read_bytes()).hexdigest()[:10]


TIMELINE_VERSION = _tl_version(EV)


def set_version(v: int):
    """1: frozen v1 rules (events_v1, replay_v1); 2: frozen v2 rules (events_v2, replay_v2); 3: current (events)."""
    global EV, REPLAY_VERSION, TIMELINE_VERSION, V
    V = v
    if v == 1:
        from apdata import events_v1 as EV1
        EV, REPLAY_VERSION, TIMELINE_VERSION = EV1, 1, 2
    else:
        if v == 2:
            from apdata import events_v2 as EV2
            EV = EV2
        REPLAY_VERSION = v
        TIMELINE_VERSION = _tl_version(EV)
    C.REPLAY = C.OUT / f"replay_v{v}"
    C.TIMELINE = C.OUT / f"timeline_v{v}"


def rp_path(rec):
    return C.REPLAY / rec["bench"] / (C.stem(rec) + ".npz")


def static_path(rec):
    return C.REPLAY / rec["bench"] / "_static" / (C.task_short(rec["task"]) + ".json")


def tl_path(rec):
    return C.TIMELINE / rec["bench"] / (C.stem(rec) + ".json")


def replay_task(args):
    """Replay all given episodes of one task in one process."""
    camp, recs = args
    from apdata.replay import TaskReplayer

    done, errs = 0, []
    rpl = None
    try:
        for rec in recs:
            try:
                with np.load(camp / rec["file"], allow_pickle=False) as z:
                    m = json.loads(str(z["meta_json"]))
                    if rpl is None:
                        rpl = TaskReplayer(m["bddl"], m["goal"])
                        sp = static_path(rec)
                        sp.parent.mkdir(parents=True, exist_ok=True)
                        info = rpl.static_info()
                        info["version"] = REPLAY_VERSION
                        C.atomic_write_text(sp, json.dumps(info))
                    out = rpl.eval_episode(z)
                p = rp_path(rec)
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_name(p.name + ".tmp.npz")
                np.savez_compressed(tmp, version=REPLAY_VERSION, **{k: np.asarray(v) for k, v in out.items()})
                os.replace(tmp, p)
                done += 1
            except Exception:
                errs.append(dict(key=rec["key"], error=traceback.format_exc().strip().splitlines()[-1]))
    finally:
        if rpl is not None:
            rpl.close()
    return done, errs


def timeline_one(args):
    camp, rec = args
    try:
        info = json.loads(static_path(rec).read_text())
        with np.load(rp_path(rec), allow_pickle=False) as r, np.load(camp / rec["file"], allow_pickle=False) as z:
            rp = {k: r[k] for k in r.files}
            m = json.loads(str(z["meta_json"]))
            meta = dict(key=rec["key"], bench=rec["bench"], task=rec["task"], task_id=rec["task_id"], seed=rec["seed"],
                        init=rec["init"], success=bool(rec["success"]), max_steps=m["max_steps"],
                        n_calls=rec["n_calls"], instruction=m["instruction"])
            tl = EV.timeline(meta, z, rp, info)
        tl["version"] = TIMELINE_VERSION
        p = tl_path(rec)
        p.parent.mkdir(parents=True, exist_ok=True)
        C.atomic_write_text(p, json.dumps(tl))
        return rec["key"], None
    except Exception:
        return rec["key"], traceback.format_exc().strip().splitlines()[-1]


def _tl_ok(rec):
    p = tl_path(rec)
    if not p.exists():
        return False
    try:
        return json.loads(p.read_text()).get("version") == TIMELINE_VERSION and \
            p.stat().st_mtime >= rp_path(rec).stat().st_mtime
    except Exception:
        return False


def fmt_table(rows, cols, header):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(r.get(c, "")) for c in cols) + " |\n"
    return s


def report(labels, tls, stats, failures, out_md: Path):
    L = labels
    fails = [x for x in L if not x["success"]]
    tasks = sorted({x["task"] for x in L}, key=lambda t: (C.BENCH_ORDER.index(next(x["bench"] for x in L if x["task"] == t)), t))
    types_present = [t for t in EV.TYPES if any(x["type"] == t for x in fails)]
    md = [f"# Failure taxonomy v{V} (own SmolVLA nominal campaign)\n\nBuilt {time.strftime('%Y-%m-%d %H:%M')} by "
          f"scripts/own_label_failures.py from {len(L)} finished episodes ({len(fails)} failures). Labels: "
          f"results/own/labels_v{V}.jsonl; timelines: results/own/timeline_v{V}/. Counts grow with the campaign; deadlines "
          f"(t_fail of no_engage / grasp_fail / articulation_fail / slow / other) are recomputed from the slowest "
          f"successful episode of each task on every run.\n"]
    # ---- predicate verification
    md.append("## Predicate verification (replayed logged states vs logged `cond`)\n")
    vr = []
    for b in C.BENCH_ORDER:
        tb = [t for t in tls if t["bench"] == b]
        if not tb:
            continue
        for succ in (True, False):
            x = [t for t in tb if t["success"] == succ]
            if not x:
                continue
            vr.append(dict(b=b, o="success" if succ else "failure", n=len(x), steps=sum(t["T"] for t in x),
                           mm=sum(t["replay"]["cond_mismatch"] for t in x),
                           mme=sum(t["replay"]["cond_mismatch"] > 0 for t in x),
                           pe=sum(sum(t["replay"]["pred_errors"]) for t in x),
                           ta=f"{np.mean([t['replay']['touch_agree'] for t in x]):.4f}",
                           tmin=f"{min(t['replay']['touch_agree'] for t in x):.4f}"))
    md.append(fmt_table(vr, ["b", "o", "n", "steps", "mm", "mme", "pe", "ta", "tmin"],
                        ["suite", "outcome", "episodes", "steps", "steps where AND(predicates) != cond",
                         "episodes with any mismatch", "predicate eval errors", "mean touch agreement",
                         "min touch agreement"]))
    md.append("\nTouch agreement = fraction of (step, object) cells where the replayed gripper contact (mj_forward on the "
              "logged state) equals the campaign's logged contact flag (taken right after env.step).\n")
    # ---- predicate structure per task
    md.append("\n## Goal predicates per task\n")
    pr = []
    for t in tasks:
        x = next(tl for tl in tls if tl["task"] == t)
        st = stats[t]
        pr.append(dict(t=C.task_short(t)[:70], n=st["n"], s=st["n_success"], P=x["n_preds"],
                       p="; ".join(p["text"] + (" [holds at start in %d/%d eps]" % (
                           sum(tl["preds"][i]["held_at_start"] for tl in tls if tl["task"] == t), st["n"])
                           if any(tl["preds"][i]["held_at_start"] for tl in tls if tl["task"] == t) else "")
                                   for i, p in enumerate(x["preds"])),
                       o=",".join(f"P{i + 1}" for i in st["pred_order"]),
                       d="/".join(str(v) for v in st["D_pred"])))
    md.append(fmt_table(pr, ["t", "n", "s", "P", "p", "o", "d"],
                        ["task", "eps", "succ", "#pred", "predicates (BDDL order P1..)", "typical order",
                         "slowest-success first-hold step per pred"]))
    # ---- type table
    md.append("\n## Failure type x task (failed episodes; last col = successes)\n")
    rows = []
    for t in tasks:
        f = [x for x in fails if x["task"] == t]
        r = dict(task=C.task_short(t)[:60], n=sum(x["task"] == t for x in L), F=len(f))
        cnt = Counter(x["type"] for x in f)
        for ty in types_present:
            r[ty] = cnt.get(ty, 0) or ""
        r["succ"] = sum(x["task"] == t and x["success"] for x in L)
        rows.append(r)
    tot = dict(task="**total**", n=len(L), F=len(fails), succ=sum(x["success"] for x in L))
    cnt = Counter(x["type"] for x in fails)
    for ty in types_present:
        tot[ty] = cnt.get(ty, 0)
    rows.append(tot)
    md.append(fmt_table(rows, ["task", "n", "F"] + types_present + ["succ"], ["task", "eps", "fail"] + types_present + ["succ"]))
    n_other = cnt.get("other", 0)
    md.append(f"\n**other: {n_other} / {len(fails)} failures ({100 * n_other / max(1, len(fails)):.1f} %).**\n")
    # ---- subtypes
    md.append("\n## Sub-types and flags\n")
    sub = Counter((x["type"], x["detail"].get("sub", "")) for x in fails)
    md.append(fmt_table([dict(t=a, s=b or "-", n=n) for (a, b), n in sorted(sub.items())], ["t", "s", "n"],
                        ["type", "sub-type", "n"]))
    flag_rows = []
    for ty in types_present:
        f = [x for x in fails if x["type"] == ty]
        flag_rows.append(dict(t=ty, n=len(f), st=sum(x["ends_in_stall"] for x in f), sl=sum(x.get("slow_flag", False) for x in f),
                              g=f"{np.median([x['gripper_switches'] for x in f]):.0f}"))
    s_ = [x for x in L if x["success"]]
    if s_:
        flag_rows.append(dict(t="success", n=len(s_), st=sum(x["ends_in_stall"] for x in s_), sl="",
                              g=f"{np.median([x['gripper_switches'] for x in s_]):.0f}"))
    md.append("\n" + fmt_table(flag_rows, ["t", "n", "st", "sl", "g"],
                               ["type", "n", "ends in stall (>=100 steps)", "slow flag (milestone in last 10 % of limit)",
                                "median gripper switches"]))
    # ---- stage
    md.append("\n## Stage (number of goal predicates holding at the end) of failures\n")
    srows = []
    for t in tasks:
        f = [x for x in fails if x["task"] == t]
        if not f:
            continue
        c = Counter(x["stage"] for x in f)
        P = f[0]["n_preds"]
        r = dict(task=C.task_short(t)[:60], P=P)
        for k in range(4):
            r[f"s{k}"] = c.get(k, "") if k <= P else "-"
        srows.append(r)
    md.append(fmt_table(srows, ["task", "P", "s0", "s1", "s2", "s3"], ["task", "#pred", "stage 0", "1", "2", "3"]))
    st_ty = Counter((x["type"], x["stage"]) for x in fails)
    md.append("\nType x stage: " + ", ".join(f"{a}/s{b}: {n}" for (a, b), n in sorted(st_ty.items())) + "\n")
    # ---- t_fail
    md.append("\n## t_fail relative to the step limit (t_fail / max_steps)\n")
    q_rows = []
    bins = np.linspace(0, 1, 11)
    for ty in types_present + ["ALL"]:
        f = [x for x in fails if (x["type"] == ty or ty == "ALL")]
        v = np.array([x["t_fail"] / x["max_steps"] for x in f])
        h = np.histogram(np.clip(v, 0, 0.9999), bins)[0]
        nb = Counter(x["t_fail_basis"].split(":")[0] for x in f)
        q_rows.append(dict(t=ty, n=len(f), q=" / ".join(f"{q:.2f}" for q in np.quantile(v, [0, .25, .5, .75, 1])),
                           h=" ".join(str(int(c)) for c in h),
                           b="; ".join(f"{k} ({n})" for k, n in nb.most_common())))
    md.append(fmt_table(q_rows, ["t", "n", "q", "h", "b"],
                        ["type", "n", "min / q25 / median / q75 / max", "histogram, 10 bins of 0.1", "t_fail basis"]))
    # ---- misplace distances
    mp = [x for x in fails if x["type"] == "misplace"]
    if mp:
        md.append("\n## misplace: final xy distance subject -> target reference (cm)\n")
        md.append(", ".join(f"{C.task_short(x['task'])[:25]}/init{x['init']}: {100 * x['detail']['final_dist_xy']:.1f}"
                            for x in mp) + "\n")
    # ---- deadlines
    md.append("\n## Task stats from successes (deadlines = slowest successful episode)\n")
    drows = [dict(t=C.task_short(t)[:60], s=stats[t]["n_success"], e=stats[t]["D_engage"],
                  l="; ".join(f"{k} {v}" for k, v in stats[t]["D_lift"].items()),
                  r="; ".join(f"{k} {v if v is None else round(v, 2)}" for k, v in stats[t]["lift_rate_success"].items()))
             for t in tasks]
    md.append(fmt_table(drows, ["t", "s", "e", "l", "r"],
                        ["task", "succ", "D_engage", "D_lift per subject", "lift rate in successes"]))
    if failures:
        md.append(f"\n## Processing failures\n\n{json.dumps(failures, indent=1)}\n")
    md.append("\n## Rules\n\n" + EV.__doc__.split("Definitions")[1].replace("(constants below):", "") + "\n" +
              (getattr(EV, "label_core", EV.label).__doc__ + ("\n" + EV.label.__doc__ if hasattr(EV, "label_core") else "")) + "\n\nConstants: " + ", ".join(f"{k}={getattr(EV, k)}" for k in ["LIFT", "GAP", "DROP_WIN", "DROP_DZ", "PUSH", "STALL_V", "STALL_MIN", "STALL_END", "SMOOTH", "PRED_GAP", "PRED_MIN"]) + " (metres / steps; STALL_V in m per step)."
              "\n\nt_fail: no_engage = slowest success's first engagement; wrong_object = the first non-goal engagement (or lift); "
              "undone = step after the focus predicate last held; articulation_fail / slow / other = slowest success's "
              "first hold of the focus predicate; grasp_fail = slowest success's first lift of the subject; "
              "lost_object = first drop; misplace = last release; stall = start of the final stall. Deadlines are "
              "clipped to T-1; without any success in the task the step limit is used.\n")
    C.atomic_write_text(out_md, "\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", default=str(C.CAMPAIGN))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--version", type=int, default=3, choices=[1, 2, 3])
    args = ap.parse_args()
    set_version(args.version)
    camp = Path(args.campaign)
    t0 = time.time()
    recs, crashed = C.read_records(camp)
    failures = []
    # ---- A replay
    todo = [r for r in recs if not rp_path(r).exists() or not static_path(r).exists()]
    by_task = defaultdict(list)
    for r in todo:
        by_task[r["task"]].append(r)
    jobs = []
    for t, rs in by_task.items():  # split big tasks so that 3 workers stay busy
        for i in range(0, len(rs), 60):
            jobs.append((camp, rs[i:i + 60]))
    print(f"[{time.strftime('%H:%M:%S')}] replay: {len(todo)} new episodes in {len(jobs)} jobs", flush=True)
    if jobs:
        with Pool(max(1, min(3, args.workers))) as pool:
            for n, errs in pool.imap_unordered(replay_task, jobs):
                failures += [dict(stage="replay", **e) for e in errs]
    print(f"[{time.strftime('%H:%M:%S')}] replay done ({time.time() - t0:.0f}s), {len(failures)} errors", flush=True)
    # ---- B timelines
    ok = [r for r in recs if rp_path(r).exists() and static_path(r).exists()]
    todo = [r for r in ok if not _tl_ok(r)]
    if todo:
        with Pool(max(1, min(3, args.workers))) as pool:
            for key, err in pool.imap_unordered(timeline_one, [(camp, r) for r in todo], chunksize=8):
                if err:
                    failures.append(dict(stage="timeline", key=key, error=err))
    print(f"[{time.strftime('%H:%M:%S')}] timelines: {len(todo)} new ({time.time() - t0:.0f}s)", flush=True)
    # ---- C labels
    tls = []
    for r in ok:
        p = tl_path(r)
        if p.exists():
            tls.append(json.loads(p.read_text()))
    stats = EV.task_stats(tls)
    labels = [EV.label(tl, stats[tl["task"]]) for tl in tls]
    order = {b: i for i, b in enumerate(C.BENCH_ORDER)}
    labels.sort(key=lambda x: (order.get(x["bench"], 9), x["seed"], x["task"], x["init"]))
    C.atomic_write_text(C.OUT / f"labels_v{V}.jsonl", "\n".join(json.dumps(x) for x in labels) + "\n")
    C.atomic_write_text(C.OUT / f"task_stats_v{V}.json", json.dumps(stats, indent=1))
    report(labels, tls, stats, failures, C.OUT / f"labels_v{V}.md")
    cnt = Counter(x["type"] for x in labels)
    print(f"[{time.strftime('%H:%M:%S')}] {len(labels)} labels: {dict(cnt)}; processing failures {len(failures)}; "
          f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
