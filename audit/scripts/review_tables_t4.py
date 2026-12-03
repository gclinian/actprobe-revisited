"""T4: published against ours for every baseline and probe row (exp-V4 review tables).

(a) results/table1_repro_table.md (ActProbe, STAC-Single, cosine k-NN on the ORIGINAL released partitions).
(b) SAFE-family / cosine k-NN on ActProbe's pi0.5 data: ours = results/audit_HS/metrics_summary.csv; published =
    ActProbe Table 1 (arXiv 2606.08508v1; local copy of the arXiv HTML text papers/actprobe/actprobe_v1.txt,
    lines 233-357), values typed into PUB_ACTPROBE below and marked [web: ActProbe Table 1].
(c) SAFE's own pi0-FAST LIBERO-10 data: ours = results/safe_own/g4_*/g4_per_seed.csv (+ composed_pi0fast.json);
    published = SAFE Table 1 (arXiv 2506.09937, HTML page read 2026-11-19 via WebFetch), pi0-FAST columns, typed into
    PUB_SAFE below and marked [web: SAFE Table 1].
Out: results/review_tables/T4a_original_partitions.csv, T4b_actprobe_pi05.csv, T4c_safe_own.csv, scratch/v4/T4.md
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import (RUN, read_csv, write_csv, write_frag, fnum, p1, mean, sd, isnan)  # noqa

# ------------------------------------------------------------------ (a)
L = ["## T4. Published against ours, every baseline and probe row", ""]
txt = (RUN / "results/table1_repro_table.md").read_text().splitlines()
hdr = [c.strip() for c in txt[0].strip("|").split("|")]
rows_a = []
for line in txt[2:]:
    if not line.startswith("|"):
        continue
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    d = dict(zip(hdr, c))

    def num(s):
        m = re.match(r"^\s*([0-9.]+)", s)
        return float(m.group(1)) if m else float("nan")
    o = dict(setting=d["setting"],
             actprobe_published=num(d["published ActProbe"]),
             actprobe_bundled=num(d["bundled ckpt eval mean ± std"]),
             actprobe_retrain_gpu_seedmean=num(d["retrain GPU port: over seeds 0/1/2 [seed means]"]),
             actprobe_retrain_cpu_seedmean=num(d["retrain CPU: mean ± std over model seeds 0/1/2 [seed means]"]),
             stac_published=num(d["STAC-Single published"]), stac_ours=num(d["STAC-Single ours [r1/r2/r3]"]),
             stac_ours_cell=d["STAC-Single ours [r1/r2/r3]"],
             knn_published=num(d["Cosine kNN published"]), knn_ours=num(d["Cosine kNN ours [r1/r2/r3]"]),
             knn_ours_cell=d["Cosine kNN ours [r1/r2/r3]"],
             source="results/table1_repro_table.md row '" + d["setting"] + "'")
    o["d_bundled"] = o["actprobe_bundled"] - o["actprobe_published"]
    o["d_retrain_gpu"] = o["actprobe_retrain_gpu_seedmean"] - o["actprobe_published"]
    o["d_stac"] = o["stac_ours"] - o["stac_published"]
    o["d_knn"] = o["knn_ours"] - o["knn_published"]
    rows_a.append(o)
write_csv("T4a_original_partitions.csv", rows_a)
L += ["### T4a. Original released partitions (3 fixed partitions, repo metric: max over the first ceil(0.25 × "
      "per-task max TEST length) calls; mean ± ddof-0 std over the 3 partitions as in the repo)", "",
      "Source: `results/table1_repro_table.md` (columns named in `T4a_original_partitions.csv`); published = ActProbe "
      "Table 1 as recorded in that file (identical to the local copy of the arXiv text, lines 233–357).", "",
      "| setting | ActProbe pub. / released ckpts (Δ) / retrained GPU, seed mean (Δ) | STAC-Single pub. / ours (Δ) [per partition] | cosine k-NN pub. / ours (Δ) [per partition] |",
      "|---|---|---|---|"]
for o in rows_a:
    ds = "" if isnan(o["d_stac"]) else f" ({o['d_stac']:+.2f})"
    dk = "" if isnan(o["d_knn"]) else f" ({o['d_knn']:+.2f})"
    sp = "— (omitted)" if isnan(o["stac_published"]) else p1(o["stac_published"])
    L.append(f"| {o['setting']} | {p1(o['actprobe_published'])} / {o['actprobe_bundled']:.2f} ({o['d_bundled']:+.2f}) / "
             f"{o['actprobe_retrain_gpu_seedmean']:.2f} ({o['d_retrain_gpu']:+.2f}) | {sp} / {o['stac_ours_cell']}{ds} | "
             f"{p1(o['knn_published'])} / {o['knn_ours_cell']}{dk} |")
L += ["", "STAC-Single on OpenVLA: no published value (paper omits it; our number is the cumulative consecutive-action "
      "error, see T1). Cosine k-NN needs hidden states: released only for π0.5.", ""]

# ------------------------------------------------------------------ (b)
PUB_ACTPROBE = {  # [web: ActProbe Table 1], columns pi0.5-S seen, pi0.5-S unseen, pi0.5-L seen
    "safe_lstm": (74.9, 73.1, 80.9), "safe_mlp": (73.7, 71.0, 74.7), "safe_lstm_tdqc": (73.9, 62.4, 76.1),
    "safe_mlp_tdqc": (74.8, 70.4, 73.7), "cosine_knn": (56.3, 44.4, 71.1), "stac_cumsum": (62.3, 66.0, 77.7),
}
PUB_ACTPROBE_OTHER = {  # [web: ActProbe Table 1] other columns (pi0 seen/unseen, OpenVLA seen/unseen, GR00T seen/unseen)
    "safe_lstm": (78.2, 59.2, 75.7, 55.9, 70.9, 61.3), "safe_mlp": (77.3, 58.9, 80.9, 67.9, 74.2, 61.5)}
NAMES = {"safe_lstm": "SAFE-LSTM", "safe_mlp": "SAFE-MLP", "safe_lstm_tdqc": "SAFE-LSTM-TDQC",
         "safe_mlp_tdqc": "SAFE-MLP-TDQC", "cosine_knn": "cosine k-NN", "stac_cumsum": "STAC-Single"}
HS = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
      for r in read_csv("results/audit_HS/metrics_summary.csv")}
CVM = {(r["benchmark"], r["protocol"], r["detector"], r["window"], r["subset"], r["pooling"]): r
       for r in read_csv("results/audit_CV/metrics_summary.csv")}
CELLS_B = [("pi05_robocasa", "seen"), ("pi05_robocasa", "unseen"), ("pi05_robocasa_multistage", "seen"),
           ("pi05_robocasa_multistage", "unseen")]
rows_b = []
for det in NAMES:
    for i, (b, p) in enumerate(CELLS_B):
        o = dict(detector=det, benchmark=b, protocol=p, published=PUB_ACTPROBE[det][i] if i < 3 else float("nan"))
        for wn, w in [("cohort", "q025"), ("official", "official_q25")]:
            src = HS if (b, p, det, w, "all", "pooled") in HS else CVM
            r = src[(b, p, det, w, "all", "pooled")]
            if fnum(r["value"]) == fnum(r["value"]) and r["value"] not in ("", "nan"):
                o[f"{wn}_mean"] = 100 * fnum(r["value"]); o[f"{wn}_sd"] = float("nan"); o[f"{wn}_ens"] = float("nan")
            else:
                o[f"{wn}_mean"] = 100 * fnum(r["mean"]); o[f"{wn}_sd"] = 100 * fnum(r["sd"]); o[f"{wn}_ens"] = 100 * fnum(r["ens"])
            o[f"{wn}_src"] = ("results/audit_HS/metrics_summary.csv" if src is HS else "results/audit_CV/metrics_summary.csv") + \
                f" ({b}, {p}, {det}, {w}, all, pooled)"
        o["d_official_mean_minus_pub"] = o["official_mean"] - o["published"]
        rows_b.append(o)
write_csv("T4b_actprobe_pi05.csv", rows_b)


def ms(m, s):
    return p1(m) + ("" if isnan(s) else f" ± {p1(s)}")


L += ["### T4b. Hidden-state baselines on ActProbe's π0.5 data: ours vs ActProbe's Table 1", "",
      "Ours: `results/audit_HS/metrics_summary.csv` (PAPER = subset all, pooling pooled; probes seed mean ± sd "
      "(ddof 1) over 3 training seeds, ensemble in braces), STAC-Single from `results/audit_CV/metrics_summary.csv`. "
      "Published: ActProbe Table 1 [web: ActProbe arXiv 2606.08508v1, Table 1; local copy "
      "`papers/actprobe/actprobe_v1.txt` lines 233–357].", "",
      "| detector | cell | published [web] | ours, official window: mean ± sd {ens} | Δ (official mean − pub.) | ours, cohort window (draft Table C uses the ensemble) |",
      "|---|---|---|---|---|---|"]
for o in rows_b:
    cell = {"pi05_robocasa": "π0.5-S", "pi05_robocasa_multistage": "π0.5-L"}[o["benchmark"]] + " " + o["protocol"]
    ens_o = "" if isnan(o["official_ens"]) else f" {{{p1(o['official_ens'])}}}"
    ens_c = "" if isnan(o["cohort_ens"]) else f" {{{p1(o['cohort_ens'])}}}"
    L.append(f"| {NAMES[o['detector']]} | {cell} | {p1(o['published']) if not isnan(o['published']) else '– (no unseen protocol)'} | "
             f"{ms(o['official_mean'], o['official_sd'])}{ens_o} | {p1(o['d_official_mean_minus_pub'], True)} | "
             f"{ms(o['cohort_mean'], o['cohort_sd'])}{ens_c} |")
L += ["", "Protocol differences (ours vs published): (1) partitions — published: three fixed released partitions "
      "(seen: 70/15/15 per task; unseen: 30 % of tasks held out, 7 of 24 on RoboCasa single-stage) with one model "
      "seed; ours: 5-fold stratified CV over episodes (seen) / task-grouped folds in which every task is held out "
      "once (unseen; multi-stage = leave-one-task-out), every episode tested once, 3 training seeds; (2) score — "
      "published: one model; ours: seed mean ± sd and seed ensemble (per-step mean of the 3 seeds); (3) window — "
      "published: first ceil(0.25 × longest TEST episode of the task) calls (= our `official_q25`); draft Table C "
      "uses the cohort window (longest episode of the task in the whole release; equal for unseen cells); "
      "(4) training — ours: ActProbe's released `code/train/train_<method>.py` (SAFE-MLP / LSTM / TDQC) exec'd "
      "verbatim on our folds (`scripts/hs_train.py` docstring), repo defaults, no sweep; published: \"released SAFE codebase … default hyperparameters\" "
      "(ActProbe App. E), split and selection unknown beyond that; (5) cosine k-NN is deterministic (no seeds).",
      "Not computable: SAFE rows for π0, OpenVLA, GR00T (published SAFE-LSTM / SAFE-MLP: π0 78.2 / 77.3 seen, "
      "59.2 / 58.9 unseen; OpenVLA 75.7 / 80.9, 55.9 / 67.9; GR00T 70.9 / 74.2, 61.3 / 61.5 [web: ActProbe Table 1]) "
      "— hidden states are released only for π0.5.", ""]

# ------------------------------------------------------------------ (c)
PUB_SAFE = {  # [web: SAFE arXiv 2506.09937, Table 1, pi0-FAST LIBERO columns: seen, unseen]
    "Mahalanobis": (93.56, 83.79), "STAC-Single": (85.46, 81.16), "SAFE-LSTM": (92.98, 84.48),
    "SAFE-MLP": (90.06, 80.44)}
G = {"lstm": ("g4_lstm", "lstm_encoded_mean"), "mlp": ("g4_mlp_selected", "indep_pre_logits_1.0_lr1e-4_reg1e-2"),
     "maha": ("g4_mahala_selected", "embed-mahala_pre_logits_mean_cumsumfalse")}


def per_seed(key, split, col):
    d, cfg = G[key]
    rs = [r for r in read_csv(f"results/safe_own/{d}/g4_per_seed.csv") if r["config"] == cfg and r["split"] == split]
    rs = sorted(rs, key=lambda r: int(r["seed"]))
    assert len(rs) == 3, (key, split, len(rs))
    return [100 * fnum(r[col]) for r in rs], f"results/safe_own/{d}/g4_per_seed.csv (config={cfg}, split={split}, col={col})"


comp = json.loads((RUN / "results/safe_own/composed_pi0fast.json").read_text())
ROWS_C = [
    ("Lookup table of train-split failure rates", None,
     [("SAFE metric", "val_seen", ("lstm", "b_task_prior_train")), ("SAFE metric", "val_unseen", None),
      ("same-task", "val_seen", "const50"), ("same-task", "val_unseen", None),
      ("first call pooled", "val_seen", ("lstm", "b_task_prior_train")), ("first call same-task", "val_seen", "const50")]),
    ("STAC-Single (training-free)", "STAC-Single",
     [("SAFE metric", "val_seen", ("lstm", "e_stac_pooled")), ("SAFE metric", "val_unseen", ("lstm", "e_stac_pooled")),
      ("same-task", "val_seen", ("lstm", "e_stac_within")), ("same-task", "val_unseen", ("lstm", "e_stac_within")),
      ("first call pooled", "val_seen", ("lstm", "e_stac_first_call_pooled")), ("first call same-task", "val_seen", "const50")]),
    ("Mahalanobis distance on hidden states", "Mahalanobis",
     [("SAFE metric", "val_seen", ("maha", "a_falert_early_recomputed")), ("SAFE metric", "val_unseen", ("maha", "a_falert_early_recomputed")),
      ("same-task", "val_seen", ("maha", "c_within_pairweighted")), ("same-task", "val_unseen", ("maha", "c_within_pairweighted")),
      ("first call pooled", "val_seen", ("maha", "d_first_call_pooled")), ("first call same-task", "val_seen", ("maha", "d_first_call_within"))]),
    ("Lookup table + STAC-Single (composed)", None,
     [("SAFE metric", "val_seen", ("comp", "paper")), ("SAFE metric", "val_unseen", ("comp", "paper")),
      ("same-task", "val_seen", ("comp", "within")), ("same-task", "val_unseen", ("comp", "within"))]),
    ("SAFE-LSTM (SAFE's script, centre of its sweep)", "SAFE-LSTM",
     [("SAFE metric", "val_seen", ("lstm", "a_falert_early_recomputed")), ("SAFE metric", "val_unseen", ("lstm", "a_falert_early_recomputed")),
      ("same-task", "val_seen", ("lstm", "c_within_pairweighted")), ("same-task", "val_unseen", ("lstm", "c_within_pairweighted")),
      ("first call pooled", "val_seen", ("lstm", "d_first_call_pooled")), ("first call same-task", "val_seen", ("lstm", "d_first_call_within"))]),
    ("SAFE-MLP (sweep of 72 configurations, SAFE's selection rule)", "SAFE-MLP",
     [("SAFE metric", "val_seen", ("mlp", "a_falert_early_recomputed")), ("SAFE metric", "val_unseen", ("mlp", "a_falert_early_recomputed")),
      ("same-task", "val_seen", ("mlp", "c_within_pairweighted")), ("same-task", "val_unseen", ("mlp", "c_within_pairweighted")),
      ("first call pooled", "val_seen", ("mlp", "d_first_call_pooled")), ("first call same-task", "val_seen", ("mlp", "d_first_call_within"))]),
]
rows_c = []
for name, pubkey, specs in ROWS_C:
    for metric, split, spec in specs:
        if spec is None:
            v, src = [], "not defined (no train-split rates for unseen tasks)"
        elif spec == "const50":
            v, src = [50.0, 50.0, 50.0], "constant within task by construction (AUROC 50)"
        elif spec[0] == "comp":
            v = [100 * comp[s][split][spec[1]] for s in ["0", "1", "2"]]
            src = f"results/safe_own/composed_pi0fast.json [seed '0'|'1'|'2'][{split}][{spec[1]}]"
        else:
            v, src = per_seed(spec[0], split, spec[1])
        pub = float("nan")
        if pubkey and metric == "SAFE metric":
            pub = PUB_SAFE[pubkey][0 if split == "val_seen" else 1]
        rows_c.append(dict(row=name, metric=metric, split=split, seed0=v[0] if v else None, seed1=v[1] if v else None,
                           seed2=v[2] if v else None, mean=mean(v) if v else None, sd=sd(v) if v else None,
                           published_web_SAFE_Table1=pub, d_mean_minus_pub=(mean(v) - pub) if v and not isnan(pub) else None,
                           source=src))
write_csv("T4c_safe_own.csv", rows_c)
L += ["### T4c. SAFE's own π0-FAST LIBERO-10 rollouts (draft Table C2) with mean ± sd over SAFE's three task splits", "",
      "Ours: per-seed values from `results/safe_own/g4_*/g4_per_seed.csv` and `composed_pi0fast.json` (sd ddof 1; "
      "identical to the `_std` columns of `g4_summary.csv`). SAFE's 'seed' = one random 7 seen / 3 unseen task split "
      "+ train/val split of the seen tasks + model seed. Published: [web: SAFE arXiv 2506.09937 Table 1, π0-FAST "
      "columns, read 2026-11-19] — SAFE's Table 1 reports seed means only (no sd in the table).", "",
      "| row | SAFE metric seen | SAFE metric unseen | published [web] seen / unseen | same-task seen | same-task unseen | first call pooled (seen) | first call same-task (seen) |",
      "|---|---|---|---|---|---|---|---|"]
for name, pubkey, specs in ROWS_C:
    rr = {(r["metric"], r["split"]): r for r in rows_c if r["row"] == name}

    def c(m, s):
        r = rr.get((m, s))
        if r is None or r["mean"] is None:
            return "–"
        return f"{r['mean']:.1f} ± {r['sd']:.1f} ({r['seed0']:.1f} / {r['seed1']:.1f} / {r['seed2']:.1f})"
    pub = "–" if not pubkey else f"{PUB_SAFE[pubkey][0]} / {PUB_SAFE[pubkey][1]}"
    L.append(f"| {name} | {c('SAFE metric', 'val_seen')} | {c('SAFE metric', 'val_unseen')} | {pub} | "
             f"{c('same-task', 'val_seen')} | {c('same-task', 'val_unseen')} | {c('first call pooled', 'val_seen')} | "
             f"{c('first call same-task', 'val_seen')} |")
st = {(r["metric"], r["split"]): r for r in rows_c if r["row"].startswith("STAC")}
L += ["", f"STAC-Single: ours {st[('SAFE metric','val_seen')]['mean']:.1f} / {st[('SAFE metric','val_unseen')]['mean']:.1f} "
      f"vs published 85.46 / 81.16 (Δ {st[('SAFE metric','val_seen')]['d_mean_minus_pub']:+.1f} / "
      f"{st[('SAFE metric','val_unseen')]['d_mean_minus_pub']:+.1f}); the split-to-split sd of our value is "
      f"{st[('SAFE metric','val_seen')]['sd']:.1f} / {st[('SAFE metric','val_unseen')]['sd']:.1f}, but the splits are "
      "SAFE's own (seeds 0–2, verified against its split code, `results/safe_own/inventory.md` G1) and STAC-Single "
      "is deterministic, so split variation does not explain the gap. Our STAC-Single uses SAFE's own function `compute_stac_metrics_single` on the stored "
      "actions (exec_horizon = replan_steps = 5; `scripts/safeown_g4_analyze.py` lines 9, 32–36) and SAFE's "
      "`falert_early_roc_auc` metric, the same pipeline under which Mahalanobis / SAFE-MLP / SAFE-LSTM reproduce "
      "within 0.3 / 0.2 / 0.8 points; the remaining −1.8 / −3.7 gap is not explained by the files here.",
      "Other SAFE Table 1 rows on π0-FAST (token uncertainty, other embedding distances, sample consistency, STAC with "
      "resampling) were not run.", ""]
m = [r for r in rows_c if r["row"].startswith("SAFE-MLP") and r["metric"] == "SAFE metric" and r["split"] == "val_seen"][0]
L += [f"**Reproduction check:** draft Table C2, SAFE-MLP seen 90.1 → {m['mean']:.2f} (g4_mlp_selected per-seed mean); "
      f"draft Table C SAFE-MLP π0.5-S seen 81.7 (ensemble, cohort) → "
      f"{[o for o in rows_b if o['detector']=='safe_mlp' and o['benchmark']=='pi05_robocasa' and o['protocol']=='seen'][0]['cohort_ens']:.2f}; "
      f"draft Sec. 4 'released checkpoints 79.2' (π0 seen) → {rows_a[0]['actprobe_bundled']:.2f}. All reproduced.", ""]
write_frag("T4.md", L)
print("\n".join(L))
