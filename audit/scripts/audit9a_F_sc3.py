"""[exp-Audit9a] fork F: own rendering of headline_S-C3.md from the sweep csvs (before = snapshot, after = rebuilt).
Reads only; writes scratch/audit9a/F_sc3_own.md. CPU, one thread."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import csv

ROOT = _AUDIT_ROOT
B = f"{ROOT}/results_before_gpu0_rerun/rep_probes_sweep"
A = f"{ROOT}/results/rep_probes_sweep"
OUT = f"{ROOT}/scratch/audit9a/F_sc3_own.md"


def rd(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def p(x, sign=True):
    v = 100 * float(x)
    s = f"{v:+.1f}" if sign else f"{v:.1f}"
    return s.replace("-", "−")


lines = []
sb, sa = rd(f"{B}/selection.csv"), rd(f"{A}/selection.csv")
lines.append("## selection")
for b, a in zip(sb, sa):
    assert (b["rule"], b["level"], b["fold"]) == (a["rule"], a["level"], a["fold"])
    lines.append(f"{a['rule']} {a['level']} {a['fold']} | {b['config']} | {a['config']} | {'yes' if b['config'] != a['config'] else 'no'}")

tb, ta = rd(f"{B}/test_results.csv"), rd(f"{A}/test_results.csv")
lines.append("## test")
kb = {(r["rule"], r["level"], r["window"]): r for r in tb}
for a in ta:
    b = kb[(a["rule"], a["level"], a["window"])]

    def sh(r):
        if r["n_seeds"] == "1" or r["sd_seeds"] in ("", "nan"):
            return f"{p(r['share'], False)} (seeds {r['n_seeds']})"
        return f"{p(r['share'], False)} ± {p(r['sd_seeds'], False)}"

    def d(r):
        return f"{p(r['diff'])} [{p(r['diff_init_lo'])}, {p(r['diff_init_hi'])}] [{p(r['diff_task_lo'])}, {p(r['diff_task_hi'])}]"

    def au(r):
        return f"{p(r['auc_diff'])} [{p(r['auc_diff_init_lo'])}, {p(r['auc_diff_init_hi'])}] [{p(r['auc_diff_task_lo'])}, {p(r['auc_diff_task_hi'])}]"

    lines.append(f"{a['rule']} {a['level']} {a['window']} cfg {b['configs']}->{a['configs']} n_pairs {b['n_pairs']}->{a['n_pairs']} | "
                 f"{sh(b)} → {sh(a)} | stac {p(b['stac'], False)} → {p(a['stac'], False)} | {d(b)} → {d(a)} | {au(b)} → {au(a)}")

xb, xa = rd(f"{B}/transparency_test_all_configs.csv"), rd(f"{A}/transparency_test_all_configs.csv")
lines.append("## transparency")
for w in ["q=0.25", "q=0.50"]:
    for name, rows in [("before", xb), ("after", xa)]:
        rr = [r for r in rows if r["window"] == w]
        sh = sorted(100 * float(r["share"]) for r in rr)
        n = len(sh)
        med = (sh[n // 2 - 1] + sh[n // 2]) / 2 if n % 2 == 0 else sh[n // 2]
        diffs = [100 * float(r["diff"]) for r in rr]
        above = sum(1 for x in diffs if x > 0)
        coll = sum(int(r["n_folds_collapsed"]) for r in rr)
        lines.append(f"{w} {name}: n={n} min {sh[0]:.1f} median {med:.1f} max {sh[-1]:.1f}; above STAC {above}; largest excess {max(diffs):+.1f}; collapsed folds {coll}; diffs {sorted(round(x, 2) for x in diffs)}")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
