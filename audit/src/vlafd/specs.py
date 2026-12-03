"""Episode specifications for nominal LIBERO and LIBERO-CF tasks.

Each episode spec has a scene (BDDL file + init-state file) and a list of *candidate tasks*.
candidates[0] is the REQUESTED task (the instruction given to the policy); the others are
alternative feasible tasks in the same scene (for CF episodes: the training task of that layout;
for nominal episodes: the LIBERO-CF counterfactual task(s) of that layout).

A candidate = dict(instruction, goal=[predicate strings], subject=<object instance whose touch
indicates the policy is going for this task>, role in {"requested","train","cf"}).
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
_SIBLING_ROOT = _os.environ.get("ACTPROBE_SIBLING_ROOT", _os.path.join(_os.path.dirname(_AUDIT_ROOT), "vla-language-failure-detection"))  # [release] the earlier (sibling) run's directory

import json
import os
import re
from pathlib import Path

RUN_DIR = Path(os.environ.get("RUN_DIR", _SIBLING_ROOT))
LIBERO_CF_ROOT = RUN_DIR / "third_party/VLA-CF/libero/libero"
BDDL_ROOT = LIBERO_CF_ROOT / "bddl_files"
INIT_ROOT = LIBERO_CF_ROOT / "init_files"
COND_ROOT = LIBERO_CF_ROOT / "conditions"
TASK_MAP = json.load(open(RUN_DIR / "src/cf_task_map.json"))

MAX_STEPS = {"object": 280, "spatial": 220, "long": 500, "goal": 300}


def lang_from_fname(f: str) -> str:
    x = os.path.basename(f)
    if x[0].isupper():
        x = x[x.find("SCENE") + (8 if "SCENE10" in x else 7):]
    language = " ".join(x.split("_")).split("-")[-1]
    return language[: language.find(".bddl")]


def _goal_of(bddl_rel: str) -> list[str]:
    txt = open(BDDL_ROOT / bddl_rel).read()
    m = re.search(r"\(:goal\s*\(And(.*)\)\s*\)\s*\)\s*$", txt, flags=re.S)
    g = m.group(1) if m else ""
    return [" ".join(p.lower().split()) for p in re.findall(r"\(([^()]+)\)", g)]


def _subject(pred: str) -> str:
    return pred.split()[1]


SPATIAL_SUBJ = {"cookie box": "cookies_1", "ramekin": "glazed_rim_porcelain_ramekin_1", "black bowl": "akita_black_bowl_2"}

# training-task instruction confusable with each cf_long task (from conditions[1] / source scene)
LONG_ALT = {
    "01": ("libero_10/KITCHEN_SCENE4_put_the_black_bowl_in_the_bottom_drawer_of_the_cabinet_and_close_it.bddl"),
    "02": ("libero_10/LIVING_ROOM_SCENE6_put_the_white_mug_on_the_plate_and_put_the_chocolate_pudding_to_the_right_of_the_plate.bddl"),
    "03": ("libero_10/LIVING_ROOM_SCENE2_put_both_the_alphabet_soup_and_the_tomato_sauce_in_the_basket.bddl"),
    "04": ("libero_10/LIVING_ROOM_SCENE2_put_both_the_cream_cheese_box_and_the_butter_in_the_basket.bddl"),
    "05": ("libero_10/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate.bddl"),
    "06": ("libero_10/STUDY_SCENE1_pick_up_the_book_and_place_it_in_the_back_compartment_of_the_caddy.bddl"),
    "07": ("libero_goal/open_the_top_drawer_and_put_the_bowl_inside.bddl"),
    "08": ("libero_goal/put_the_bowl_on_the_plate.bddl"),
    "10": ("libero_goal/put_the_wine_bottle_on_top_of_the_cabinet.bddl"),
}


def _train_candidate(src_rel: str, subject_override: str | None = None) -> dict:
    goal = _goal_of(src_rel)
    # subject: first object-moving predicate (skip open/close/turnon); fall back to first
    subj = subject_override
    if subj is None:
        for p in goal:
            if p.split()[0] in ("on", "in"):
                subj = _subject(p)
                break
        if subj is None:
            subj = _subject(goal[0])
    return dict(instruction=lang_from_fname(src_rel), goal=goal, subject=subj, role="train", bddl=src_rel)


def cf_specs(suite: str) -> list[dict]:
    """suite in {object, spatial, long}. Returns one spec per CF task (scene)."""
    conds = json.load(open(COND_ROOT / f"libero_cf_{suite}.json"))
    out = []
    for key, entry in TASK_MAP.items():
        if not key.startswith(f"libero_cf_{suite}/"):
            continue
        fname = os.path.basename(key)
        num = fname.split("-")[0]
        lang = entry["cf_language"]
        if suite == "object":
            req_goal = [conds[key][0]]
            cands = [dict(instruction=lang, goal=req_goal, subject=_subject(req_goal[0]), role="requested", bddl=key),
                     _train_candidate(entry["source"][0])]
        elif suite == "spatial":
            obj = next(k for k in SPATIAL_SUBJ if lang.startswith(f"pick up the {k}"))
            subj = SPATIAL_SUBJ[obj]
            req_goal = [f"on {subj} plate_1"]
            cands = [dict(instruction=lang, goal=req_goal, subject=subj, role="requested", bddl=key),
                     _train_candidate(entry["source"][0])]
        elif suite == "long":
            if num not in LONG_ALT:
                continue  # task 09 has a compound goal overlapping two training tasks; skipped
            req_goal = [conds[key][0]]
            cands = [dict(instruction=lang, goal=req_goal, subject=_subject(req_goal[0]), role="requested", bddl=key),
                     _train_candidate(LONG_ALT[num])]
        else:
            raise ValueError(suite)
        out.append(dict(kind="cf", suite=suite, task=f"cf_{suite}/{num}", bddl=key,
                        init_file=f"libero_cf_{suite}/{fname.replace('.bddl', '.pruned_init')}",
                        max_steps=MAX_STEPS[suite], candidates=cands))
    return out


def goal_specs() -> list[dict]:
    """LIBERO-Goal nominal episodes: one shared scene, 10 language-distinguished tasks.
    Alternatives = two other LIBERO-Goal tasks (also feasible in the same scene)."""
    files = sorted(p.name for p in (BDDL_ROOT / "libero_goal").glob("*.bddl"))
    out = []
    for i, f in enumerate(files):
        cands = []
        for j, role in ((i, "requested"), ((i + 1) % len(files), "cf"), ((i + 3) % len(files), "cf")):
            c = _train_candidate(f"libero_goal/{files[j]}")
            c["role"] = role
            cands.append(c)
        out.append(dict(kind="nominal", suite="goal", task=f"nom_goal/{f[:-5]}", bddl=f"libero_goal/{f}",
                        init_file=f"libero_goal/{f.replace('.bddl', '.pruned_init')}", max_steps=MAX_STEPS["goal"],
                        candidates=cands))
    return out


def _paraphrases(instr: str) -> list[str]:
    m = re.match(r"pick up the (.+) and place it in the basket", instr)
    if m:
        o = m.group(1)
        return [f"put the {o} into the basket", f"grab the {o} and drop it in the basket"]
    m = re.match(r"pick up the black bowl (.+) and place it on the plate", instr)
    if m:
        loc = m.group(1)
        return [f"put the black bowl {loc} onto the plate", f"move the black bowl {loc} to the plate"]
    return []


def paraphrase_specs(suite: str) -> list[dict]:
    """Nominal scenes, but the requested instruction is a paraphrase of the training instruction.
    candidates: [paraphrase (requested, training goal), training instruction (train), CF instruction(s) (cf)]."""
    out = []
    for spec in nominal_specs(suite):
        tr = dict(spec["candidates"][0]); tr["role"] = "train"
        for j, para in enumerate(_paraphrases(tr["instruction"])):
            req = dict(tr); req["role"] = "requested"; req["instruction"] = para
            sp = dict(spec); sp["kind"] = "para"; sp["task"] = spec["task"].replace("nom_", "para_") + f"#p{j}"
            sp["candidates"] = [req, tr] + spec["candidates"][1:]
            out.append(sp)
    return out


PARA2_FILE = RUN_DIR / "src/paraphrases_v2.json"


def paraphrase2_specs(suite: str) -> list[dict]:
    """Round 3, paraphrase set v2 (src/paraphrases_v2.json, written by the lead; kind "para2").
    object / spatial: for every nominal spec of the suite (the 10 round-1 training tasks) and every template j:
        candidates = [paraphrase (requested; goal/subject of the training task), training instruction (train),
                      round-1 CF alternatives of that layout (cf)]  -- same layout as paraphrase_specs.
        task = para2_<suite>/<training task name>#t<j>; {o} / {loc} from the training instruction, {loc_is} = {loc}
        unless overridden in loc_is_overrides.
    goal: for each of the 10 LIBERO-Goal tasks and each of its 3 paraphrases j:
        candidates = [paraphrase (requested; goal/subject of the task), the task's training instruction (train),
                      the other nine LIBERO-Goal instructions (cf, file order)]  -> all 10 trained instructions logged
        (needs rollout --n_alt_max 10). task = para2_goal/<task name>#t<j>; scene/init file of that task."""
    P = json.load(open(PARA2_FILE))
    out = []
    if suite in ("object", "spatial"):
        cfg = P[suite]
        overrides = cfg.get("loc_is_overrides", {})
        for spec in nominal_specs(suite):
            tr = dict(spec["candidates"][0]); tr["role"] = "train"
            m = re.fullmatch(cfg["pattern"], tr["instruction"])
            assert m, (suite, tr["instruction"])
            x = m.group(1)
            fill = dict(o=x) if suite == "object" else dict(loc=x, loc_is=overrides.get(x, x))
            for j, tmpl in enumerate(cfg["templates"]):
                req = dict(tr); req["role"] = "requested"; req["instruction"] = tmpl.format(**fill)
                sp = dict(spec); sp["kind"] = "para2"
                sp["task"] = f"para2_{suite}/{spec['task'].split('/', 1)[1]}#t{j}"
                sp["candidates"] = [req, tr] + [dict(c) for c in spec["candidates"][1:]]
                out.append(sp)
        return out
    if suite == "goal":
        cfg = P["goal"]
        nom = goal_specs()
        trains = []
        for spec in nom:
            tr = dict(spec["candidates"][0]); tr["role"] = "train"
            trains.append(tr)
        instrs = [t["instruction"] for t in trains]
        assert sorted(instrs) == sorted(cfg.keys()), (sorted(instrs), sorted(cfg.keys()))
        for i, spec in enumerate(nom):
            tr = trains[i]
            others = []
            for k, t in enumerate(trains):
                if k != i:
                    c = dict(t); c["role"] = "cf"
                    others.append(c)
            for j, para in enumerate(cfg[tr["instruction"]]):
                req = dict(tr); req["role"] = "requested"; req["instruction"] = para
                sp = dict(spec); sp["kind"] = "para2"
                sp["task"] = f"para2_goal/{spec['task'].split('/', 1)[1]}#t{j}"
                sp["candidates"] = [req, dict(tr)] + [dict(c) for c in others]
                out.append(sp)
        return out
    raise ValueError(suite)


SPEC_FNS = {"cf": cf_specs, "nominal": lambda s: nominal_specs(s), "para": lambda s: paraphrase_specs(s),
            "para2": lambda s: paraphrase2_specs(s)}


def all_specs_by_task() -> dict:
    """task name -> spec for every kind/suite (cf, nominal, para, para2); used by first_frames / decode_default."""
    d = {}
    for s in ["object", "spatial", "long", "goal"]:
        sps = (cf_specs(s) if s != "goal" else []) + nominal_specs(s)
        if s in ("object", "spatial"):
            sps += paraphrase_specs(s)
        if s in ("object", "spatial", "goal"):
            sps += paraphrase2_specs(s)
        for sp in sps:
            assert sp["task"] not in d, sp["task"]
            d[sp["task"]] = sp
    return d


def nominal_specs(suite: str) -> list[dict]:
    """Nominal (training-task) episodes in the source layouts of the CF tasks.
    candidates[0] = training task (requested), others = CF tasks in the same layout."""
    if suite == "goal":
        return goal_specs()
    by_src: dict[str, list[dict]] = {}
    for spec in cf_specs(suite):
        src = spec["candidates"][1]["bddl"]
        alt = dict(spec["candidates"][0])
        alt["role"] = "cf"
        by_src.setdefault(src, []).append(alt)
    out = []
    for src, alts in sorted(by_src.items()):
        req = _train_candidate(src)
        req["role"] = "requested"
        # de-duplicate alternatives by instruction
        seen, uniq = set(), []
        for a in alts:
            if a["instruction"] not in seen:
                seen.add(a["instruction"])
                uniq.append(a)
        sfolder, sname = src.split("/")
        out.append(dict(kind="nominal", suite=suite, task=f"nom_{suite}/{sname[:-5]}", bddl=src,
                        init_file=f"{sfolder}/{sname.replace('.bddl', '.pruned_init')}",
                        max_steps=MAX_STEPS[suite], candidates=[req] + uniq))
    return out


if __name__ == "__main__":
    for s in ["object", "spatial", "long", "goal"]:
        for sp in ((cf_specs(s) if s != "goal" else []) + nominal_specs(s) + (paraphrase_specs(s) if s in ("object", "spatial") else [])
                   + (paraphrase2_specs(s) if s in ("object", "spatial", "goal") else [])):
            print(sp["kind"], sp["task"][:60], "|", " || ".join(f"{c['role']}:{c['instruction']} -> {c['goal']} ({c['subject']})" for c in sp["candidates"]))
            assert (INIT_ROOT / sp["init_file"]).exists(), sp["init_file"]
