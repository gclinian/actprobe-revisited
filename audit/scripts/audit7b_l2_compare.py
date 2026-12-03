"""[exp-Audit7b] Compare the own level-2 values (scratch/audit7b/l2_values.json, l2_boot.json) with RESULT.json;
writes scratch/audit7b/l2_table.tsv (quantity, own, RESULT.json, |diff|) and prints it."""
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
R = json.load(open(RUN / "results/method_own/eval/RESULT.json"))
V = json.load(open(RUN / "scratch/audit7b/l2_values.json"))
B = json.load(open(RUN / "scratch/audit7b/l2_boot.json"))
P = R["panel"]
rows = []


def add(q, own, res):
    rows.append((q, own, res, abs(own - res) if own is not None and res is not None else None))


SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
for prot in ("seen", "unseen"):
    for r in ("all_gbt", "all_stack", "stac_single", "actprobe", "safe_mlp", "safe_lstm", "lookup"):
        v = V[f"run25/{r}/{prot}"]
        for s in SUITES:
            add(f"run25 {r} {prot} {s}", v["per_suite"][s], P[r][prot]["all"][s]["run25"])
            if r == "all_gbt":
                add(f"run25 pairs {r} {prot} {s}", v["pairs"][s], P[r][prot]["all"][s]["run25_pairs"])
        add(f"run25 {r} {prot} mean4", v["mean4"], P[r][prot]["all"]["mean4"]["run25"])
        if V.get(f"run25_exact/{r}/{prot}") is not None:
            add(f"run25_exact {r} {prot} mean4", V[f"run25_exact/{r}/{prot}"], P[r][prot]["all"]["mean4"]["run25_exact"])
    for b in ("actprobe", "safe_mlp", "safe_lstm"):
        add(f"run25 {b}_seedmean {prot} mean4", V[f"run25/{b}_seedmean/{prot}"]["mean4"],
            P[f"{b}_seedmean"][prot]["all"]["mean4"]["run25"])
        add(f"run25_exact {b}_seedmean {prot} mean4", V[f"run25_exact/{b}_seedmean/{prot}"],
            P[f"{b}_seedmean"][prot]["all"]["mean4"]["run25_exact"])
    for r in ("all_gbt", "stac_single", "actprobe", "all_stack", "safe_lstm", "safe_mlp", "lookup"):
        add(f"paper {r} {prot} mean4", V[f"paper/{r}/{prot}"]["mean4"], P[r][prot]["all"]["mean4"]["paper"])
        add(f"paper_prior {r} {prot} mean4", V[f"paper_prior/{r}/{prot}"]["mean4"], P[r][prot]["all"]["mean4"]["paper_prior"])
    for r in ("actprobe", "stac_single", "all_gbt"):
        a = V[f"alarms/{r}/{prot}"]
        add(f"fpr (alpha .15) {r} {prot} mean4", a["fpr"], P[r][prot]["all"]["mean4"]["fpr"])
        add(f"far_sd {r} {prot} mean4", a["far_sd"], P[r][prot]["all"]["mean4"]["far_sd"])
Rp = R["replicate"]
for r in ("stac_single", "all_gbt", "all_stack", "actprobe", "safe_lstm", "safe_mlp"):
    for view in ("all", "locked", "other"):
        m = V[f"matched/{r}/{view}"]
        x = Rp[r][view]
        add(f"matched within25 {r} {view}", m["within"][0], x["within25"])
        add(f"matched within25 pairs {r} {view}", m["within"][1], x["within25_pairs"])
        add(f"matched all25 {r} {view}", m["all"][0], x["all25"])
        add(f"matched n_scenes {r} {view}", m["n_scenes"], x["n_scenes"])
        add(f"matched n_eps {r} {view}", m["n_eps"], x["n_eps"])
F = R["frontier"]
for prot in ("seen", "unseen"):
    for r in ("all_gbt", "actprobe", "stac_single", "safe_lstm", "gate_timer"):
        add(f"frontier level {r} {prot} mean4", V[f"frontier_level/{r}/{prot}"]["mean4"], F[prot]["all"][r]["mean4"]["level"])
        for s in SUITES:
            add(f"frontier level {r} {prot} {s}", V[f"frontier_level/{r}/{prot}"]["per_suite"][s], F[prot]["all"][r][s]["level"])
    for a, b in (("all_gbt", "actprobe"), ("all_gbt", "stac_single"), ("all_gbt", "safe_lstm"), ("actprobe", "stac_single")):
        d = V[f"frontier_diff/{a}-{b}/{prot}"]
        for k in ("primary", "at5", "at10"):
            add(f"frontier {k} {a} - {b} {prot}", d[k], F[prot]["all"][a]["mean4"][f"vs_{b}"][k])
# differences (point)
for prot in ("seen", "unseen"):
    for a, b in (("all_gbt", "actprobe"), ("all_gbt", "stac_single"), ("all_gbt", "safe_lstm"), ("all_stack", "stac_single"),
                 ("actprobe", "stac_single"), ("safe_lstm", "stac_single"), ("safe_mlp", "stac_single")):
        own = V[f"run25/{a}/{prot}"]["mean4"] - V[f"run25/{b}/{prot}"]["mean4"]
        add(f"d run25 {a} - {b} {prot}", own, P[a][prot]["all"]["mean4"][f"d_{b}_run25"])
    own = V[f"run25/all_gbt/{prot}"]["mean4"] - V[f"run25/actprobe_seedmean/{prot}"]["mean4"]
    add(f"d run25 all_gbt - actprobe_seedmean {prot}", own, P["all_gbt"][prot]["all"]["mean4"]["d_actprobe_seedmean_run25"])
    own = V[f"paper_prior/all_gbt/{prot}"]["mean4"] - V[f"paper/actprobe/{prot}"]["mean4"]
    add(f"d paper all_gbt prior - actprobe raw {prot}", own, P["all_gbt"][prot]["all"]["mean4"]["d_actprobe_paper_prior_vs_paper"])
    own = V[f"paper/all_gbt/{prot}"]["mean4"] - V[f"paper/actprobe/{prot}"]["mean4"]
    add(f"d paper all_gbt raw - actprobe raw {prot}", own, P["all_gbt"][prot]["all"]["mean4"]["d_actprobe_paper"])

out = ["quantity\town\tRESULT.json\tabs_diff"]
for q, o, r, d in rows:
    out.append(f"{q}\t{o:.6f}\t{r:.6f}\t{d:.2e}" if d is not None else f"{q}\t{o}\t{r}\t")
(RUN / "scratch/audit7b/l2_table.tsv").write_text("\n".join(out) + "\n")
print("\n".join(out))
print("max abs diff (AUROC/percent quantities, excluding counts):",
      max(d for q, o, r, d in rows if d is not None and "pairs" not in q and "n_" not in q))
# intervals
ci = {
    "run25 all_gbt - actprobe(ens) seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_run25_task_ci"],
    "run25 all_gbt - stac_single seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_stac_single_run25_task_ci"],
    "run25 all_gbt - safe_lstm(ens) seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_safe_lstm_run25_task_ci"],
    "paper all_gbt prior - actprobe(ens) raw seen": P["all_gbt"]["seen"]["all"]["mean4"]["d_actprobe_paper_prior_vs_paper_task_ci"],
}
print("\nTask-level bootstrap intervals: RESULT.json vs own (mean +- sd over 20 bootstraps of 2,000 draws)")
for k, v in ci.items():
    for mode in ("independent per suite", "coupled across suites"):
        b = B[f"{k} | {mode}"]
        print(f"{k} | {mode}: RESULT [{v[0]:+.3f}, {v[1]:+.3f}]  own lo {b['lo_mean']:+.3f} +- {b['lo_sd']:.3f}, "
              f"hi {b['hi_mean']:+.3f} +- {b['hi_sd']:.3f}; z_lo {(v[0] - b['lo_mean']) / b['lo_sd']:+.1f}, "
              f"z_hi {(v[1] - b['hi_mean']) / b['hi_sd']:+.1f}")
print([k for k in B if k.startswith("diagnostic")], [B[k] for k in B if k.startswith("diagnostic")])
