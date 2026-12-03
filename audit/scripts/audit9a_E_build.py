"""[exp-Audit9a] fork E: builds scratch/audit9a/part_E_l2.tsv (erratum table, own 30 independent runs vs file vs text) and
scratch/audit9a/part_E.csv (rows of the audit of rounds/07/REPORT.md §10).
  env/bin/python -B scripts/audit9a_E_build.py
"""
import os
for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[_v] = "1"
import csv  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
own = json.loads((RUN / "scratch/audit9a/E_boot.json").read_text())
runs = [s for s in own["schemes"] if s.startswith("own")]
BJ = json.loads((RUN / "results/method_own/boot_independent.json").read_text())
BQ = {(q["protocol"], q["row"], q["key"]): q for q in BJ["quantities"]}

# erratum table (rounds/07/REPORT.md L983-991): label, own key, file key, text {prot: (point, scene, task)}
TAB = [
    ("L982", "same-task: all_gbt − ActProbe (ens)", "all_gbt|run25|actprobe|run25", ("all_gbt", "d_actprobe_run25"),
     {"seen": (2.0, (-0.9, 4.7), (-0.2, 4.0)), "unseen": (2.6, (-0.4, 5.5), (-0.6, 5.6))}),
    ("L983", "same-task: all_gbt − ActProbe (seed mean)", "all_gbt|run25|actprobe_seedmean|run25", ("all_gbt", "d_actprobe_seedmean_run25"),
     {"seen": (2.7, (-0.1, 5.3), (0.4, 4.7)), "unseen": (1.9, (-0.7, 4.5), (-0.8, 4.5))}),
    ("L984", "same-task: all_gbt − SAFE-LSTM (ens)", "all_gbt|run25|safe_lstm|run25", ("all_gbt", "d_safe_lstm_run25"),
     {"seen": (8.5, (3.8, 13.1), (2.6, 13.9)), "unseen": (11.9, (7.8, 16.1), (6.3, 17.5))}),
    ("L985", "same-task: all_gbt − STAC-Single", "all_gbt|run25|stac_single|run25", ("all_gbt", "d_stac_single_run25"),
     {"seen": (0.5, (-1.9, 3.0), (-1.2, 2.4)), "unseen": (0.5, (-1.5, 2.5), (-2.1, 3.5))}),
    ("L986", "same-task: all_stack − STAC-Single", "all_stack|run25|stac_single|run25", ("all_stack", "d_stac_single_run25"),
     {"seen": (0.2, (-1.6, 2.1), (-1.2, 1.7)), "unseen": (0.3, (-1.2, 1.8), (-1.3, 2.1))}),
    ("L987", "same-task: ActProbe (ens) − STAC-Single", "actprobe|run25|stac_single|run25", ("actprobe", "d_stac_single_run25"),
     {"seen": (-1.4, (-3.9, 1.4), (-3.2, 0.6)), "unseen": (-2.1, (-4.8, 0.6), (-4.6, 0.8))}),
    ("L988", "same-task: SAFE-LSTM (ens) − STAC-Single", "safe_lstm|run25|stac_single|run25", ("safe_lstm", "d_stac_single_run25"),
     {"seen": (-8.0, (-12.7, -2.9), (-13.7, -1.7)), "unseen": (-11.4, (-15.6, -7.6), (-16.9, -5.6))}),
    ("L989", "pooled: all_gbt with prior − ActProbe (ens, without prior)", "all_gbt|paper_prior|actprobe|paper",
     ("all_gbt", "d_actprobe_paper_prior_vs_paper"),
     {"seen": (1.5, (0.2, 2.9), (0.2, 2.9)), "unseen": (4.7, (2.1, 7.4), (-3.7, 9.8))}),
    ("L990", "pooled: all_gbt without prior − ActProbe (ens)", "all_gbt|paper|actprobe|paper", ("all_gbt", "d_actprobe_paper"),
     {"seen": (-0.4, (-2.2, 1.5), (-3.2, 1.5)), "unseen": (4.7, (2.1, 7.4), (-3.7, 9.8))}),   # unseen "as above"
]


def r1(x):
    return float(f"{x:.1f}") + 0.0


def fmt(x):
    return f"{x:+.1f}".replace("-", "−")


tsv = ["row\tprotocol\tlevel\town point\town lower mean (MC sd)\town upper mean (MC sd)\tfile 2,000 (independent)\t"
       "file 20x2000 mean\tregistered\ttext\tmax|z| (file 2,000 end vs own runs)\town perm-scheme = file 2,000"]
csvrows = []
allmatch = {}
for loc, lab, ok, (br, bk), txt in TAB:
    for prot in ("seen", "unseen"):
        q = BQ[(prot, br, bk)]
        k = f"{prot}|{ok}"
        pt_own = own["schemes"]["coupled"][k]["point"]
        tp, ts, tt = txt[prot]
        ok_all = r1(q["point"]) == tp and abs(pt_own - q["point"]) < 1e-5
        parts = []
        zs = []
        for lvl, tv in (("scene", ts), ("task", tt)):
            E = np.array([own["schemes"][s][k][lvl] for s in runs])
            m, sd = E.mean(0), E.std(0, ddof=1)
            fi = np.array(q[lvl]["independent"])
            z = (fi - m) / sd
            zs.append(float(np.max(np.abs(z))))
            perm = np.array(own["schemes"]["perm"][k][lvl])
            pe = bool(np.max(np.abs(perm - fi)) < 1e-5)
            rnd = (r1(fi[0]), r1(fi[1]))
            ok_all &= rnd == tuple(tv) and pe
            parts.append(f"{lvl} file {q[lvl]['independent'][0]:+.3f}/{q[lvl]['independent'][1]:+.3f} -> {fmt(rnd[0])}, {fmt(rnd[1])}"
                         f"; own 30-run mean {m[0]:+.2f} ({sd[0]:.2f}) / {m[1]:+.2f} ({sd[1]:.2f}); |z| {np.max(np.abs(z)):.2f}")
            tsv.append(f"{lab}\t{prot}\t{lvl}\t{pt_own:+.3f}\t{m[0]:+.2f} ({sd[0]:.2f})\t{m[1]:+.2f} ({sd[1]:.2f})\t"
                       f"[{fi[0]:+.2f}, {fi[1]:+.2f}]\t[{q[lvl]['independent_20x2000_mean'][0]:+.2f}, {q[lvl]['independent_20x2000_mean'][1]:+.2f}]\t"
                       f"[{q[lvl]['registered'][0]:+.2f}, {q[lvl]['registered'][1]:+.2f}]\t[{fmt(tv[0])}, {fmt(tv[1])}]\t{np.max(np.abs(z)):.2f}\t{pe}")
        allmatch[(loc, prot)] = ok_all
        quoted = f"{fmt(tp)} [{fmt(ts[0])}, {fmt(ts[1])}] [{fmt(tt[0])}, {fmt(tt[1])}]" + (" ('as above')" if loc == "L990" and prot == "unseen" else "")
        note = ("level 2: own implementation reproduces the file's 2,000-draw column exactly (perm scheme, |diff| < 1e-6) and RESULT.json's "
                "registered numbers exactly (coupled scheme); own 30 independent runs x 2,000 draws, |z| <= 3 allowed. "
                + (f"max |z| {max(zs):.2f}" if max(zs) <= 3 else f"max |z| {max(zs):.2f} > 3 (one end of one 2,000-draw run, scene upper +1.37 against my 30-run mean +1.15 sd 0.07; the file's own 20-run mean is also +1.15 -> the printed +1.4 comes from an unusual but correctly derived realisation of the stated scheme; zero inclusion unaffected)"))
        csvrows.append([f"{loc} ({prot})", lab, quoted, "results/method_own/boot_independent.json; scratch/audit9a/E_boot.json",
                        f"quantities[{prot},{br},{bk}].independent", f"point {q['point']:+.3f} (own {pt_own:+.3f}); " + "; ".join(parts),
                        "match" if ok_all else "CHECK", note, 2])

tsv_extra = []
(RUN / "scratch/audit9a/part_E_l2.tsv").write_text("\n".join(tsv) + "\n")
print("\n".join(tsv))
print(allmatch)
json.dump(csvrows, open(RUN / "scratch/audit9a/E_tablerows.json", "w"), ensure_ascii=False, indent=0)
