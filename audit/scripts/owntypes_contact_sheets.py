"""F-types T1: contact sheets for a by-eye audit of labels_v2 -> results/own/contact_sheets_v2/

  MUJOCO_EGL_DEVICE_ID=1 python scripts/owntypes_contact_sheets.py [--per 2] [--max 40] [--seed 0]   (rollout env)

For every (suite, failure type) -- types merged as in owntypes_analysis (< 15 failures overall -> other) -- `--per`
random failures (fixed seed; the selection is redrawn only for cells whose sheets no longer match the labels).
Each sheet: 6 agent-view frames at evenly spaced steps + the frame at t_event (red border) and at t_fail (blue
border, if different), rendered from the LOGGED simulator states (apdata.replay, one EGL renderer); caption with
instruction, v2 type / sub-type, t_event (+ basis, step and call), t_fail (+ basis), key events. index.json + index.md
list the sheets.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import textwrap
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apdata import common as C  # noqa: E402

OUT = C.OUT / "contact_sheets_v2"
MIN_TYPE = 15
V = 2


def font(size):
    from PIL import ImageFont
    import matplotlib

    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"), size)


def sheet_name(lab, mt):
    mt = mt.replace("->", "_to_")
    return f"{lab['bench']}__{mt}__{C.task_short(lab['task'])[:50]}__s{lab['seed']}_i{lab['init']}.png"


def caption(lab, tl, mt):
    d = lab["detail"]
    sub = f" / {d['sub']}" if d.get("sub") else ""
    te = lab["t_event"]
    L = [f"\"{tl['instruction']}\"   [{lab['bench']} | {C.task_short(lab['task'])} | seed {lab['seed']} | init {lab['init']}]",
         f"LABEL v{V}: {lab['type']}{sub}" + (f"   (group: {mt})" if mt != lab["type"] else "") +
         f"    stage {lab['stage']}/{lab['n_preds']}    T = {lab['T']} steps (limit {lab['max_steps']})",
         ("t_event = step %d (call %d): %s" % (te, te // C.REPLAN, lab["t_event_basis"])) if te is not None else
         f"t_event: {lab['t_event_basis']}",
         f"t_fail = step {lab['t_fail']}: {lab['t_fail_basis']}"]
    extra = [f"focus predicate: {lab.get('focus_pred')}"]
    for k in ("final_dist_xy", "min_dist_xy"):
        if d.get(k) is not None:
            extra.append(f"{k} {100 * d[k]:.1f} cm")
    if d.get("obj"):
        extra.append(f"object: {d['obj']}")
    if d.get("n_failed_grasps") is not None:
        extra.append(f"failed grasp attempts {d['n_failed_grasps']}")
    extra.append(f"ends in stall: {lab['ends_in_stall']}")
    L.append("    ".join(extra))
    L.append("   ".join(f"P{i + 1}: {p['text']}" + (" [holds at end]" if p["holds_end"] else "") for i, p in enumerate(tl["preds"])))
    ev = [f"{t}: {s}" for t, s in tl["events"]]
    return L, ev


def draw(frames, steps, lab, tl, mt, path, size):
    from PIL import Image, ImageDraw

    head, ev = caption(lab, tl, mt)
    f_head, f_ev, f_step = font(15), font(13), font(15)
    W = len(frames) * size
    ncol, max_rows = 4, 12
    colw = W // ncol
    ev = ev[: ncol * max_rows - 1] + (["..."] if len(ev) > ncol * max_rows - 1 else [])
    rows = int(np.ceil(len(ev) / ncol)) if ev else 1
    hw = []
    for h in head:
        hw += textwrap.wrap(h, width=int(W / 8.2)) or [""]
    H = size + 24 + 20 * len(hw) + 18 + 17 * rows + 10
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    te, tf = lab["t_event"], lab["t_fail"]
    for i, (fr, t) in enumerate(zip(frames, steps)):
        img.paste(Image.fromarray(fr), (i * size, 0))
        tags = []
        if te is not None and t == te:
            dr.rectangle([i * size + 1, 1, (i + 1) * size - 2, size - 2], outline=(220, 0, 0), width=4)
            tags.append("t_event")
        if t == tf and t != te:
            dr.rectangle([i * size + 1, 1, (i + 1) * size - 2, size - 2], outline=(0, 60, 220), width=4)
            tags.append("t_fail")
        elif t == tf:
            tags.append("t_fail")
        col = (200, 0, 0) if "t_event" in tags else (0, 60, 220) if tags else (0, 0, 0)
        dr.text((i * size + 6, size + 3), f"t={t} (call {t // C.REPLAN})" + (" " + "+".join(tags) if tags else ""),
                fill=col, font=f_step)
    y = size + 26
    for h in hw:
        dr.text((6, y), h, fill=(0, 0, 0), font=f_head)
        y += 20
    dr.text((6, y), "events (policy step: event; P = goal predicate, touch = gripper contact, h = height above start):",
            fill=(90, 90, 90), font=f_ev)
    y += 18
    for j, e in enumerate(ev):
        c, r = j // rows, j % rows
        colr = (200, 0, 0) if any(k in e for k in ("DROP", "UNDONE", "NON-GOAL", "STALL", "non-goal")) else (0, 0, 0)
        dr.text((6 + c * colw, y + 17 * r), e[: int(colw / 7)], fill=colr, font=f_ev)
    img = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    tmp = path.with_name(path.name + ".tmp.png")
    img.save(tmp, optimize=True)
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=2)
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--size", type=int, default=224)
    ap.add_argument("--version", type=int, default=2, choices=[2, 3])
    ap.add_argument("--moved", action="store_true",
                    help="v3 only: sheets of episodes whose type changed v2 -> v3, --per per transition, into contact_sheets_v3_moved/")
    ap.add_argument("--stratified", action="store_true",
                    help="v3: --per episodes per (suite, raw v3 type), plus ALL fixture_collision and --n_other random "
                         "`other` (pooled over suites), into contact_sheets_v3/")
    ap.add_argument("--n_other", type=int, default=6)
    args = ap.parse_args()
    global OUT, V
    V = args.version
    OUT = C.OUT / (f"contact_sheets_v{V}" + ("_moved" if args.moved else ""))
    OUT.mkdir(parents=True, exist_ok=True)
    labels = [json.loads(l) for l in open(C.OUT / f"labels_v{V}.jsonl") if l.strip()]
    fails = [x for x in labels if not x["success"]]
    if args.moved:
        v2t = {x["key"]: x["type"] for x in (json.loads(l) for l in open(C.OUT / "labels_v2.jsonl") if l.strip())}
        fails = [x for x in fails if x["key"] in v2t and v2t[x["key"]] != x["type"]]
        mtype = lambda x: f"{v2t[x['key']]}->{x['type']}"  # noqa: E731
    elif args.stratified:
        mtype = lambda x: x["type"]  # noqa: E731
    else:
        cnt = Counter(x["type"] for x in fails)
        keep = {t for t, n in cnt.items() if n >= MIN_TYPE and t != "other"}
        mtype = lambda x: x["type"] if x["type"] in keep else "other"  # noqa: E731
    recs = {r["key"]: r for r in C.read_records()[0]}
    lab_by_key = {x["key"]: x for x in fails}
    idx_p = OUT / "index.json"
    old = json.loads(idx_p.read_text()) if idx_p.exists() else []
    have = defaultdict(list)
    for e in old:
        lab = lab_by_key.get(e["key"])
        ok = lab is not None and mtype(lab) == e["group"] and lab["type"] == e["type"] and \
            lab["t_event"] == e["t_event"] and lab["t_fail"] == e["t_fail"] and (OUT / e["png"]).exists()
        if ok:
            have[(e.get("cell", e["bench"]), e["group"])].append(e)
        elif (OUT / e["png"]).exists():
            (OUT / e["png"]).unlink()
    pool = defaultdict(list)
    for x in fails:
        pool[(x["bench"], mtype(x))].append(x)
    order = {b: i for i, b in enumerate(C.BENCH_ORDER)}
    if args.moved:  # cells = transitions (pooled over suites)
        pool2 = defaultdict(list)
        for x in fails:
            pool2[("all", mtype(x))].append(x)
        pool = pool2
    per_cell = {}
    if args.stratified:  # fixture_collision: all of them; other: n_other pooled over suites
        pool2 = defaultdict(list)
        for k, v in pool.items():
            if k[1] in ("fixture_collision", "other"):
                pool2[("all", k[1])] += v
            else:
                pool2[k] = v
        pool = pool2
        per_cell[("all", "fixture_collision")] = len(pool.get(("all", "fixture_collision"), []))
        per_cell[("all", "other")] = args.n_other
    cells = sorted(pool, key=lambda k: (order.get(k[0], 9), k[1]))
    want = []
    for cell in cells:
        rng = random.Random(f"{args.seed}|{cell[0]}|{cell[1]}")
        per = per_cell.get(cell, args.per)
        h = have[cell][: per]
        for e in have[cell][per:]:
            (OUT / e["png"]).unlink(missing_ok=True)
        cand = sorted([x for x in pool[cell] if x["key"] not in {e["key"] for e in h}], key=lambda x: x["key"])
        rng.shuffle(cand)
        want += [(cell, lab_by_key[e["key"]], False) for e in h] + [(cell, x, True) for x in cand[: max(0, per - len(h))]]
    want = want[: args.max]
    from apdata.replay import TaskReplayer

    t0 = time.time()
    by_task = defaultdict(list)
    for w in want:
        by_task[w[1]["task"]].append(w)
    index = []
    for task, items in by_task.items():
        rpl = None
        for (bench, mt), lab, new in items:
            png = sheet_name(lab, mt)
            index.append(dict(bench=lab["bench"], cell=bench, group=mt, type=lab["type"], sub=lab["detail"].get("sub"), key=lab["key"],
                              png=png, t_event=lab["t_event"], t_fail=lab["t_fail"]))
            if not new and (OUT / png).exists():
                continue
            rec = recs[lab["key"]]
            tl = json.loads((C.OUT / f"timeline_v{V}" / rec["bench"] / (C.stem(rec) + ".json")).read_text())
            with np.load(C.CAMPAIGN / rec["file"], allow_pickle=False) as z:
                m = json.loads(str(z["meta_json"]))
                if rpl is None:
                    rpl = TaskReplayer(m["bddl"], m["goal"], render=True, size=args.size)
                rpl.load_episode(z)
                S = np.asarray(z["sim_state"])
                T = len(S)
                st = {int(round(x)) for x in np.linspace(0, T - 1, 6)} | {int(lab["t_fail"])}
                if lab["t_event"] is not None:
                    st.add(int(lab["t_event"]))
                st = sorted(st)
                frames = [rpl.render(S[t]) for t in st]
            draw(frames, st, lab, tl, mt, OUT / png, args.size)
            print(f"  {png} ({(OUT / png).stat().st_size / 1e3:.0f} KB)", flush=True)
        if rpl is not None:
            rpl.close()
    index.sort(key=lambda e: (order.get(e["bench"], 9), e["group"], e["key"]))
    C.atomic_write_text(idx_p, json.dumps(index, indent=1))
    lines = [f"# Contact sheets v{V} (audit of labels_v{V}" + (", episodes whose type changed v2 -> v3" if args.moved else "") + ")\n", f"| suite | group | v{V} type / sub | t_event | t_fail | sheet |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {e['bench']} | {e['group']} | {e['type']}{' / ' + e['sub'] if e['sub'] else ''} | {e['t_event']} | "
              f"{e['t_fail']} | {e['png']} |" for e in index]
    C.atomic_write_text(OUT / "index.md", "\n".join(lines) + "\n")
    print(f"[{time.strftime('%H:%M:%S')}] {len(index)} contact sheets ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
