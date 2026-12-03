"""[exp-E3] PRIVILEGED (simulator-state) event labels -- for analysis and upper-bound rows only.

anomalies() is a verbatim copy of scripts/own_event_conditioned.py:anomalies (labeller-v3 definition of a FAILED GRASP
ATTEMPT: a close-command run whose eef comes within R_near of a placement subject (or touches it) and starts no carry
of that subject; 'fa_p' drops re-closures after a successful grasp of the subject unless the last release was a slip
or drop = the labelling artefact of Paper B Section 7). It reads the event timeline built by scripts/own_label_failures
(apdata.events.timeline on the simulator replay): object positions, contacts, predicates = simulator state.
"""
from __future__ import annotations

import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RUN / "src"))
from apdata import events as EV  # noqa: E402


def anomalies(tl, st):
    R = st.get("R_near", {})
    runs = {}
    n_lab = 0
    succ_runs = {a_["t"] for lst in tl.get("grasp_attempts", {}).values() for a_ in lst if a_["success"]}
    succ_start = {s_: [a_["t"] for a_ in lst if a_["success"]] for s_, lst in tl.get("grasp_attempts", {}).items()}
    rel = {o: sorted((int(r["t"]), r["kind"] == "dropped" or bool(r.get("slip"))) for r in d["releases"])
           for o, d in tl["objects"].items()}

    def post_grasp(s_, t):
        if t in succ_runs:
            return True
        if not any(t0 < t for t0 in succ_start.get(s_, [])):
            return False
        prev = [sl for tr, sl in rel.get(s_, []) if tr <= t]
        return not (prev and prev[-1])
    for s_, lst in tl.get("grasp_attempts", {}).items():
        r_ = R.get(s_, EV.R_NEAR_MAX)
        for a_ in lst:
            if (a_["near"] <= r_ or a_["touched"]) and not a_["success"]:
                n_lab += 1
                x = runs.setdefault(a_["t"], dict(t=a_["t"], t_closed=a_["t_closed"], subj=[], post=[]))
                x["subj"].append(s_)
                x["post"].append(post_grasp(s_, a_["t"]))
    fa = sorted(runs.values(), key=lambda x: (x["t_closed"], x["t"]))
    slips, drops = [], []
    subj_contact = []
    for o, d in tl["objects"].items():
        if d["role"] != "subject":
            continue
        if d["t_contact"] is not None:
            subj_contact.append(d["t_contact"])
        for r in d["releases"]:
            if r.get("slip") and r["kind"] in ("set_down", "dropped"):
                slips.append(int(r["t"]))
            elif r["kind"] == "dropped":
                drops.append(int(r["t"]))
    wrong_obj = []
    for t, o in tl.get("non_goal_engagements", []):
        tc = tl["objects"].get(o, {}).get("t_contact")
        wrong_obj.append(int(tc if tc is not None else t))
    wrong_fix = [int(t) for t, f, _ in tl.get("non_goal_fixture_engagements", [])]
    first_subj = min(subj_contact) if subj_contact else None
    wrong_any = wrong_obj + wrong_fix
    wrong_first = bool(wrong_any) and (first_subj is None or min(wrong_any) < first_subj)
    anom = slips + drops + wrong_any
    fa_p = [x for x in fa if not all(x["post"])]
    return dict(fa=[(x["t_closed"], x["t"]) for x in fa], n_fa=len(fa), n_fa_label=n_lab,
                fa_p=[(x["t_closed"], x["t"]) for x in fa_p], n_fa_p=len(fa_p),
                fa_cross=sum(1 for x in fa if x["t"] in succ_runs),
                t_slip=min(slips) if slips else None, t_drop=min(drops) if drops else None,
                t_wrong_obj=min(wrong_obj) if wrong_obj else None, t_wrong_fix=min(wrong_fix) if wrong_fix else None,
                wrong_first=wrong_first, t_first_anomaly=min(anom) if anom else None)
