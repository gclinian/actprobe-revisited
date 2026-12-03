"""[exp-G0B] results/rep_pi0 in "π0 not yet re-run" mode (stages S-C2 ... S-E, until the π0 re-run of stage S-F).

  python scripts/g0b_rep_pi0_pending.py [--n-boot 2000]          (analysis env; CPU)

Writes results/rep_pi0/campaign_P3_level_table.csv: the SmolVLA rows exactly as rep_pi0_analysis.section_P3 computes
them (same function, same Data object built from results/rep; no π0 input is opened) plus one explicit pending row
per π0 statistic (value NaN, n_pairs 0, status "pi0: NOT YET RE-RUN ..."); column `status` = "final" for the SmolVLA
rows. Also summary.md (pending banner + the level table) and PI0_PENDING.txt. Consumers: replan_analysis,
sensor_analysis (SmolVLA reference rows, asserted), rep_decomp (SmolVLA row; π0 parts pending with
G0B_PI0_PENDING=1). Refuses to overwrite a real rep_pi0 build (dataset_checks.json present without PI0_PENDING.txt).
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rep_common as RC  # noqa: E402
import rep_analysis as RA  # noqa: E402
import rep_pi0_analysis as P0A  # noqa: E402
import g0b_pending as GP  # noqa: E402

import pandas as pd  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=RC.N_BOOT)
    a = ap.parse_args()
    t0 = time.time()
    out = P0A.OUT
    out.mkdir(parents=True, exist_ok=True)
    if (out / "dataset_checks.json").exists() and not (out / "PI0_PENDING.txt").exists():
        sys.exit(f"refusing: {out} holds a real rep_pi0 build")
    DS = RA.Data(a.n_boot, policy="smolvla")
    md, csvs = [], {}
    P0A.section_P3([DS], md, csvs, "")
    lt = csvs["P3_level_table"].copy()
    lt["status"] = GP.FINAL_TEXT
    lt = pd.concat([lt, pd.DataFrame(GP.p3_pending_rows())], ignore_index=True)
    lt.to_csv(out / "campaign_P3_level_table.csv", index=False)
    # md: add the pending π0 row to the level table
    for i, line in enumerate(md):
        if line.startswith("| policy |"):
            ncol = line.count("|") - 1
            tbl = line.rstrip("\n").split("\n")
            tbl.append("| " + " | ".join(GP.md_pending_row(ncol)) + " |")
            md[i] = "\n".join(tbl) + "\n"
    head = [f"# results/rep_pi0 -- π0 NOT YET RE-RUN (pending mode)\n",
            f"**{GP.PENDING_TEXT}.** Built {time.strftime('%Y-%m-%d %H:%M')} by `python scripts/g0b_rep_pi0_pending.py` "
            f"({a.n_boot} bootstrap resamples): only the SmolVLA rows of the P3 level table are computed (from results/rep, "
            "campaigns 1 + 2 valid sets, same code as rep_pi0_analysis.section_P3); every π0 statistic (P1, P2, P3 π0 row) "
            "is pending and is filled in stage S-F by `bash scripts/rep_pi0_pipeline.sh` on data/pi0_nominal/campaign3b_valid.\n"]
    RC.atomic_write_text(out / "summary.md", "\n".join(head + md) + "\n")
    RC.atomic_write_text(out / "PI0_PENDING.txt", f"{GP.PENDING_TEXT}\nwritten {time.strftime('%F %T')} by "
                                                 "scripts/g0b_rep_pi0_pending.py; files: campaign_P3_level_table.csv, summary.md\n")
    print(f"rep_pi0 pending build: SmolVLA P3 rows {int((lt.policy == 'SmolVLA').sum())}, pending pi0 rows "
          f"{int((lt.policy == 'pi0').sum())}, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
