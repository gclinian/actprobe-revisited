"""[exp-E3] Build the development protocol (lock + inner 2-fold parts + halves), write the split facts, show the guard.

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_protocol.py [--dry]

--dry (partial valid sets): protocol -> cache/e3/protocol_dry/, facts -> results/method_own/dry/e3_split_facts.md
(first line PARTIAL DATA), guard demo -> logs/method_own/e3_lock_guard_demo_dry.log.
Without --dry: refuses unless both valid sets are complete; protocol -> cache/e3/protocol/ (+ a copy of lock.json /
dev.json md5 in results/method_own/e3_split_facts.md).
Also checks the copied fold construction against fold files written by the real scripts/ownaudit_folds.py when
--audit-folds DIR is given (e.g. the G0B overlay's dry run on the same valid keys).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import protocol as PR  # noqa: E402
from method_own import store as ST  # noqa: E402
from method_own import valid as VD  # noqa: E402
from method_own import folds as FO  # noqa: E402


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--audit-folds", default=None)
    a = ap.parse_args()
    complete = all(VD.valid_info(c)["complete"] for c in (1, 2))
    if not a.dry and not complete:
        raise SystemExit("valid sets incomplete: run with --dry (outputs labelled PARTIAL) or wait")
    pdir = RUN / ("cache/e3/protocol_dry" if a.dry else "cache/e3/protocol")
    odir = RUN / ("results/method_own/dry" if a.dry else "results/method_own")
    odir.mkdir(parents=True, exist_ok=True)
    lock, devd, per_suite, ug, E = PR.build()
    PR.write(pdir, lock, devd)
    info = lock["info"]
    L = []
    if info["n_keys_present"] < info["planned"]:
        L += [f"PARTIAL DATA — {info['n_keys_present']} of {info['planned']} keys", ""]
    L += ["# Development protocol of the own-rollout screening harness ([exp-E3], scripts/e3_protocol.py)", "",
          f"Valid sets built {info['valid_built']}; keys md5 {info['keys_md5']}; lock.json md5 {md5(pdir / 'lock.json')}, "
          f"dev.json md5 {md5(pdir / 'dev.json')} ({pdir.relative_to(RUN)}).", "",
          f"LOCK = test episodes of own-audit folds seen_{PR.LOCK_FOLD} and unseen_{PR.LOCK_FOLD} of every suite, "
          "extended to every rollout of a locked scene (campaigns 1 and 2) and every episode of an unseen-locked task.",
          f"Unseen-locked tasks: {', '.join(t.split('/', 1)[1][:40] for t in info['unseen_lock_tasks'])}.", ""]
    if a.audit_folds:
        chk = FO.check_against_audit(per_suite, a.audit_folds)
        ok = all(v == "equal" for d in chk.values() for v in d.values())
        L += [f"Fold construction vs the real ownaudit_folds.py output in {a.audit_folds}: "
              f"{'ALL EQUAL' if ok else 'DIFFERENCES'} ({sum(len(d) for d in chk.values())} folds in {len(chk)} suites)"
              + ("" if ok else f": {json.dumps(chk)[:800]}"), ""]
    # facts
    lab = {}
    for c in (1, 2):
        for r in VD.records(c):
            lab[r["uid"]] = (int(not r["success"]), c, r["bench"], r["task"], f"{r['task']}|init{r['init']}")
    lk = set(lock["locked_uids"])
    L += ["| suite | campaign | episodes | locked | locked failures | dev | dev failures | dev scenes | dev tasks |",
          "|---|---|---|---|---|---|---|---|---|"]
    for s in FO.SUITES:
        for c in (1, 2):
            ids = [u for u, v in lab.items() if v[2] == s and v[1] == c]
            if not ids:
                continue
            dv = [u for u in ids if u not in lk]
            L.append(f"| {s} | {c} | {len(ids)} | {len(ids) - len(dv)} | {sum(lab[u][0] for u in ids if u in lk)} | "
                     f"{len(dv)} | {sum(lab[u][0] for u in dv)} | {len({lab[u][4] for u in dv})} | {len({lab[u][3] for u in dv})} |")
    L += ["", "Inner parts and halves of the development episodes (campaign 1 = main panel; campaign 2 = LIBERO-10 "
          "replicates):", "",
          "| protocol | suite | part | half | c1 episodes | c1 failures | c2 episodes | c2 failures | scenes | tasks |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for prot in PR.PROTOCOLS:
        g = defaultdict(list)
        for r in devd["dev"]:
            g[(r["suite"], r[f"part_{prot}"], r[f"half_{prot}"])].append(r)
        for (s, p, h), rs in sorted(g.items()):
            c1 = [r for r in rs if r["campaign"] == 1]
            c2 = [r for r in rs if r["campaign"] == 2]
            L.append(f"| {prot} | {s} | {p} | {h} | {len(c1)} | {sum(lab[r['uid']][0] for r in c1)} | {len(c2)} | "
                     f"{sum(lab[r['uid']][0] for r in c2)} | {len({r['scene'] for r in rs})} | {len({r['task'] for r in rs})} |")
    # invariants
    scen_part = defaultdict(set)
    for r in devd["dev"]:
        scen_part[r["scene"]].add((r["part_seen"], r["half_seen"], r["part_unseen"], r["half_unseen"]))
    assert all(len(v) == 1 for v in scen_part.values()), "a scene is split across parts"
    tp = defaultdict(set)
    for r in devd["dev"]:
        tp[r["task"]].add(r["part_unseen"])
    assert all(len(v) == 1 for v in tp.values()), "unseen parts not task-disjoint"
    assert not ({r["uid"] for r in devd["dev"]} & lk)
    assert not ({r["scene"] for r in devd["dev"]} & set(lock["locked_scenes"]))
    L += ["", "Invariants checked: every scene in exactly one (part, half) per protocol; unseen parts task-disjoint; no "
          "development episode or scene is locked."]
    (odir / ("e3_split_facts.md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))
    # guard demo
    log = []
    ST.set_lock(lock["locked_uids"], name=f"seen_{PR.LOCK_FOLD}+unseen_{PR.LOCK_FOLD} test")
    u_dev = devd["dev"][0]["uid"]
    e = ST.episode(u_dev)
    log.append(f"dev episode {u_dev}: read ok (n_calls {e['n_calls']})")
    for u in lock["locked_uids"][:3]:
        for fn in (ST.episode, ST.hidden, ST.privileged):
            try:
                fn(u)
                log.append(f"GUARD FAILED: {fn.__name__}({u}) returned")
            except ST.LockedEpisodeError as ex:
                log.append(f"{fn.__name__}({u}) -> LockedEpisodeError: {ex}")
    n_try = 0
    for u in lock["locked_uids"]:
        try:
            ST.episode(u)
        except ST.LockedEpisodeError:
            n_try += 1
    log.append(f"all {len(lock['locked_uids'])} locked episodes requested: {n_try} refused, "
               f"{len(lock['locked_uids']) - n_try} served; denied counter {ST.denied_count()}")
    lp = RUN / "logs/method_own" / ("e3_lock_guard_demo_dry.log" if a.dry else "e3_lock_guard_demo.log")
    lp.write_text("\n".join(log) + "\n")
    print("\n".join(log[-4:]))


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)
