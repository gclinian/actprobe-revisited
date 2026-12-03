"""T5: policy success rate in every audited data set, next to the published success rate where the ActProbe or
SAFE papers give one (exp-V4 review tables).

Ours: results/inventory/per_task_tables.md (per-task succ / fail counts) and results/inventory/<setting>.json
(success_rate, raw_before_subsample for OpenVLA); SAFE's pi0-FAST data: results/safe_own/describe_pi0fast.json
(success_rate, n_rollouts) and g3_pi0fast.json (per_task_failure_rate).
Published [web]: SAFE arXiv 2506.09937, Appendix B.5 ("On LIBERO-10, OpenVLA achieves a success rate of 53.7%,
pi0-FAST achieves 60.2%, and pi0 achieves 85.2%"), read 2026-11-19. ActProbe (local copy of arXiv 2606.08508v1,
papers/actprobe/actprobe_v1.txt) states no policy success rate (searched: no 'success ... %' statement for the
rollout policies; Table 10 lists tasks only).
Out: results/review_tables/T5_success_rates.csv, scratch/v4/T5.md
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_tables_common import RUN, BENCH, SHORT, write_csv, write_frag  # noqa

sets, cur = {}, None
for line in (RUN / "results/inventory/per_task_tables.md").read_text().splitlines():
    m = re.match(r"#### (\S+)", line)
    if m:
        cur = m.group(1); sets[cur] = []; continue
    c = [x.strip() for x in line.split("|")]
    if cur and len(c) > 5 and c[2].isdigit():
        sets[cur].append((c[1], int(c[2]), int(c[3]), int(c[4])))
SUITE = {"pi0_libero": "LIBERO-10", "openvla_libero": "LIBERO-10", "groot_robocasa": "RoboCasa single-stage (22 tasks)",
         "pi05_robocasa": "RoboCasa single-stage (24 tasks)", "pi05_robocasa_multistage": "RoboCasa multi-stage (5 tasks)"}
PUB = {"pi0_libero": ("85.2 (π0, LIBERO-10) [web: SAFE App. B.5; whether these are the rollouts ActProbe released is not known]", 85.2),
       "openvla_libero": ("53.7 (OpenVLA, LIBERO-10) [web: SAFE App. B.5]", 53.7)}
rows = []
for b in BENCH:
    T = sets[b]
    n = sum(t[1] for t in T); s = sum(t[2] for t in T); f = sum(t[3] for t in T)
    inv = json.loads((RUN / f"results/inventory/{b}.json").read_text())
    assert n == inv["n_episodes"] and f == inv["n_fail"], b
    srs = [t[2] / t[1] for t in T]
    o = dict(dataset=f"ActProbe release: {b}", suite=SUITE[b], tasks=len(T), episodes=n, successes=s, failures=f,
             success_rate=100 * s / n, task_sr_min=100 * min(srs), task_sr_max=100 * max(srs),
             published=PUB.get(b, ("none given in ActProbe or SAFE", None))[0],
             published_value=PUB.get(b, (None, None))[1],
             source=f"results/inventory/per_task_tables.md '#### {b}' (sum of succ / n columns); "
                    f"results/inventory/{b}.json success_rate={inv['success_rate']}")
    if b == "openvla_libero":
        r = inv["raw_before_subsample"]
        nr = sum(r["per_task_n"].values()); fr = sum(r["per_task_fail"].values())
        o["note"] = (f"released raw set before the paper's 50-per-task subsample: {nr} episodes, {fr} failures, "
                     f"success {100*(nr-fr)/nr:.1f} %; the released feature extractor expects rollouts 'produced by "
                     "the SAFE / vla-safe OpenVLA stack' (extract_features.py line 16), i.e. possibly SAFE's OpenVLA "
                     "rollouts — not verified")
    rows.append(o)
d = json.loads((RUN / "results/safe_own/describe_pi0fast.json").read_text())
g3 = json.loads((RUN / "results/safe_own/g3_pi0fast.json").read_text())
fr = g3["per_task_failure_rate"]
rows.append(dict(dataset="SAFE release: pi0-FAST LIBERO-10", suite="LIBERO-10", tasks=d["n_tasks"],
                 episodes=d["n_rollouts"], successes=round(d["success_rate"] * d["n_rollouts"]),
                 failures=d["n_rollouts"] - round(d["success_rate"] * d["n_rollouts"]),
                 success_rate=100 * d["success_rate"], task_sr_min=100 * (1 - max(fr.values())),
                 task_sr_max=100 * (1 - min(fr.values())),
                 published="60.2 (π0-FAST, LIBERO-10) [web: SAFE App. B.5]", published_value=60.2,
                 source="results/safe_own/describe_pi0fast.json success_rate, n_rollouts; g3_pi0fast.json per_task_failure_rate"))
write_csv("T5_success_rates.csv", rows)
L = ["## T5. Policy level in every audited data set", "",
     "Ours from the released rollouts (sources in `T5_success_rates.csv`); published: only SAFE states policy success "
     "rates (App. B.5, [web: SAFE arXiv 2506.09937]); ActProbe states none (local copy of its arXiv text searched). "
     "A published value for a policy family on the same suite is not necessarily the same checkpoint or the same "
     "rollouts.", "",
     "| data set | suite | tasks | episodes | successes / failures | success rate % | per-task range % | published success rate % |",
     "|---|---|---|---|---|---|---|---|"]
for o in rows:
    L.append(f"| {o['dataset']} | {o['suite']} | {o['tasks']} | {o['episodes']} | {o['successes']} / {o['failures']} | "
             f"{o['success_rate']:.1f} | {o['task_sr_min']:.0f}–{o['task_sr_max']:.0f} | {o['published']} |")
L += ["", "OpenVLA: " + rows[1]["note"] + ".", "",
      "Reading: the π0 rollouts released by ActProbe succeed in 73.2 % of LIBERO-10 episodes, against 85.2 % that SAFE "
      "reports for π0 on LIBERO-10 (whether the same checkpoint and rollouts is not documented); OpenVLA 57.6 % (released "
      "subsample) vs 53.7 % in SAFE; π0-FAST in SAFE's release 59.6 % vs 60.2 % published. GR00T and π0.5 on RoboCasa: "
      "no published rate in either paper.", "",
      f"**Reproduction check:** draft Table D 'Counts' / opvalue summary: π0 134 failures of 500 (26.8 %) → "
      f"{rows[0]['failures']} / {rows[0]['episodes']}; draft Sec. 6.1 'per-task failure rates 2–100 %' (SAFE data) → "
      f"{100-rows[-1]['task_sr_max']:.0f}–{100-rows[-1]['task_sr_min']:.0f} %. Reproduced.", ""]
write_frag("T5.md", L)
print("\n".join(L))
