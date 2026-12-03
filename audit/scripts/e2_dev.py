"""[exp-E2] Development on SAFE's TRAIN split only (cross-fitting inside it); no val_seen / val_unseen rollout is read.

For each SAFE seed (0-2) and protocol (seen: (task, outcome)-stratified inner folds; unseen: task-disjoint inner
folds), with the stack's own inner folds (members.inner_folds): every member candidate is fitted on two inner folds
and scores the third; metrics on the out-of-fold scores, pairs only inside one held-out fold (scores of one model):
  run_q25 / run_q50  same-task still-running AUROC (audit definition, T_g = 104 calls)
  safecut            same-task AUROC at SAFE's cut max(s[:task_min_step])
Then each stack (members fixed in STACKS) is fitted on the whole train split as the final run will fit it, and its
nested cross-fitting record is written (held-out same-task AUROC per ridge penalty, chosen penalty, weights).
Selection rule for the hidden-state member (registered in JOURNAL.md before this script ran): the HS candidate with
the highest mean over the 6 (seed, protocol) cells of the cross-fitted run_q25.
Usage: python -B scripts/e2_dev.py [--partial]   (--partial: skip HS candidates whose inner trainings are missing;
output then labelled PARTIAL)
Output: results/method_safe/dev/e2_dev_members.csv, e2_dev_stacks.json, e2_dev.md"""
import argparse
import json
import os
import sys
import time

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from method_safe import data as D, members as MB, metrics as M  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--partial", action="store_true")
ap.add_argument("--stacks", default="", help="comma list of stack specs name=m1+m2+... to fit on full train")
args = ap.parse_args()
t00 = time.time()
OUT = D.RUN / "results/method_safe/dev"
OUT.mkdir(parents=True, exist_ok=True)
CL = M._CL()
LEARNED = lambda n: n != "cons"  # noqa: E731   (tie-snapping as in the audit for learned scores)


def available(name, s, prot):
    if not name.startswith("pre_"):
        return True
    model = name[4:]
    return all((MB.INNER / model / f"s{s}_{prot}_f{k}" / f"scores_seed{s}.npz").exists() for k in range(3))


rows, partial = [], False
oof_store = {}
for s in D.SEEDS:
    fe = D.fit_eps(s)
    for prot in ["seen", "unseen"]:
        ctx = D.Ctx(s, prot, [e["idx"] for e in fe])
        folds = MB.inner_folds(s, prot, fe)
        for name in ["cons", "gbt", "self"] + MB.HS_CANDIDATES:
            if not available(name, s, prot):
                partial = True
                if not args.partial:
                    raise SystemExit(f"missing inner trainings for {name} s{s} {prot}")
                continue
            t0 = time.time()
            oof = [None] * len(fe)
            acc = dict(u25=0.0, p25=0, u50=0.0, p50=0, uc=0.0, pc=0)
            for kk in range(3):
                tr = [e for e, f in zip(fe, folds) if f != kk]
                hoi = np.nonzero(folds == kk)[0]
                ho = [fe[j] for j in hoi]
                m = MB.make_member(name).fit(ctx, tr)
                ev = [v for _, v in m.score(ctx, [D.strip(e) for e in ho])]
                for j, v in zip(hoi, ev):
                    oof[j] = v
                for q, key in [(0.25, "25"), (0.50, "50")]:
                    u, p = M.run_q_units(ev, ho, q, snap=LEARNED(name))
                    acc["u" + key] += u
                    acc["p" + key] += p
                v = M.cut_safe(ev, ho)
                st = CL.fold_stats(v, CL.snap(v) if LEARNED(name) else v, np.array([e["label"] for e in ho]),
                                   np.array([e["task_id"] for e in ho]))
                acc["uc"] += st["u_within"]
                acc["pc"] += st["p_within"]
            oof_store[(s, prot, name)] = oof
            y = np.array([e["label"] for e in fe])
            rows.append(dict(seed=s, protocol=prot, member=name,
                             run_q25=acc["u25"] / acc["p25"] if acc["p25"] else np.nan, pairs_q25=acc["p25"],
                             run_q50=acc["u50"] / acc["p50"] if acc["p50"] else np.nan, pairs_q50=acc["p50"],
                             safecut=acc["uc"] / acc["pc"] if acc["pc"] else np.nan, pairs_safecut=acc["pc"],
                             pooled_safecut_oof=M.pooled_auc(M.cut_safe(oof, fe), y), seconds=time.time() - t0))
            print(rows[-1], flush=True)

df = pd.DataFrame(rows)
df.to_csv(OUT / "e2_dev_members.csv", index=False)
mean = df.groupby("member")[["run_q25", "run_q50", "safecut"]].mean()
cells = df.pivot_table(index="member", columns=["protocol", "seed"], values="run_q25")
hs = mean.loc[[c for c in MB.HS_CANDIDATES if c in mean.index], "run_q25"]
n_cells = df[df.member.isin(hs.index)].groupby("member").size()
choice = hs.idxmax() if len(hs) and (n_cells == 6).all() and not partial else None

# ---- stacks fitted on the full train split (nested record only)
stack_rec = {}
specs = [x for x in args.stacks.split(",") if x]
for spec in specs:
    sname, mem = spec.split("=")
    mem = tuple(mem.split("+"))
    for s in D.SEEDS:
        fe = D.fit_eps(s)
        for prot in ["seen", "unseen"]:
            t0 = time.time()
            ctx = D.Ctx(s, prot, [e["idx"] for e in fe])
            st = MB.StackShrunkSafe(members=mem).fit(ctx, fe)
            stack_rec[f"{sname}|s{s}|{prot}"] = dict(members=list(mem), lam=st.lam,
                                                    lam_scores={str(k): v for k, v in st.lam_scores.items()},
                                                    w=st.w.tolist(), w0=st.w0.tolist(), platt=[st.a, st.c0],
                                                    seconds=time.time() - t0)
            print(sname, s, prot, stack_rec[f"{sname}|s{s}|{prot}"], flush=True)
json.dump(stack_rec, open(OUT / "e2_dev_stacks.json", "w"), indent=1)

lab = "PARTIAL DEVELOPMENT DATA (some inner trainings missing) -- " if partial else ""
L = [f"# {lab}E2 development table: SAFE's TRAIN split only, cross-fitted inside it (no test rollout read)", "",
     f"scripts/e2_dev.py, {time.time() - t00:.0f} s. Out-of-fold scores of 3 inner folds per (seed, protocol); seen = "
     "(task, outcome)-stratified folds, unseen = task-disjoint folds; pairs inside one held-out fold. Values in %.", "",
     "## Members: same-task still-running AUROC q .25 (selection metric), per cell", "",
     "```", (100 * cells).round(1).to_string(), "```", "",
     "## Members: means over the 6 cells", "", "```", (100 * mean).round(1).to_string(), "```", "",
     f"HS candidates (mean run_q25): {', '.join(f'{k} {100*v:.1f}' for k, v in hs.items())}",
     f"Chosen hidden-state member (rule: highest mean run_q25 over 6 cells): {choice}", ""]
if stack_rec:
    L += ["## Stacks fitted on the full train split: nested held-out same-task AUROC (q .25) by ridge penalty", "",
          "| stack | seed | protocol | lambda chosen | held-out AUROC at chosen | at lambda 0 | at max lambda (= target only) | weights |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in stack_rec.items():
        sn, ss, pp = k.split("|")
        ls = v["lam_scores"]
        L.append(f"| {sn} | {ss} | {pp} | {v['lam']:g} | {100*ls.get(str(v['lam']), np.nan):.1f} | "
                 f"{100*ls.get('0.0', np.nan):.1f} | {100*ls.get('10000.0', np.nan):.1f} | "
                 f"{', '.join(f'{w:.3f}' for w in v['w'])} |")
(OUT / "e2_dev.md").write_text("\n".join(L) + "\n")
json.dump(dict(choice=choice, hs_means=hs.to_dict(), partial=partial), open(OUT / "e2_dev_choice.json", "w"), indent=1)
print("\n".join(L))
