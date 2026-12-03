"""F-audit A1 (part 3): assemble the audit tables from results/own/audit/dataset/<suite>.npz (own_build_dataset.py
output) + extra/ (ownaudit_extra.py); write audit_eps.json, audit_calls.npz and results/own/audit/counts.md.

Checks: every shard episode has an extra file; recomputed TCE / ACM / sample variance equal the shard's
tce / acm_exec / disp_chunk (both action spaces, float32 tolerance); n_calls agree; failures all have the suite's
maximum number of calls (episodes end at success or at the step limit); twins (same task + init, other seed) have
the same init state (md5 of sim_state_after_init) and the same initial object positions.
Usage: python scripts/ownaudit_dataset.py
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

sys.path.insert(0, str(O.RUN / "src"))
from apdata import common as AC  # noqa: E402


def main():
    t0 = time.time()
    man = json.loads((O.DS / "manifest.json").read_text())
    tab, calls = [], defaultdict(list)
    obj = []
    checks = Counter()
    maxdiff = defaultdict(float)
    for b in [s for s in O.SUITES if s in man["suites"]]:
        z = np.load(O.DS / f"{b}.npz", allow_pickle=False)
        co = z["call_off"]
        keys = z["ep_key"]
        for i, key in enumerate(keys):
            key = str(key)
            lo, hi = int(co[i]), int(co[i + 1])
            stem = AC.stem(dict(file=key.replace("/", "__").replace("|", "__") + ".npz"))
            ex = np.load(O.DS / "extra" / b / f"{stem}.npz", allow_pickle=False)
            K = hi - lo
            assert int(ex["n_calls"]) == K == int(z["ep_n_calls"][i]), key
            for sp in ["e", "n"]:
                for mine, theirs in [("tce", "tce"), ("acm", "acm_exec"), ("samp_var", "disp_chunk")]:
                    a = ex[f"{mine}_{sp}"].astype(np.float64)
                    t = z[f"c_{theirs}_{sp}"][lo:hi].astype(np.float64)
                    d = float(np.max(np.abs(a - t) / (np.abs(t) + 1e-6)))
                    maxdiff[f"{mine}_{sp}"] = max(maxdiff[f"{mine}_{sp}"], d)
                    assert d < 1e-3, (key, mine, sp, d)
                for k in ["tce", "acm", "samp_var", "stac_multi", "stac_energy", "instr_gap"]:
                    calls[f"{k}_{sp}"].append(ex[f"{k}_{sp}"].astype(np.float64))
            task = str(z["ep_task"][i])
            init, seed = int(z["ep_init"][i]), int(z["ep_seed"][i])
            tab.append(dict(audit_id=key, suite=b, task_id=task, task_idx=int(z["ep_task_id"][i]),
                            instruction=str(z["ep_instruction"][i]), seed=seed, init=init,
                            group=f"{task}|init{init}", label=int(not bool(z["ep_success"][i])), length=K,
                            T_steps=int(z["ep_T"][i]), max_steps=int(z["ep_max_steps"][i]),
                            hs_lo=lo, hs_hi=hi, init_state_md5=str(ex["init_state_md5"]),
                            objects=[str(o) for o in ex["objects"]],
                            fixture_pos=np.asarray(ex["fixture_pos"]).round(6).tolist()))
            obj.append(np.asarray(ex["init_obj_pos"], np.float64))
            checks["episodes"] += 1
    order = np.argsort([r["audit_id"] for r in tab], kind="stable")
    tab = [tab[j] for j in order]
    obj = [obj[j] for j in order]
    for k in list(calls):
        calls[k] = [calls[k][j] for j in order]
    # failures have the suite's maximum number of calls
    limit = {}
    for b in {r["suite"] for r in tab}:
        L_f = {r["length"] for r in tab if r["suite"] == b and r["label"] == 1}
        L_all = max(r["length"] for r in tab if r["suite"] == b)
        assert len(L_f) <= 1, (b, L_f)
        if L_f:
            assert L_f == {L_all}, (b, L_f, L_all)
        T_f = {r["T_steps"] for r in tab if r["suite"] == b and r["label"] == 1}
        limit[b] = dict(n_calls_limit=L_all, T_steps_failures=sorted(T_f),
                        max_steps=sorted({r["max_steps"] for r in tab if r["suite"] == b}))
    # twins
    by_g = defaultdict(list)
    for j, r in enumerate(tab):
        by_g[r["group"]].append(j)
    tw = Counter()
    for g, js in by_g.items():
        if len(js) == 2:
            a, c = js
            tw["pairs"] += 1
            tw["same_init_state"] += tab[a]["init_state_md5"] == tab[c]["init_state_md5"]
            tw["same_init_obj_pos_1e-4"] += bool(np.allclose(obj[a], obj[c], atol=1e-4))
            tw["same_fixture_pos_1e-6"] += bool(np.allclose(tab[a]["fixture_pos"], tab[c]["fixture_pos"], atol=1e-6))
        assert len(js) <= 2, g
    off = np.concatenate([[0], np.cumsum([r["length"] for r in tab])]).astype(np.int64)
    ooff = np.concatenate([[0], np.cumsum([len(o) for o in obj])]).astype(np.int64)
    arr = {k: np.concatenate(v) for k, v in calls.items()}
    arr.update(call_off=off, hs_lo=np.array([r["hs_lo"] for r in tab]), hs_hi=np.array([r["hs_hi"] for r in tab]),
               obj_off=ooff, init_obj_pos=np.concatenate(obj).astype(np.float64))
    np.savez(O.DS / "audit_calls.tmp.npz", **arr)
    (O.DS / "audit_calls.tmp.npz").replace(O.DS / "audit_calls.npz")
    for r in tab:
        r.pop("fixture_pos")
    (O.DS / "audit_eps.json").write_text(json.dumps(tab) + "\n")
    info = dict(n_episodes=len(tab), built=time.strftime("%Y-%m-%d %H:%M:%S"), limits=limit, twins=dict(tw),
                recompute_max_rel_diff=dict(maxdiff), dataset_manifest_built=man["built"],
                n_groups=len(by_g), seconds=round(time.time() - t0, 1))
    (O.DS / "audit_info.json").write_text(json.dumps(info, indent=1) + "\n")
    write_counts(tab, info)
    print(json.dumps(info, indent=1))


def write_counts(tab, info):
    recs, crashed = AC.read_records(AC.CAMPAIGN)
    L = ["# F-audit dataset counts", "",
         f"Built {info['built']} from data/smolvla_nominal/campaign1 ({len(recs)} finished records in episodes.jsonl at "
         f"build time, {len(crashed)} crashed; {info['n_episodes']} episodes in the audit dataset of the 4,000 planned). "
         "Failure = episode reached the step limit without success. Generated by scripts/ownaudit_dataset.py.", "",
         f"Twins (same task and initial state, both noise seeds finished): {info['twins'].get('pairs', 0)} pairs; "
         f"identical init state (md5 of sim_state_after_init): {info['twins'].get('same_init_state', 0)}; identical "
         f"initial object positions: {info['twins'].get('same_init_obj_pos_1e-4', 0)}; identical fixture positions "
         f"after reset: {info['twins'].get('same_fixture_pos_1e-6', 0)}.", "",
         "Step limits: " + "; ".join(f"{b}: {v['n_calls_limit']} calls (failures T = {v['T_steps_failures']} steps)"
                                     for b, v in info["limits"].items()), "",
         "## Per suite", "", "| suite | episodes | seed 0 | seed 1 | successes | failures | failure rate | tasks | "
         "init states with both seeds |", "|---|---|---|---|---|---|---|---|---|"]
    by_s = defaultdict(list)
    for r in tab:
        by_s[r["suite"]].append(r)
    tot = Counter()
    for s in O.SUITES:
        rs = by_s.get(s, [])
        if not rs:
            L.append(f"| {s} | 0 | | | | | | | |")
            continue
        nf = sum(r["label"] for r in rs)
        g = Counter(r["group"] for r in rs)
        row = dict(n=len(rs), s0=sum(r["seed"] == 0 for r in rs), s1=sum(r["seed"] == 1 for r in rs), f=nf,
                   tw=sum(v == 2 for v in g.values()))
        for k, v in row.items():
            tot[k] += v
        L.append(f"| {s} | {row['n']} | {row['s0']} | {row['s1']} | {row['n'] - nf} | {nf} | {nf / len(rs):.3f} | "
                 f"{len({r['task_id'] for r in rs})} | {row['tw']} |")
    L.append(f"| all | {tot['n']} | {tot['s0']} | {tot['s1']} | {tot['n'] - tot['f']} | {tot['f']} | "
             f"{tot['f'] / max(tot['n'], 1):.3f} | {len({r['task_id'] for r in tab})} | {tot['tw']} |")
    L += ["", "## Per task", "", "| suite | task idx | task | episodes | successes | failures | failure rate | "
          "seed 0 fail/n | seed 1 fail/n |", "|---|---|---|---|---|---|---|---|---|"]
    by_t = defaultdict(list)
    for r in tab:
        by_t[(O.SUITES.index(r["suite"]), r["task_idx"], r["task_id"])].append(r)
    for (si, ti, t), rs in sorted(by_t.items()):
        nf = sum(r["label"] for r in rs)
        sd = {s: [r["label"] for r in rs if r["seed"] == s] for s in (0, 1)}
        L.append(f"| {O.SUITES[si]} | {ti} | {t.split('/', 1)[1]} | {len(rs)} | {len(rs) - nf} | {nf} | "
                 f"{nf / len(rs):.2f} | {sum(sd[0])}/{len(sd[0])} | {sum(sd[1])}/{len(sd[1])} |")
    (O.AUD / "counts.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
