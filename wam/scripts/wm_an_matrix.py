"""[exp-an] Cross-policy transfer matrix of ActProbe (sources = targets = every set with current in-domain protocol-B
models among pi0_released, smolvla_lw, smS, lwL, c3B).

Usage: python scripts/wm_an_matrix.py [--compute-missing] [--workers 8]
  --compute-missing : run scripts/wm_an_transfer.py for every ordered pair whose csv is missing or stale (older than
                      the source's in-domain cohort stamp, or computed on a different number of target episodes).
Off-diagonal cell (source -> target): the source's 15 protocol-B seen-fold ActProbe models (5 folds x 3 seeds) applied
to ALL target episodes, target window = ceil(0.25 x longest episode of the task among ALL target episodes); pooled and
same-task early AUROC, mean +- population std over the 15 models, with (i) the source normalisation and (ii) the
label-free target normalisation, plus the test-time ablations 'no action features' and 'action only (mean emb)'
(source normalisation) -- all read from results/an/transfer/<src>__<dst>.csv.
Diagonal (marked "in-domain"): the set's own protocol-B seen cross-validated ActProbe (out-of-fold: each episode scored
by models that did not see it; pairs within folds, folds x seeds pooled) with the all-episode task window
(results/an/<tag>/window_check.csv, window = all). Targets with one class or < 15 failures: "n/a (k failures)".
Compare cells within this table, not with Table 1 (official window there).
Out: results/an/transfer_matrix.{csv,md}, figures/F8_transfer_matrix.{png,csv}.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_an import common as C  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

CANDIDATES = ["pi0_released", "smolvla_lw", C.pi05_reference(), "smS_env7", "lwL_env7", "c3B_env7", "c3B2_env7",
              "c3A2_env7"]
OPTIONAL = {"c3B2_env7", "c3A2_env7"}
NAMES = {"pi0_released": "π0 (released)", "smolvla_lw": "SmolVLA", "pi05_lw": "π0.5 (partial 597/1500)",
         "pi05_full": "π0.5 (earlier run)",
         "smS_env7": "SmolVLA arm S", "lwL_env7": "Light-WAM", "c3B_env7": "Cosmos3-Edge B",
         "c3B2_env7": "Cosmos3-Edge B, two seeds", "c3A2_env7": "Cosmos3-Edge official, two seeds"}


def has_models(t):
    return (C.feature_dir(t) / "meta.json").exists() and C.indomain_state(t) == "current" and \
        (C.PRED / t / "B" / "seen").exists() and (C.RES / t / "metrics.csv").exists()


def stale(src, dst):
    p = C.RES / "transfer" / f"{src}__{dst}.csv"
    if not p.exists():
        return True
    d = pd.read_csv(p, nrows=1)
    if int(d.n_dst.iloc[0]) != int(C.load_feature_meta(dst)["n_episodes"]):
        return True
    return p.stat().st_mtime < (C.RES / src / "indomain_cohort.json").stat().st_mtime


def cell(src, dst):
    p = C.RES / "transfer" / f"{src}__{dst}.csv"
    if not p.exists():
        return dict(note="not computed")
    T = pd.read_csv(p, keep_default_na=False, na_values=[""])
    T["inputs"] = T["inputs"].fillna("full") if "inputs" in T else "full"
    T["norm"] = T["norm"].fillna("-")
    note = T.note.iloc[0] if "note" in T and isinstance(T.note.iloc[0], str) else ""
    if note:
        return dict(note=note)
    out = {}
    for inp, norm, key in [("full", "src", "src"), ("full", "dst", "dst"), ("no action features", "-", "noact"),
                           ("action only (mean emb)", "src", "actonly")]:
        g = T[(T.detector == "actprobe") & (T.inputs == inp) & (T.norm == norm)]
        for c, cc in [("auroc_q025", "pooled"), ("same_task_q025", "same_task")]:
            out[f"{key}_{cc}"] = float(g[c].mean()) if len(g) and c in g else np.nan
            out[f"{key}_{cc}_std"] = float(g[c].std(ddof=0)) if len(g) and c in g else np.nan
        out[f"{key}_n_models"] = int(g.model.nunique()) if len(g) else 0
    return out


def diagonal(t):
    p = C.RES / t / "window_check.csv"
    if not p.exists():
        return dict(note="no window check")
    W = pd.read_csv(p)
    W = W[(W.protocol == "B") & (W.kind == "seen") & (W.window == "all")]
    if not len(W):
        return dict(note="no window check")
    r = W.iloc[0]
    return dict(indomain_pooled=r.actprobe_pooled, indomain_same_task=r.actprobe_same_task)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compute-missing", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    with C.FileLock("final"):      # same lock as wm_an_final.py (inherited when called from it)
        run(a)


def origins(t):
    o = C.load_feature_meta(t).get("origin")
    return {str(Path(x).resolve()) for x in str(o).split(",")} if o else set()


def shares_episodes(s, d):
    """True when two sets draw on a common source directory (c3B and c3B2 share arm B's seed-0 episodes): a model of
    one applied to the other would be scored partly on its own training episodes -> no transfer cell."""
    return s != d and bool(origins(s) & origins(d))


def run(a):
    sets = [t for t in CANDIDATES if has_models(t)]
    # optional series (c3B2 = arm B with a second noise seed, which was not run) are listed only when they exist;
    # their absence is not reported as "no models yet"
    absent = [t for t in CANDIDATES if t not in sets and t not in OPTIONAL]
    if a.compute_missing:
        for s in sets:
            for d in sets:
                if s != d and not shares_episodes(s, d) and stale(s, d):
                    print(f"computing transfer {s} -> {d}", flush=True)
                    subprocess.run([sys.executable, "-W", "ignore", str(C.REPO / "scripts/wm_an_transfer.py"), s, d,
                                    "--workers", str(a.workers), "--allow-incomplete"], check=True,
                                   stdout=subprocess.DEVNULL)
    rows = []
    for s in sets:
        for d in sets:
            m = C.load_feature_meta(d)
            base = dict(source=s, target=d, target_status=C.status_label(m), target_n=m["n_episodes"],
                        target_failures=m["n_fail"], s_source=int(C.load_feature_meta(s)["s"]), s_target=int(m["s"]))
            na = C.na_cell(m)
            if na:
                rows.append(dict(base, kind="n/a", note=na))
            elif shares_episodes(s, d):
                rows.append(dict(base, kind="n/a", note="n/a (shares episodes)"))
            elif s == d:
                rows.append(dict(base, kind="in-domain (protocol B seen, out-of-fold, all-episode window)", **diagonal(s)))
            else:
                rows.append(dict(base, kind="transfer (15 models, all target episodes)", **cell(s, d)))
    R = pd.DataFrame(rows)
    R.to_csv(C.RES / "transfer_matrix.csv", index=False, float_format="%.6g")
    L = ["# Cross-policy transfer matrix of ActProbe", "",
         "Generated by `scripts/wm_an_matrix.py`. Rows = trained on (the source's 15 protocol-B seen-fold models), "
         "columns = applied to (ALL episodes of the target; early window ceil(0.25 x longest episode of the task among "
         "all target episodes)). Off-diagonal: mean ± std over the 15 models. Diagonal (*in-domain*): the set's own "
         "protocol-B seen cross-validated ActProbe, out-of-fold, pairs within folds, all-episode window. Compare cells "
         "within this table, not with Table 1 (official window there). Same-task AUROC < 50 = the detector ranks the "
         "target's failures BELOW its successes of the same task.", ""]
    if absent:
        L += ["Sets without current in-domain protocol-B models (no row / column): " +
              ", ".join(NAMES.get(t, t) for t in absent) + " — no models yet.", ""]

    def mat(key, title, pooled=False):
        out = [f"**{title}**", "", "| trained on \\ applied to | " + " | ".join(NAMES.get(d, d) for d in sets) + " |",
               "|---|" + "---|" * len(sets)]
        for s in sets:
            cells = []
            for d in sets:
                r = R[(R.source == s) & (R.target == d)].iloc[0]
                if isinstance(r.get("note"), str) and r.get("note"):
                    cells.append(r.note)
                elif s == d:
                    v = r.get("indomain_pooled" if pooled else "indomain_same_task")
                    cells.append(f"*{v:.1f}* (in-domain)")
                else:
                    v, sd = r.get(f"{key}_{'pooled' if pooled else 'same_task'}"), \
                        r.get(f"{key}_{'pooled' if pooled else 'same_task'}_std")
                    cells.append(f"{v:.1f} ± {sd:.1f}" if np.isfinite(v) else "n/a")
            out.append(f"| {NAMES.get(s, s)} (s = {int(C.load_feature_meta(s)['s'])}) | " + " | ".join(cells) + " |")
        return out + [""]
    L += mat("src", "Same-task early AUROC, source normalisation")
    L += mat("dst", "Same-task early AUROC, label-free target normalisation")
    L += mat("src", "Pooled early AUROC, source normalisation", pooled=True)
    L += mat("dst", "Pooled early AUROC, label-free target normalisation", pooled=True)
    L += mat("noact", "Ablation 'no action features' (instruction + clock only), pooled early AUROC",
             pooled=True)
    L += mat("actonly", "Ablation 'action only (mean embedding)', source normalisation: same-task early AUROC")
    (C.RES / "transfer_matrix.md").write_text("\n".join(L) + "\n")
    figure(R, sets, absent)
    print("\n".join(L[:30]))


def figure(R, sets, absent):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
    INK, MUTED = "#222222", "#6b6b6b"
    cmap = LinearSegmentedColormap.from_list("div", ["#eb6834", "#f7f6f2", "#2a78d6"])
    norm = TwoSlopeNorm(vmin=20, vcenter=50, vmax=80)
    n = len(sets)
    fig, axs = plt.subplots(1, 2, figsize=(5.2 + 2.0 * n, 0.9 * n + 2.4))
    csv = []
    for j, (key, title) in enumerate([("src", "source normalisation"), ("dst", "label-free target normalisation")]):
        ax = axs[j]
        M = np.full((n, n), np.nan)
        txt = [["" for _ in range(n)] for _ in range(n)]
        for a_, s in enumerate(sets):
            for b_, d in enumerate(sets):
                r = R[(R.source == s) & (R.target == d)].iloc[0]
                if isinstance(r.get("note"), str) and r.get("note"):
                    txt[a_][b_] = r.note.replace(" (", "\n(")
                    continue
                v = r.get("indomain_same_task") if s == d else r.get(f"{key}_same_task")
                M[a_, b_] = v
                txt[a_][b_] = (f"{v:.0f}\nin-domain" if s == d else
                               f"{v:.0f}\n± {r.get(f'{key}_same_task_std'):.0f}") if np.isfinite(v) else "n/a"
                csv.append(dict(norm=key, trained_on=s, applied_to=d, same_task_auroc=v,
                                std_over_models=np.nan if s == d else r.get(f"{key}_same_task_std"),
                                in_domain=s == d))
        ax.imshow(np.ma.masked_invalid(M), cmap=cmap, norm=norm)
        for a_ in range(n):
            for b_ in range(n):
                ax.text(b_, a_, txt[a_][b_], ha="center", va="center", fontsize=9,
                        color=INK, fontweight="bold" if a_ == b_ else "normal")
                if a_ == b_:
                    ax.add_patch(plt.Rectangle((b_ - 0.5, a_ - 0.5), 1, 1, fill=False, ec=INK, lw=1.2, ls="--"))
        ax.set_xticks(range(n))
        ax.set_xticklabels([NAMES.get(d, d) for d in sets], fontsize=9, rotation=20, ha="right")
        ax.set_yticks(range(n))
        ax.set_yticklabels([NAMES.get(s, s) for s in sets] if j == 0 else [], fontsize=9)
        ax.set_xlabel("applied to (all episodes)", fontsize=9)
        if j == 0:
            ax.set_ylabel("trained on (15 CV models)", fontsize=9)
        ax.set_title(f"same-task AUROC, {title}", fontsize=10, loc="left", color=INK)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cb = fig.colorbar(sm, ax=axs, fraction=0.025, pad=0.02)
    cb.set_label("same-task early AUROC (50 = chance)", fontsize=8)
    fig.suptitle("Cross-policy transfer of ActProbe (diagonal: in-domain, out-of-fold; all cells with the all-episode "
                 "window)" + (f"; no models yet: {', '.join(NAMES.get(t, t) for t in absent)}" if absent else ""),
                 fontsize=10, color=INK, x=0.01, ha="left")
    out = C.REPO / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "F8_transfer_matrix.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    pd.DataFrame(csv).to_csv(out / "F8_transfer_matrix.csv", index=False, float_format="%.6g")
    del MUTED


if __name__ == "__main__":
    main()
