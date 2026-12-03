"""F3: contact sheets for a human audit of the failure taxonomy -> results/own/contact_sheets/<type>__<episode>.png

  MUJOCO_EGL_DEVICE_ID=1 python scripts/own_contact_sheets.py [--per_type 3] [--seed 0]

For every failure type up to --per_type randomly chosen episodes (and --per_type successes): 6 agent-view frames at
evenly spaced steps + the frame at t_fail (red border; successes: frame at t_success), rendered by writing the
LOGGED simulator state (with the logged body poses) into a rebuilt env (apdata.replay, single EGL renderer), with
the step under each frame and a caption (instruction, type, t_fail and its basis, key events with steps).
Incremental: sheets whose episode still has the same label are kept; sheets whose label changed are removed and
re-drawn from the pool. index.json lists the current selection.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import textwrap
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apdata import common as C  # noqa: E402

OUT = C.OUT / "contact_sheets"
FONT = None


def font(size):
    from PIL import ImageFont
    import matplotlib

    p = Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"
    return ImageFont.truetype(str(p), size)


def sheet_name(lab):
    return f"{lab['type']}__{C.stem({'file': lab['key'].replace('/', '__').replace('|', '__') + '.npz'})}.png"


def caption_lines(lab, tl):
    d = lab["detail"]
    sub = f" ({d['sub']})" if d.get("sub") else ""
    L = [f"\"{tl['instruction']}\"   [{C.task_short(lab['task'])} | seed {lab['seed']} | init {lab['init']}]",
         f"TYPE: {lab['type']}{sub}    stage {lab['stage']}/{lab['n_preds']} predicates at end    T = {lab['T']} / limit "
         f"{lab['max_steps']} steps    " + (f"t_fail = {lab['t_fail']}  ({lab['t_fail_basis']})" if lab["t_fail"] is not None
                                           else f"t_success = {lab['t_success']}")]
    extra = []
    if lab.get("focus_pred"):
        extra.append(f"focus predicate: {lab['focus_pred']}")
    for k in ("final_dist_xy", "min_dist_xy"):
        if d.get(k) is not None:
            extra.append(f"{k} {100 * d[k]:.1f} cm")
    if d.get("frac_end") is not None:
        extra.append(f"joint progress to threshold: end {d['frac_end']:.2f}, max {d['frac_max']:.2f}")
    if d.get("obj"):
        extra.append(f"object: {d['obj']}")
    extra.append(f"ends in stall: {lab['ends_in_stall']}   gripper switches: {lab['gripper_switches']}")
    L.append("    ".join(extra))
    preds = "   ".join(f"P{i + 1}: {p['text']}" + (" [holds at end]" if p["holds_end"] else "") for i, p in enumerate(tl["preds"]))
    L.append(preds)
    ev = [f"{t}: {s}" for t, s in tl["events"]]
    return L, ev


def draw(frames, steps, tfail_idx, lab, tl, path: Path, size: int):
    from PIL import Image, ImageDraw

    n = len(frames)
    head, ev = caption_lines(lab, tl)
    f_head, f_ev, f_step = font(15), font(13), font(16)
    W = n * size
    # events in columns
    ncol = 4
    colw = W // ncol
    max_rows = 12
    ev = ev[: ncol * max_rows - 1] + (["..."] if len(ev) > ncol * max_rows - 1 else [])
    rows = int(np.ceil(len(ev) / ncol)) if ev else 1
    head_wrapped = []
    for h in head:
        head_wrapped += textwrap.wrap(h, width=int(W / 8.2)) or [""]
    H = size + 24 + 20 * len(head_wrapped) + 18 + 17 * rows + 10
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    for i, (fr, t) in enumerate(zip(frames, steps)):
        img.paste(Image.fromarray(fr), (i * size, 0))
        is_f = i == tfail_idx
        if is_f:
            dr.rectangle([i * size + 1, 1, (i + 1) * size - 2, size - 2], outline=(220, 0, 0), width=4)
        lbl = f"t={t}" + ("  (t_fail)" if is_f and lab["t_fail"] is not None else "  (t_success)" if is_f else "")
        dr.text((i * size + 6, size + 3), lbl, fill=(200, 0, 0) if is_f else (0, 0, 0), font=f_step)
    y = size + 26
    for h in head_wrapped:
        dr.text((6, y), h, fill=(0, 0, 0), font=f_head)
        y += 20
    dr.text((6, y), "events (policy step: event; P = goal predicate, touch = gripper contact, h = height above start):",
            fill=(90, 90, 90), font=f_ev)
    y += 18
    for j, e in enumerate(ev):
        c, r = j // rows, j % rows
        col = (200, 0, 0) if any(k in e for k in ("DROP", "UNDONE", "NON-GOAL", "STALL")) else (0, 0, 0)
        dr.text((6 + c * colw, y + 17 * r), e[: int(colw / 7)], fill=col, font=f_ev)
    img = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    tmp = path.with_name(path.name + ".tmp.png")
    img.save(tmp, optimize=True)
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per_type", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--size", type=int, default=256)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    labels = [json.loads(l) for l in open(C.OUT / "labels_v1.jsonl") if l.strip()]
    lab_by_key = {x["key"]: x for x in labels}
    recs = {r["key"]: r for r in C.read_records()[0]}
    idx_p = OUT / "index.json"
    old = json.loads(idx_p.read_text()) if idx_p.exists() else []
    keep = defaultdict(list)
    for e in old:
        lab = lab_by_key.get(e["key"])
        p = OUT / e["png"]
        if lab is not None and lab["type"] == e["type"] and p.exists():
            keep[e["type"]].append(e)
        elif p.exists():
            p.unlink()
    pool = defaultdict(list)
    for x in labels:
        pool[x["type"]].append(x)
    rng = random.Random(args.seed)
    want = []
    for ty in sorted(pool):
        have = keep[ty][: args.per_type]
        for e in keep[ty][args.per_type:]:
            (OUT / e["png"]).unlink(missing_ok=True)
        cand = sorted([x for x in pool[ty] if x["key"] not in {e["key"] for e in have}], key=lambda x: x["key"])
        rng.shuffle(cand)
        new = cand[: max(0, args.per_type - len(have))]
        want += [(ty, x, True) for x in new] + [(ty, lab_by_key[e["key"]], False) for e in have]
    from apdata.replay import TaskReplayer

    index = []
    by_task = defaultdict(list)
    for ty, lab, new in want:
        by_task[lab["task"]].append((ty, lab, new))
    t0 = time.time()
    for task, items in by_task.items():
        rpl = None
        for ty, lab, new in items:
            png = sheet_name(lab)
            index.append(dict(type=ty, key=lab["key"], png=png, t_fail=lab["t_fail"]))
            if not new and (OUT / png).exists():
                continue
            rec = recs[lab["key"]]
            tl = json.loads((C.TIMELINE / rec["bench"] / (C.stem(rec) + ".json")).read_text())
            with np.load(C.CAMPAIGN / rec["file"], allow_pickle=False) as z:
                m = json.loads(str(z["meta_json"]))
                if rpl is None:
                    rpl = TaskReplayer(m["bddl"], m["goal"], render=True, size=args.size)
                rpl.load_episode(z)
                S = np.asarray(z["sim_state"])
                T = len(S)
                steps = [int(round(x)) for x in np.linspace(0, T - 1, 6)]
                tf = lab["t_fail"] if lab["t_fail"] is not None else lab["t_success"]
                steps_all = sorted(set(steps) | {int(tf)})
                frames = [rpl.render(S[t]) for t in steps_all]
            draw(frames, steps_all, steps_all.index(int(tf)), lab, tl, OUT / png, args.size)
            print(f"  {png} ({(OUT / png).stat().st_size / 1e3:.0f} KB)", flush=True)
        if rpl is not None:
            rpl.close()
    index.sort(key=lambda e: (e["type"], e["key"]))
    C.atomic_write_text(idx_p, json.dumps(index, indent=1))
    print(f"[{time.strftime('%H:%M:%S')}] {len(index)} contact sheets ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
