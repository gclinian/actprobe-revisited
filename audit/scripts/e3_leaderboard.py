"""[exp-E3] Leaderboard of the own-rollout screening: results/method_own/screen.tsv -> screen.md
(--dry: dry/screen_dry.tsv -> dry/screen_dry.md, first line PARTIAL DATA).

Rows sorted by the seen mean same-task AUROC difference to STAC-Single; privileged rows (simulator state / twin
rollouts) are listed separately and never rank as methods. Every number is copied from the tsv.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]


def num(r, k):
    try:
        return float(r[k])
    except (KeyError, ValueError, TypeError):
        return float("nan")


def f(x, d=1, sign=False):
    if x != x:
        return "–"
    return f"{x:+.{d}f}" if sign else f"{x:.{d}f}"


def nd(r, k, d=1, sign=False):
    return "not defined" if r.get(k) == "not defined" else f(num(r, k), d, sign)


def ci(r, lo, hi):
    a, b = num(r, lo), num(r, hi)
    return "" if a != a else f" [{a:+.1f}, {b:+.1f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--tsv", default=None)
    a = ap.parse_args()
    src = RUN / ("results/method_own/dry/" + (a.tsv or "screen_dry.tsv") if a.dry else "results/method_own/" + (a.tsv or "screen.tsv"))
    lines = src.read_text().splitlines()
    partial = lines[0] if lines and lines[0].startswith("PARTIAL") else None
    rows = list(csv.DictReader(lines[1:] if partial else lines, delimiter="\t"))
    last = {}
    for r in rows:
        last[r["variant"]] = r          # latest row per variant
    rows = list(last.values())
    out = []
    if partial:
        out += [partial, ""]
    out += [f"# Own-rollout screening leaderboard ([exp-E3]; source {src.relative_to(RUN)}; latest row per variant)", "",
            "Development data only (locked folds never read). d = difference to STAC-Single on the same episodes, "
            "interval = paired task bootstrap (run25: also scenes within task) / scene bootstrap (matched pairs). "
            "dec10 = failing-attempt time saved at a 10 % lost-success budget (rule gate + timer + alarm), lost10 = "
            "realised lost successes; compare decision values only at matched realised loss. Frontier (rule DR-M5): failing time saved "
            "against realised loss traced by budgets 1-15 %, mean difference over realised loss 3-12 % (and at 10 %), task "
            "bootstrap of the whole procedure. Rows without a frontier value were run before the frontier was added. "
            "Matched pairs are 'not defined' for the twin-scene rows (a scene-level score compared inside its own scene).", ""]
    hdr = ("| variant | dir. | status | commit | CPU s | seen run25 | d [task] [scene] | seen run50 | unseen run25 | d [task] | "
           "seen frontier d vs gate+timer+STAC, 3-12 % [task] | at 10 % | unseen frontier d [task] | "
           "seen dec10 fixed budget (lost10) | d dec10 [task] | unseen dec10 (lost10) | far sd | matched pairs q.25 | d [scene] | within-between |")
    for title, sel in (("Methods and references", lambda r: r["privileged"] == "0"),
                       ("PRIVILEGED rows (upper bounds; not methods)", lambda r: r["privileged"] == "1")):
        rs = sorted([r for r in rows if sel(r)], key=lambda r: -num(r, "mean_seen_d_run25") if num(r, "mean_seen_d_run25") == num(r, "mean_seen_d_run25") else 1e9)
        out += [f"## {title}", "", hdr, "|" + "---|" * 20]
        for r in rs:
            out.append(
                f"| {r['variant']} | {r['direction']} | {r['status']} | {r['commit']} | {r['cpu_seconds']} | "
                f"{f(num(r, 'mean_seen_run25'))} | {f(num(r, 'mean_seen_d_run25'), sign=True)}{ci(r, 'mean_seen_d_run25_lo', 'mean_seen_d_run25_hi')}"
                f"{ci(r, 'mean_seen_d_run25_scene_lo', 'mean_seen_d_run25_scene_hi')} | {f(num(r, 'mean_seen_run50'))} | "
                f"{f(num(r, 'mean_unseen_run25'))} | {f(num(r, 'mean_unseen_d_run25'), sign=True)}{ci(r, 'mean_unseen_d_run25_lo', 'mean_unseen_d_run25_hi')} | "
                f"{f(num(r, 'mean_seen_fr_primary'), sign=True)}{ci(r, 'mean_seen_fr_primary_lo', 'mean_seen_fr_primary_hi')} | "
                f"{f(num(r, 'mean_seen_fr_at10'), sign=True)} | "
                f"{f(num(r, 'mean_unseen_fr_primary'), sign=True)}{ci(r, 'mean_unseen_fr_primary_lo', 'mean_unseen_fr_primary_hi')} | "
                f"{f(num(r, 'mean_seen_dec10'))} ({f(num(r, 'mean_seen_lost10'))}) | {f(num(r, 'mean_seen_d_dec10'), sign=True)}"
                f"{ci(r, 'mean_seen_d_dec10_lo', 'mean_seen_d_dec10_hi')} | {f(num(r, 'mean_unseen_dec10'))} ({f(num(r, 'mean_unseen_lost10'))}) | "
                f"{f(num(r, 'mean_seen_far_sd'))} | {nd(r, 'rep_within25')} | {nd(r, 'rep_d_within25', sign=True)}"
                f"{ci(r, 'rep_d_within25_lo', 'rep_d_within25_hi')} | {nd(r, 'rep_w_minus_b25', sign=True)} |")
        out.append("")
    dst = src.with_suffix(".md")
    dst.write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
