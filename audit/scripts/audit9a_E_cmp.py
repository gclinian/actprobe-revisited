"""[exp-Audit9a] fork E: compare own coupled-scheme numbers with RESULT.json (exact implementation check) and summarise the
own independent runs (mean of the ends, MC sd of one run's end) for the erratum rows.
  env/bin/python -B scripts/audit9a_E_cmp.py  -> prints; writes scratch/audit9a/E_summary.json
"""
import os
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
own = json.loads((RUN / "scratch/audit9a/E_boot.json").read_text())
R = json.loads((RUN / "results/method_own/eval/RESULT.json").read_text())["panel"]
BJ = json.loads((RUN / "results/method_own/boot_independent.json").read_text())
BQ = {(q["protocol"], q["row"], q["key"]): q for q in BJ["quantities"]}


def rkey(name):
    p = name.split("|")
    if len(p) == 2:
        return p[0], p[1]
    row, m, ref, mr = p
    return row, (f"d_{ref}_{m}" if m == mr else f"d_{ref}_{m}_vs_{mr}")


co = own["schemes"]["coupled"]
mx = dict(point=0.0, scene=0.0, task=0.0)
n = 0
worst = None
for k, v in co.items():
    prot, name = k.split("|", 1)
    row, key = rkey(name)
    m4 = R[row][prot]["all"]["mean4"]
    if key not in m4:
        continue
    n += 1
    for lvl, fk in (("point", key), ("scene", key + "_scene_ci"), ("task", key + "_task_ci")):
        a = np.array(v[lvl], float)
        b = np.array(m4[fk], float)
        d = float(np.max(np.abs(a - b)))
        if d > mx[lvl]:
            mx[lvl] = d
            worst = (k, lvl, a.tolist(), b.tolist())
print(f"coupled vs RESULT.json mean4: {n} quantities, max |diff| {mx}; worst {worst}")

pe = own["schemes"]["perm"]
mxp = dict(scene=0.0, task=0.0)
npq = 0
zchg = dict(n_intervals=0, changes=0)
for k, v in pe.items():
    prot, name = k.split("|", 1)
    row, key = rkey(name)
    q = BQ.get((prot, row, key))
    if q is None:
        continue
    npq += 1
    for lvl in ("scene", "task"):
        mxp[lvl] = max(mxp[lvl], float(np.max(np.abs(np.array(v[lvl]) - np.array(q[lvl]["independent"])))))
print(f"own perm scheme vs boot_independent.json 'independent' (2,000): {npq} quantities, max |diff| {mxp}")

runs = [s for s in own["schemes"] if s.startswith("own")]
print("own independent runs:", len(runs))
ROWS = [  # (label, own key suffix, boot json key (row, key))
    ("same-task all_gbt - ActProbe (ens)", "all_gbt|run25|actprobe|run25", ("all_gbt", "d_actprobe_run25")),
    ("same-task all_gbt - ActProbe (seed mean)", "all_gbt|run25|actprobe_seedmean|run25", ("all_gbt", "d_actprobe_seedmean_run25")),
    ("same-task all_gbt - SAFE-LSTM (ens)", "all_gbt|run25|safe_lstm|run25", ("all_gbt", "d_safe_lstm_run25")),
    ("same-task all_gbt - STAC-Single", "all_gbt|run25|stac_single|run25", ("all_gbt", "d_stac_single_run25")),
    ("same-task all_stack - STAC-Single", "all_stack|run25|stac_single|run25", ("all_stack", "d_stac_single_run25")),
    ("same-task ActProbe (ens) - STAC-Single", "actprobe|run25|stac_single|run25", ("actprobe", "d_stac_single_run25")),
    ("same-task SAFE-LSTM (ens) - STAC-Single", "safe_lstm|run25|stac_single|run25", ("safe_lstm", "d_stac_single_run25")),
    ("pooled all_gbt with prior - ActProbe (ens, raw)", "all_gbt|paper_prior|actprobe|paper", ("all_gbt", "d_actprobe_paper_prior_vs_paper")),
    ("pooled all_gbt without prior - ActProbe (ens)", "all_gbt|paper|actprobe|paper", ("all_gbt", "d_actprobe_paper")),
    ("[stmt 1] same-task all_gbt - SAFE-MLP (ens)", "all_gbt|run25|safe_mlp|run25", ("all_gbt", "d_safe_mlp_run25")),
    ("[stmt 1] same-task all_stack - SAFE-MLP (ens)", "all_stack|run25|safe_mlp|run25", ("all_stack", "d_safe_mlp_run25")),
    ("[stmt 1] same-task STAC-Single - SAFE-MLP (ens)", "stac_single|run25|safe_mlp|run25", ("stac_single", "d_safe_mlp_run25")),
    ("[stmt 2] pooled all_stack with prior - ActProbe (ens, raw)", "all_stack|paper_prior|actprobe|paper", ("all_stack", "d_actprobe_paper_prior_vs_paper")),
    ("[stmt 3] same-task ActProbe (seed mean) - STAC-Single", "actprobe_seedmean|run25|stac_single|run25", ("actprobe_seedmean", "d_stac_single_run25")),
    ("[extra] pooled all_gbt with prior - ActProbe with its own prior", "all_gbt|paper_prior|actprobe|paper_prior", ("all_gbt", "d_actprobe_paper_prior")),
]
summ = []
for prot in ("seen", "unseen"):
    for lab, ok, (br, bk) in ROWS:
        k = f"{prot}|{ok}"
        pts = co[k]["point"]
        rec = dict(protocol=prot, row=lab, point=pts)
        for lvl in ("scene", "task"):
            E = np.array([own["schemes"][s][k][lvl] for s in runs])
            q = BQ.get((prot, br, bk))
            fi = q[lvl]["independent"] if q else None
            f20 = q[lvl]["independent_20x2000_mean"] if q else None
            reg = q[lvl]["registered"] if q else None
            mean, sd = E.mean(0), E.std(0, ddof=1)
            z = ((np.array(fi) - mean) / sd).tolist() if fi else None
            rec[lvl] = dict(own_mean=mean.tolist(), own_sd=sd.tolist(), own_min=E.min(0).tolist(), own_max=E.max(0).tolist(),
                            file_2000=fi, file_20mean=f20, registered=reg, z_file2000=z,
                            coupled_own=co[k][lvl])
        rec["file_point"] = BQ[(prot, br, bk)]["point"] if (prot, br, bk) in BQ else None
        summ.append(rec)
        def f(x):
            return "[" + ", ".join(f"{v:+.2f}" for v in x) + "]"
        t = rec["task"]
        s_ = rec["scene"]
        print(f"{prot:6s} {lab:60s} pt {pts:+.3f} (file {rec['file_point']}) | task own {f(t['own_mean'])} sd {f(t['own_sd'])} "
              f"file2000 {f(t['file_2000']) if t['file_2000'] else None} z {f(t['z_file2000']) if t['z_file2000'] else None} "
              f"| scene own {f(s_['own_mean'])} sd {f(s_['own_sd'])} file2000 {f(s_['file_2000']) if s_['file_2000'] else None} "
              f"z {f(s_['z_file2000']) if s_['z_file2000'] else None} | own range task lo [{t['own_min'][0]:+.2f},{t['own_max'][0]:+.2f}] hi [{t['own_min'][1]:+.2f},{t['own_max'][1]:+.2f}]")
(RUN / "scratch/audit9a/E_summary.json").write_text(json.dumps(dict(coupled_vs_result=dict(n=n, max_abs=mx), rows=summ), indent=1))
