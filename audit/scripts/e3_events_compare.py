"""[exp-E3] Proprioceptive grasp events (deployable, src/method_own/events.py) against the simulator-state labels
(PRIVILEGED: labeller-v3 failed grasp attempts, cache/e3/labels/anomalies_c*.jsonl from scripts/e3_labels.py).

  source env.sh; CUDA_VISIBLE_DEVICES="" nice -n 15 python -B scripts/e3_events_compare.py [--out DIR]

Both sides use the same close-command runs (action[:,6] > 0, gaps <= 2 closed), so an attempt is identified by its
start step t. Privileged failed attempt = run near / touching a placement subject that starts no carry of it (fa;
fa_p = without the post-grasp re-closures, Paper B's 'artefact removed'). Proprio failed attempt = outcome in
{empty, slip, unlifted}. Reported (all available episodes of the valid sets, per suite and LIBERO-10 replicates):
  attempt level   precision = |Q & P| / |Q|, recall = |Q & P| / |P| (Q proprio failed, P privileged failed)
  episode level   'has >= 1 failed attempt' precision / recall; outcome rates given each detector
  timing          first failed attempt: call at which the proprio event is available (ceil((t_known+1)/10)) minus
                  the privileged event's call (t_closed // 10, Paper B's c0), on episodes where both exist
  outcome table   proprio outcome x privileged class of the same run (failed / successful grasp / other)
  threshold sweep W_EMPTY in {0.005 ... 0.02}, W_DROP, LIFT (sensitivity only; the main threshold is fixed from the
                  unlabelled width distribution, never tuned on the privileged labels)
Output: <out>/e3_events_vs_sim.md (+ .json). First line PARTIAL DATA when the valid sets are incomplete.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "src"))
from method_own import events as EVP  # noqa: E402
from method_own import valid as VD  # noqa: E402


def load():
    an = {}
    for c in (1, 2):
        for line in open(RUN / f"cache/e3/labels/anomalies_c{c}.jsonl"):
            x = json.loads(line)
            an[x["key"]] = x
    tl_succ = {}
    eps = []
    for f in sorted(glob.glob(str(RUN / "cache/e3/features/c*/*.npz"))):
        with np.load(f) as z:
            m = json.loads(str(z["meta_json"]))
            assert m["gpu"] == "1"
            eps.append(dict(m=m, cmd=z["s_cmd"].copy(), w=z["s_width"].copy(), eef=z["s_eef"].copy()))
    # successful grasp runs from the privileged timelines (for the outcome table)
    for c in (1, 2):
        for p in glob.glob(str(RUN / f"cache/e3/labels/timeline_c{c}/*/*.json")):
            tl = json.loads(Path(p).read_text())
            tl_succ[tl["key"]] = {a["t"] for lst in tl.get("grasp_attempts", {}).values() for a in lst if a["success"]}
    return eps, an, tl_succ


def evaluate(eps, an, tl_succ, w_empty, w_drop, lift, group=lambda m: "all", fa_key="fa", failed=EVP.FAILED):
    st = defaultdict(Counter)
    timing = defaultdict(list)
    table = defaultdict(Counter)
    for e in eps:
        m = e["m"]
        g = group(m)
        if g is None:
            continue
        a = an[m["uid"]]
        grip = np.stack([e["w"], np.zeros_like(e["w"])], 1)
        act = np.zeros((len(e["cmd"]), 7), np.float32)
        act[:, 6] = e["cmd"]
        att = EVP.attempts(act, grip, e["eef"], w_empty=w_empty, w_drop=w_drop, lift=lift)
        Q = {d["t"]: d for d in att if d["outcome"] in failed}
        P = {t: tc for tc, t in a[fa_key]}
        S = tl_succ.get(m["uid"], set())
        both = set(Q) & set(P)
        s = st[g]
        s["eps"] += 1
        s["fail_eps"] += m["label"]
        s["Q"] += len(Q)
        s["P"] += len(P)
        s["QP"] += len(both)
        hq, hp = bool(Q), bool(P)
        s["ep_q"] += hq
        s["ep_p"] += hp
        s["ep_qp"] += hq and hp
        s["ep_q_fail"] += hq and m["label"]
        s["ep_p_fail"] += hp and m["label"]
        s["ep_noq_fail"] += (not hq) and m["label"]
        s["ep_nop_fail"] += (not hp) and m["label"]
        s["succ_q"] += hq and not m["label"]
        s["succ_p"] += hp and not m["label"]
        for d in att:
            cls = "priv_failed" if d["t"] in P else ("priv_success" if d["t"] in S else "priv_other")
            table[g][(d["outcome"], cls)] += 1
        if hq and hp:
            tq = min(d["t_known"] for d in Q.values())
            cq = math.ceil((tq + 1) / 10)
            tp = min(P.values())
            cp = tp // 10
            timing[g].append(cq - cp)
    out = {}
    for g, s in st.items():
        tm = np.array(timing[g]) if timing[g] else np.array([np.nan])
        out[g] = dict(
            episodes=s["eps"], failures=s["fail_eps"], priv_failed_attempts=s["P"], proprio_failed_attempts=s["Q"],
            attempt_precision=s["QP"] / s["Q"] if s["Q"] else math.nan,
            attempt_recall=s["QP"] / s["P"] if s["P"] else math.nan,
            ep_precision=s["ep_qp"] / s["ep_q"] if s["ep_q"] else math.nan,
            ep_recall=s["ep_qp"] / s["ep_p"] if s["ep_p"] else math.nan,
            p_fail_given_q=s["ep_q_fail"] / s["ep_q"] if s["ep_q"] else math.nan,
            p_fail_given_p=s["ep_p_fail"] / s["ep_p"] if s["ep_p"] else math.nan,
            p_fail_given_not_q=s["ep_noq_fail"] / (s["eps"] - s["ep_q"]) if s["eps"] > s["ep_q"] else math.nan,
            p_fail_given_not_p=s["ep_nop_fail"] / (s["eps"] - s["ep_p"]) if s["eps"] > s["ep_p"] else math.nan,
            succ_with_q=s["succ_q"] / max(s["eps"] - s["fail_eps"], 1),
            succ_with_p=s["succ_p"] / max(s["eps"] - s["fail_eps"], 1),
            n_timing=int(np.isfinite(tm).sum()), timing_median=float(np.nanmedian(tm)),
            timing_q25=float(np.nanpercentile(tm, 25)), timing_q75=float(np.nanpercentile(tm, 75)),
            timing_share_le0=float(np.nanmean(tm <= 0)) if np.isfinite(tm).any() else math.nan,
            timing_share_le1=float(np.nanmean(tm <= 1)) if np.isfinite(tm).any() else math.nan,
            table={f"{k[0]}|{k[1]}": v for k, v in sorted(table[g].items())})
    return out


def partial_line():
    tot = 0
    have = 0
    for c in (1, 2):
        info = VD.valid_info(c)
        tot += info["planned"]
        have += info["present"]
    return (f"PARTIAL DATA — {have} of {tot} keys" if have < tot else None), have, tot


def f1(x, d=1):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{100 * x:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(RUN / "results/method_own/dry"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    eps, an, tl_succ = load()
    pl, have, tot = partial_line()
    W0, D0, L0 = EVP.W_EMPTY, EVP.W_DROP, EVP.LIFT

    def by_suite(m):
        return m["suite"] + (" (campaign 2)" if m["campaign"] == 2 else "")
    res = dict(main=evaluate(eps, an, tl_succ, W0, D0, L0, by_suite),
               main_all=evaluate(eps, an, tl_succ, W0, D0, L0),
               main_all_fa_p=evaluate(eps, an, tl_succ, W0, D0, L0, fa_key="fa_p"),
               main_all_es=evaluate(eps, an, tl_succ, W0, D0, L0, failed=("empty", "slip", "unlifted")),
               l10_fa_p=evaluate(eps, an, tl_succ, W0, D0, L0, lambda m: "libero_10 (c1+c2)" if m["suite"] == "libero_10" else None, fa_key="fa_p"),
               sweep={})
    for we in [0.002, 0.0025, 0.003, 0.0035, 0.004, 0.005]:
        for wd in [0.0025, 0.005, 0.01]:
            for li in [0.02, 0.03, 0.05]:
                res["sweep"][f"{we}|{wd}|{li}"] = evaluate(eps, an, tl_succ, we, wd, li)["all"]
    # width histogram at the settle step (unlabelled: all close runs of all episodes)
    W = []
    for e in eps:
        grip = np.stack([e["w"], np.zeros_like(e["w"])], 1)
        act = np.zeros((len(e["cmd"]), 7), np.float32)
        act[:, 6] = e["cmd"]
        W += [d["w_min"] for d in EVP.attempts(act, grip, e["eef"])]
    h, edges = np.histogram(W, bins=np.concatenate([np.arange(0, 0.01, 0.0005), np.arange(0.01, 0.0851, 0.005)]))
    res["width_hist"] = dict(edges=edges.tolist(), counts=h.tolist())
    (out / "e3_events_vs_sim.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    L = []
    if pl:
        L.append(pl)
        L.append("")
    L += ["# Proprioceptive grasp events vs simulator-state labels ([exp-E3], scripts/e3_events_compare.py)", "",
          f"Episodes: {len(eps)} of the valid sets (gpu == '1' asserted). Deployable detector: src/method_own/events.py "
          f"(W_EMPTY = {W0} m, W_DROP = {D0} m, LIFT = {L0} m). Privileged reference: labeller-v3 failed grasp attempts "
          "(simulator state: object poses, contacts) from scripts/e3_labels.py. Same close-command runs on both sides.", "",
          "| group | episodes | failures | priv. failed attempts | proprio failed attempts | attempt precision | attempt recall | "
          "episode precision | episode recall | P(fail \\| proprio ev.) | P(fail \\| priv. ev.) | P(fail \\| no proprio ev.) | "
          "P(fail \\| no priv. ev.) | successes with proprio ev. | with priv. ev. | timing n | call lag median [q25, q75] | lag <= 0 | lag <= 1 |",
          "|" + "---|" * 20]
    for name, d in [("ALL", res["main_all"]["all"]), ("ALL vs fa_p (artefact removed)", res["main_all_fa_p"]["all"]),
                    ("ALL, proprio failed = empty, slip or unlifted", res["main_all_es"]["all"])] + \
            [(g, v) for g, v in sorted(res["main"].items())] + [(g, v) for g, v in res["l10_fa_p"].items()]:
        if name.startswith("libero_10 (c1+c2)"):
            name += " vs fa_p"
        L.append(f"| {name} | {d['episodes']} | {d['failures']} | {d['priv_failed_attempts']} | {d['proprio_failed_attempts']} | "
                 f"{f1(d['attempt_precision'])} | {f1(d['attempt_recall'])} | {f1(d['ep_precision'])} | {f1(d['ep_recall'])} | "
                 f"{f1(d['p_fail_given_q'])} | {f1(d['p_fail_given_p'])} | {f1(d['p_fail_given_not_q'])} | {f1(d['p_fail_given_not_p'])} | "
                 f"{f1(d['succ_with_q'])} | {f1(d['succ_with_p'])} | {d['n_timing']} | {d['timing_median']:+.0f} "
                 f"[{d['timing_q25']:+.0f}, {d['timing_q75']:+.0f}] | {f1(d['timing_share_le0'])} | {f1(d['timing_share_le1'])} |")
    L += ["", "Call lag = (first policy call at which the proprioceptive failed attempt is available) − (call of the "
          "privileged first failed attempt, t_closed // 10); positive = proprio later. Precision / recall in %.", "",
          "## Outcome of every close-command run (all episodes): proprio outcome × privileged class of the same run", "",
          "| proprio outcome | privileged failed attempt | privileged successful grasp | other (not near a subject, not a carry) |",
          "|---|---|---|---|"]
    tab = res["main_all"]["all"]["table"]
    for oc in ["empty", "slip", "unlifted", "lifted", "open_end", "aborted", "blip"]:
        L.append(f"| {oc} | " + " | ".join(str(tab.get(f"{oc}|{c}", 0)) for c in ["priv_failed", "priv_success", "priv_other"]) + " |")
    L += ["", "## Sensitivity (all episodes): W_EMPTY | W_DROP | LIFT", "",
          "| W_EMPTY | W_DROP | LIFT | attempt precision | attempt recall | episode precision | episode recall | call lag median |",
          "|---|---|---|---|---|---|---|---|"]
    for k, d in res["sweep"].items():
        we, wd, li = k.split("|")
        L.append(f"| {we} | {wd} | {li} | {f1(d['attempt_precision'])} | {f1(d['attempt_recall'])} | {f1(d['ep_precision'])} | "
                 f"{f1(d['ep_recall'])} | {d['timing_median']:+.0f} |")
    L += ["", "## Minimum finger width of every close run (unlabelled; basis of W_EMPTY)", "",
          "| width from (m) | runs |", "|---|---|"]
    for e_, c_ in zip(edges[:-1], h):
        L.append(f"| {e_:.4f} | {c_} |")
    (out / "e3_events_vs_sim.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
