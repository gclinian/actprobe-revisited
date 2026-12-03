"""[exp-G0F] Effect of re-running the GPU-0 episodes of the pi0 checkpoint on GPU 1 (campaign 3b, diagnosis batches,
validation sets, LeRobot's own evaluation). Modelled on scripts/rr_pi05_effect.py. CPU, read-only on every input.

  python scripts/g0f_pi0_effect.py [--n-boot 2000]
      COMPLETE mode: refuses (exit 3) unless all 1,074 GPU-0 keys of campaign 3b have a passing GPU-1 re-run ->
      results/gpu0_rerun/pi0_campaign3b_effect.md, pi0_campaign3b_effect_pairs.csv, pi0_campaign3b_effect_tasks.csv
  python scripts/g0f_pi0_effect.py --partial
      PARTIAL preview -> scratch/g0f/pi0_campaign3b_effect_PARTIAL.md (+ _pairs / _tasks csv), labelled
      "PARTIAL: n of 1,074"; never written into results/

Inputs: originals data/pi0_nominal/campaign3b (+ campaign3b_rerun_b1, the GPU-0 re-run of the one crash key), the
re-runs data/pi0_nominal/campaign3b_gpu1 (+ _rerun_b*), checked by the code of scripts/rr_pi0_check.py
(recomputed read-only, scripts/g0f_pi0_check_ro.py; in complete mode also compared with the chain's
results/gpu0_rerun/pi0_scene_check.csv); the valid set (complete: data/pi0_nominal/campaign3b_valid; partial:
scratch/g0f/data/pi0_nominal/campaign3b_valid); diagnosis / validation originals and their *_gpu1 re-runs; LeRobot's
evaluation before (results_before_gpu0_rerun/pi0_diag/official/<tag>/eval_info.json, GPU 0) and after
(results/gpu0_rerun/pi0_official_gpu1/<tag>/eval_info.json, GPU 1).
Paired statistics use GPU-0 keys with an original outcome and a passing re-run. Bootstrap: scenes (task, init)
resampled within task, percentile 95 %. Wilson 95 % intervals for shares.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rr_pi05_check as CK  # noqa: E402
import rr_pi05_effect as E5  # noqa: E402  (wilson, fr, boot_paired, short: same estimators as for pi0.5)
import g0f_pi0_check_ro as RO  # noqa: E402

RUN = CK.RUN
P0 = RO.P0
RES = RUN / "results/gpu0_rerun"
SCR = RUN / "scratch/g0f"
N_GPU0 = 1074
wilson, fr, boot_paired, short = E5.wilson, E5.fr, E5.boot_paired, E5.short
TAGS = ["l10_nas50", "l10_nas10"]


def official(path):
    if not path.exists():
        return None
    i = json.load(open(path))
    per = {int(t["task_id"]): (sum(t["metrics"]["successes"]), len(t["metrics"]["successes"])) for t in i["per_task"]}
    return dict(n=i["overall"]["n_episodes"], k=i["overall"]["n_success"], per=per)


def pairs_of(df):
    use = df[df.passed.astype(bool)].drop_duplicates("key") if len(df) else df
    P = use[use.orig_success.notna()].copy() if len(use) else use
    if len(P):
        P["task_id"] = P.task_id.astype(int)
        P["seed"] = P.seed.astype(int)
        P["before"] = (~P.orig_success.astype(bool)).astype(int)
        P["after"] = (~P.rerun_success.astype(bool)).astype(int)
    return use, P


def two_by_two(L, P, title):
    n = len(P)
    if not n:
        L.append(f"{title}: no pair yet.\n")
        return None
    ss = int(((P.before == 0) & (P.after == 0)).sum()); sf = int(((P.before == 0) & (P.after == 1)).sum())
    fs = int(((P.before == 1) & (P.after == 0)).sum()); ff = int(((P.before == 1) & (P.after == 1)).sum())
    L.append(f"{title}, {n} keys\n")
    L.append("| original (GPU 0) \\ re-run (GPU 1) | success | failure | total |\n|---|---|---|---|")
    L.append(f"| success | {ss} | {sf} | {ss + sf} |\n| failure | {fs} | {ff} | {fs + ff} |\n| total | {ss + fs} | {sf + ff} | {n} |")
    L.append(f"\nOutcome differs: {fr(sf + fs, n)}; original successes that fail on GPU 1: {fr(sf, ss + sf)}; original "
             f"failures that succeed on GPU 1: {fr(fs, fs + ff)}.\n")
    return dict(n=n, ss=ss, sf=sf, fs=fs, ff=ff)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(20261121)
    df, s = RO.check_target("campaign3b_gpu1")
    use, P = pairs_of(df)
    complete = len(use) == N_GPU0 and s["complete"]
    if not complete and not a.partial:
        print(f"REFUSED: {len(use)} of {N_GPU0} GPU-0 keys have a passing re-run; use --partial (scratch only)")
        sys.exit(3)
    label = "COMPLETE" if complete else f"PARTIAL: {len(use)} of {N_GPU0:,}"
    out_md = (RES / "pi0_campaign3b_effect.md") if not a.partial else (SCR / "pi0_campaign3b_effect_PARTIAL.md")
    stem = out_md.with_suffix("")
    chain_note = ""
    if not a.partial:
        ch = RES / "pi0_scene_check.csv"
        if ch.exists():
            c = pd.read_csv(ch)
            c = c[(c.target == "campaign3b_gpu1") & c.passed.astype(bool)].drop_duplicates("key")
            same = set(c.key) == set(use.key)
            chain_note = (f" The chain's check (results/gpu0_rerun/pi0_scene_check.csv) passes the same "
                          f"{len(c)} keys: {'yes' if same else '**NO**'}.")
    c3 = CK.records(P0 / "campaign3b")
    rb1 = CK.records(P0 / "campaign3b_rerun_b1")
    n_c3_gpu0 = sum(str(r.get("gpu")) == "0" and not r.get("error") for r in c3.values())
    err = [k for k, r in c3.items() if r.get("error")]
    L = [f"# π0 checkpoint campaign 3b: GPU-0 episodes re-run on GPU 1 — effect ({label})\n"]
    if a.partial:
        L.append(f"**{label} GPU-0 keys. PREVIEW on the running re-run (scripts/rr_pi0_chain.sh), NOT a result. "
                 f"Built {time.strftime('%Y-%m-%d %H:%M')} by `python scripts/g0f_pi0_effect.py --partial`. The re-run "
                 "follows the campaign-3b plan order, so the keys done so far are not a random sample (see coverage "
                 "below).**\n")
    else:
        L.append(f"Built {time.strftime('%Y-%m-%d %H:%M')} by `python scripts/g0f_pi0_effect.py` (CPU).\n")
    L.append("GPU 0 is broken (DECISIONS.md 2026-11-19); every campaign-3b episode recorded on GPU 0 is re-run on GPU 1 "
             "with the same key, noise seed, reset path, preset and code (scripts/rr_pi0_prepare.py, "
             "scripts/rr_pi0_chain.sh).\n")
    L.append(f"GPU-0 keys: {N_GPU0:,} = {n_c3_gpu0:,} keys whose campaign-3b record is a finished GPU-0 episode + "
             f"{len(err)} key whose campaign-3b record is a crash (no outcome, gpu field {c3[err[0]].get('gpu')!r}) and "
             f"whose original outcome is its GPU-0 re-run in campaign3b_rerun_b1 (gpu {rb1[err[0]].get('gpu')!r}, "
             f"success {rb1[err[0]].get('success')}). So every one of the {N_GPU0:,} keys has a GPU-0 outcome "
             f"(as in scripts/rr_pi0_check.py); the crash record itself has none.\n" if err else "")
    kinds = use.kind.value_counts().to_dict() if len(use) else {}
    nbit = int(use.get("bit_identical", pd.Series(dtype=float)).fillna(False).astype(bool).sum()) if len(use) else 0
    nbit_d = int(use.bit_identical.notna().sum()) if len(use) and "bit_identical" in use else 0
    L.append(f"**{label}: {len(use)} of {N_GPU0} GPU-0 keys have a GPU-1 re-run that passed the check** ({kinds}). "
             f"Check rows not passing: {s['failed_rows']}; keys without a re-run yet: {s['missing']}; scene identical in "
             f"{int(use.scene_identical.sum()) if len(use) else 0} of {len(use)} used re-runs (simulator state after "
             f"reset / init / settle, fixtures, bodies, XML, first state: difference exactly 0). Every used re-run "
             f"record has gpu '1': {bool((use.rerun_gpu.astype(str) == '1').all()) if len(use) else '-'}. "
             f"Bit-identical trajectories: {nbit} of {nbit_d}.{chain_note}\n")
    if len(use) and "first_chunk_maxabs" in use:
        fc = use.first_chunk_maxabs.astype(float)
        L.append(f"First policy call, max |difference| of the action chunk to the original: median {fc.median():.3g}, "
                 f"max {fc.max():.3g}, zero in {int((fc == 0).sum())} of {len(fc)} (same observation, same noise seed, "
                 "different card).\n")
    if len(P):
        cov = P.groupby("task_id").size().to_dict()
        cs = P.groupby("seed").size().to_dict()
        L.append(f"Coverage of the paired keys: per task {cov}; per noise seed {cs}.\n")
    P.to_csv(Path(str(stem) + "_pairs.csv"), index=False)
    L.append("## 1. Outcomes of the GPU-0 keys\n")
    t22 = two_by_two(L, P, "Original (GPU 0) x re-run (GPU 1)")
    L.append("Comparison (other policies, complete re-runs): SmolVLA 17 / 4,182 = 0.41 % differ "
             "(results/gpu0_rerun/g0d_G2_numbers.md); π0.5 76 / 1,069 = 7.1 % (results/gpu0_rerun/pi05_campaign6_effect.md).\n")
    # healthy-card reference
    L.append("## 2. Reference on a healthy card (GPU-1 x GPU-1, same key)\n")
    v1, vr1 = CK.records(P0 / "_validate_gpu1"), CK.records(P0 / "_validate_rerun_gpu1")
    v0, vr0 = CK.records(P0 / "_validate"), CK.records(P0 / "_validate_rerun")
    common1 = sorted(k for k in vr1 if k in v1 and not v1[k].get("error") and not vr1[k].get("error"))
    common0 = sorted(k for k in vr0 if k in v0 and not v0[k].get("error") and not vr0[k].get("error"))
    L.append(f"_validate_gpu1 x _validate_rerun_gpu1: {len(common1)} of 2 keys present"
             + (f"; outcome differs in {sum(v1[k]['success'] != vr1[k]['success'] for k in common1)} of {len(common1)}"
                if common1 else "") + ". **Tiny (2 keys): no rate can be read from it.** GPU-0 x GPU-0 of the same two keys "
             f"(_validate x _validate_rerun): differs in {sum(v0[k]['success'] != vr0[k]['success'] for k in common0)} of "
             f"{len(common0)}. π0.5's healthy-card reference (results/gpu_check, GPU-1 x GPU-1, 96 keys): 2 of 96 differ.\n")
    # per task
    L.append("## 3. Failure rate of the GPU-0 keys before (GPU 0) and after (GPU-1 re-run), paired\n")
    L.append("Difference = after - before (points); 95 % bootstrap over scenes within task.\n")
    L.append("| task | keys | before | after | difference [bootstrap] |\n|---|---|---|---|---|")
    trows = []
    for t, d in (list(P.groupby("task_id")) + [("all", P)]) if len(P) else []:
        pt, lo, hi = boot_paired(d, a.n_boot, rng)
        name = "**all**" if t == "all" else f"t{t} {short(c3[d.key.iloc[0]]['task'])}"
        L.append(f"| {name} | {len(d)} | {fr(int(d.before.sum()), len(d))} | {fr(int(d.after.sum()), len(d))} | "
                 f"{100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] |")
        trows.append(dict(task=t, keys=len(d), fail_before=int(d.before.sum()), fail_after=int(d.after.sum()),
                          diff=pt, lo=lo, hi=hi))
    pd.DataFrame(trows).to_csv(Path(str(stem) + "_tasks.csv"), index=False)
    # whole campaign
    L.append("\n## 4. Whole campaign 3b\n")
    fin = {k: r for k, r in c3.items() if not r.get("error")}
    asrec = dict(fin)
    for k in err:
        if k in rb1:
            asrec[k] = rb1[k]
    L.append(f"- As recorded (GPU 0 + GPU 1; crash key from campaign3b_rerun_b1, as the pipeline did): "
             f"{fr(sum(not r['success'] for r in asrec.values()), len(asrec))} failures (pipeline before: 864 / 1,500).")
    g1 = [r for r in fin.values() if str(r.get("gpu")) == "1"]
    L.append(f"- GPU-1 originals only: {fr(sum(not r['success'] for r in g1), len(g1))}.")
    vdir = (SCR / "data/pi0_nominal/campaign3b_valid") if a.partial else (P0 / "campaign3b_valid")
    if (vdir / "build_info.json").exists():
        info = json.loads((vdir / "build_info.json").read_text())
        V = [json.loads(l) for l in open(vdir / "episodes.jsonl")]
        L.append(f"- Valid set ({vdir.relative_to(RUN)}, built {info['built']}, {info.get('label')}): "
                 f"{fr(sum(not r['success'] for r in V), len(V))} failures; {info['missing']} of {info['planned']} keys "
                 f"missing; records with gpu != '1': {sum(str(r.get('gpu')) != '1' for r in V)}.")
        if a.partial and len(P):
            # same keys, with GPU-0 outcomes in place of the re-runs: what the partial valid set would show before
            sub = [r for r in V]
            bef = sum((not r["orig_gpu0_success"]) if r.get("rerun_of_gpu0") else (not r["success"]) for r in sub)
            L.append(f"- Same {len(sub)} keys with the GPU-0 outcomes in place of the re-runs: {fr(bef, len(sub))} "
                     "failures (like-for-like comparison for the partial set).")
    else:
        L.append(f"- Valid set {vdir.relative_to(RUN)}: not built.")
    # diagnosis batches
    L.append("\n## 5. Diagnosis batches and validation sets: before (GPU 0) / after (GPU 1)\n")
    L.append("| batch | keys | before: successes | after: successes (re-runs present) | paired: outcome differs |\n|---|---|---|---|---|")
    for t in ["_diag_replan10_gpu1", "_diag_replan50_gpu1", "_diag_fp32_gpu1", "_validate_gpu1", "_validate_rerun_gpu1"]:
        dfo, so = RO.check_target(t)
        uo, Po = pairs_of(dfo)
        src = CK.records(P0 / RO.SRC[t])
        keys = [l.strip() for l in open(P0 / t / "keys.txt") if l.strip()]
        kb = sum(bool(src[k].get("success")) for k in keys if k in src)
        ka = int((Po.after == 0).sum()) if len(Po) else 0
        dif = (f"{fr(int((Po.before != Po.after).sum()), len(Po))}" if len(Po) else "-")
        L.append(f"| {t[:-5]} | {len(keys)} | {kb} / {len(keys)} | {ka} / {len(Po)}"
                 f"{'' if so['complete'] else f' (PARTIAL: {len(Po)} of {len(keys)})'} | {dif} |")
    # official
    L.append("\n## 6. LeRobot's own evaluation of the checkpoint (lerobot-eval, LIBERO-10, 10 tasks x 10 episodes)\n")
    L.append("| setting | before (GPU 0) | after (GPU 1) | per task before -> after |\n|---|---|---|---|")
    for tag in TAGS:
        b = official(RUN / f"results_before_gpu0_rerun/pi0_diag/official/{tag}/eval_info.json")
        af = official(RES / f"pi0_official_gpu1/{tag}/eval_info.json")
        pt = (" ".join(f"t{t}:{b['per'][t][0]}->{af['per'][t][0]}" for t in sorted(b["per"])) if b and af else "-")
        L.append(f"| {tag} | {fr(b['k'], b['n']) if b else 'absent'} successes | "
                 f"{fr(af['k'], af['n']) + ' successes' if af else 'NOT YET RUN (chain step after the rollouts)'} | {pt} |")
    L.append(f"\nFiles: {out_md.relative_to(RUN)}, {Path(str(stem) + '_pairs.csv').relative_to(RUN)}, "
             f"{Path(str(stem) + '_tasks.csv').relative_to(RUN)}.\n")
    out_md.write_text("\n".join(L) + "\n")
    print("\n".join(L))
    if t22:
        print(json.dumps(dict(label=label, **t22)))


if __name__ == "__main__":
    main()
