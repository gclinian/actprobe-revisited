"""[exp-Audit8] level-1 compact table of R1 RESULT.json (read-only). Writes scratch/audit8/r1_l1_table.tsv"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json
R = _AUDIT_ROOT
d = json.load(open(f"{R}/results/method_own/eval_rim/RESULT.json"))
def f(x): return f"{x:+.2f}" if isinstance(x,(int,float)) and not isinstance(x,bool) else str(x)
def ci(x): return "NA" if x is None else "[" + ", ".join(f"{v:+.2f}" for v in x) + "]"
out = open(f"{R}/scratch/audit8/r1_l1_table.tsv","w")
cols = ["row","n_eps","n_fail","n_scenes","n_tasks","run0","run25","d_stac25","d_stac25_task","d_act25","d_act25_task","d_actsm25","d_lstm25","d_lstm25_task","fr_free_act","fr_free_act_task","fr_free_act_sm","fr_ch_act","fr_ch_act_task","fr_free_stac","fr_free_stac_task","fr_ch_stac","charge","run0_task","run0_stac","run0_act","d_act25_1unit","d_stac25_1unit","fr_free_gate","prim_st","prim_dec"]
out.write("\t".join(cols)+"\n")
for name, r in d["rows"].items():
    E = {"primary": None, "primary_task_ci": None}
    for k in ("fr_free_vs_actprobe","fr_free_vs_actprobe_seedmean","fr_charged_vs_actprobe","fr_free_vs_stac_single","fr_charged_vs_stac_single","fr_free_vs_gate_timer"):
        r.setdefault(k, E)
    r.setdefault("charge_points", None)
    g = lambda k: r.get(k)
    vals = [name, r["n_eps"], r["n_fail"], r["n_scenes"], r["n_tasks"], f"{r['run0']:.2f}", f"{r['run25']:.2f}",
            f(g("d_stac_single_run25")), ci(g("d_stac_single_run25_task")),
            f(g("d_actprobe_run25")), ci(g("d_actprobe_run25_task")), f(g("d_actprobe_seedmean_run25")),
            f(g("d_safe_lstm_run25")), ci(g("d_safe_lstm_run25_task")),
            f(r["fr_free_vs_actprobe"]["primary"]), ci(r["fr_free_vs_actprobe"]["primary_task_ci"]),
            f(r["fr_free_vs_actprobe_seedmean"]["primary"]),
            f(r["fr_charged_vs_actprobe"]["primary"]), ci(r["fr_charged_vs_actprobe"]["primary_task_ci"]),
            f(r["fr_free_vs_stac_single"]["primary"]), ci(r["fr_free_vs_stac_single"]["primary_task_ci"]),
            f(r["fr_charged_vs_stac_single"]["primary"]), f(r["charge_points"]),
            ci(r["run0_task"]), f(r["stac_single_run0"]), f(r["actprobe_run0"]),
            f(g("d_actprobe_run25_1unit")), f(g("d_stac_single_run25_1unit")),
            f(r["fr_free_vs_gate_timer"]["primary"]), r["primary_same_task"], r["primary_decision"]]
    out.write("\t".join(map(str, vals))+"\n")
    extra = {k: v for k, v in r.items() if k.startswith("d_disp") or k.startswith("d_exact") or k.startswith("d_geom")}
    for k, v in extra.items():
        if not k.endswith("_scene"):
            out.write(f"#\t{name}\t{k}\t{v if isinstance(v,list) else f(v)}\n")
out.close()
