"""Event timeline of one episode and the failure taxonomy rules (F2).

All step indices are policy steps t = 0..T-1 (state recorded after env.step(action[t]); the 10 settle steps are not
counted), i.e. the same index as the campaign per-step arrays; call k starts at step 10 k.

Inputs per episode: the campaign npz (logged object positions / gripper contacts / eef / actions) and the replay
arrays of apdata.replay (individual goal predicates, joint values, fixture + arm contacts, target positions).

Definitions (constants below):
  contact          gripper body (name contains gripper/finger/hand) touches the object (campaign `touch`)
  two-finger       left AND right finger touch it (touch_l & touch_r)
  held             contact with gaps of <= GAP steps closed
  lifted           held and object height > LIFT above its height at t = 0;  carry = maximal run of lifted steps
  release          end of a carry run before T-1; classified over the next DROP_WIN steps as
                     placed   - a goal predicate with this subject holds at some step of the window
                     dropped  - (else) object falls > DROP_DZ below its height at release  (= LOSS event)
                     set_down - otherwise
  pushed           xy displacement from t = 0 > PUSH at a step before its first lift (or never lifted)
  stall            run of >= STALL_MIN steps with eef speed (10-step centred moving mean of |d eef|) < STALL_V;
                   ends_in_stall = the last run reaches T-1 and lasts >= STALL_END steps
  gripper switches sign changes of the gripper command action[:, 6]
  engaged          contact with any SUBJECT of a goal predicate, or with a moving part of a goal articulated fixture
                   (drawer / door / knob subtree of the goal joint; replayed contacts)
"""
from __future__ import annotations

import numpy as np

LIFT = 0.03
GAP = 5
DROP_WIN = 30
DROP_DZ = 0.03
PUSH = 0.05
STALL_V = 0.001
STALL_MIN = 30
STALL_END = 100
SMOOTH = 10
PRED_GAP = 3   # predicate flicker: gaps of <= 3 steps closed ...
PRED_MIN = 10  # ... and runs shorter than 10 steps ignored, for events / `undone`
# [v2]
JMOVE_SLIDE = 0.02   # m: a drawer moved
JMOVE_HINGE = 0.2    # rad: a door / knob moved
FIX_MIN = 20         # steps of gripper contact with a non-goal fixture that count as engaging it (successes: <= 14,
                     # except the stove the bowl rests on in libero_spatial, <= 29, which never matters: no_engage only)
R_NEAR_MIN, R_NEAR_MAX, R_NEAR_FAC = 0.05, 0.15, 1.2  # grasp attempt "near the object" radius from successes
# [v3]
SLIP_STEPS = 10      # a non-placed release after a carry of < 10 steps (lift-off -> release) ...
SLIP_XY = 0.05       # ... or < 5 cm (xy) from the lift-off point = the object was never transported (grasp slip)


def _first(mask):
    i = np.flatnonzero(mask)
    return int(i[0]) if len(i) else None


def _last(mask):
    i = np.flatnonzero(mask)
    return int(i[-1]) if len(i) else None


def _runs(mask):
    """[(start, end_inclusive)] of True runs."""
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.flatnonzero(d == 1).tolist(), (np.flatnonzero(d == -1) - 1).tolist()))


def _close_gaps(mask, gap):
    m = np.asarray(mask, bool).copy()
    idx = np.flatnonzero(m)
    if len(idx) > 1:
        for a, b in zip(idx[:-1], idx[1:]):
            if 1 < b - a <= gap + 1:
                m[a:b] = True
    return m


def short(name: str, others=()) -> str:
    """alphabet_soup_1 -> alphabet_soup, unless another instance of the same base exists (moka_pot_1 / moka_pot_2)."""
    base = name.rsplit("_", 1)[0] if name.rsplit("_", 1)[-1].isdigit() else name
    if any(o != name and o.rsplit("_", 1)[0] == base for o in others):
        return name
    return base


def timeline(meta: dict, z, rp: dict, info: dict) -> dict:
    """meta: dataset meta (task, goal, success, T, max_steps, instruction); z: campaign npz; rp: replay arrays;
    info: replay static info. Returns a JSON-able dict."""
    T = int(len(z["action"]))
    objects = [str(o) for o in z["objects"]]
    pos = np.asarray(z["obj_pos_f32"], np.float32)
    touch = np.asarray(z["touch"], bool)
    two = np.asarray(z["touch_l"], bool) & np.asarray(z["touch_r"], bool)
    preds = info["preds"]
    P = len(preds)
    pred = np.asarray(rp["pred"], bool)
    events = []  # (t, text)

    subjects = [d["subject"] for d in preds if d["kind"] == "placement"]
    target_owners = {d["target_owner"] for d in preds if d["kind"] == "placement"}
    artic_owners = {d["owner"] for d in preds if d["kind"] == "articulated"}
    goal_objs = set(subjects) | target_owners | artic_owners

    names_all = list(objects) + list(info["fixtures"])
    nm = lambda o: short(o, names_all)  # noqa: E731
    # ---------------- per tracked object
    objs = {}
    for k, o in enumerate(objects):
        c = touch[:, k]
        held = _close_gaps(c, GAP)
        h = pos[:, k, 2] - pos[0, k, 2]
        # [v2] carry = a whole held run (gripper contact, gaps <= GAP closed) in which the object rises > LIFT above
        # its start height; its release = the end of the held run (the gripper really lets go), not the step at which
        # the object comes back below start + LIFT (v1: objects starting on an elevated support and carried DOWN to a
        # lower target were released "mid-air" by construction and then "dropped").
        runs = []
        for (s0, e0) in _runs(held):
            up = np.flatnonzero(h[s0:e0 + 1] > LIFT)
            if len(up):
                runs.append((s0 + int(up[0]), e0, s0))
        xy = np.linalg.norm(pos[:, k, :2] - pos[0, k, :2], axis=1)
        t_lift = runs[0][0] if runs else None
        pre = xy if t_lift is None else xy[:t_lift]
        t_push = _first(pre > PUSH)
        my_preds = [i for i, d in enumerate(preds) if d["kind"] == "placement" and d["subject"] == o]
        releases = []
        for (s, e, s0) in runs:
            # [v3] carry length (lift-off -> release) and xy distance between lift-off point and release point
            cdur = int(e - s)
            cxy = float(np.linalg.norm(pos[e, k, :2] - pos[s, k, :2]))
            if e >= T - 1:
                releases.append(dict(t=int(e), kind="carrying_at_end", h=float(h[e]), t_lift=int(s), t_grasp=int(s0),
                                     carry_steps=cdur, carry_xy=cxy, slip=False))
                continue
            w1 = min(T - 1, e + DROP_WIN)
            win = slice(e, w1 + 1)
            placed = bool(my_preds) and bool(pred[win][:, my_preds].any())
            if placed:
                kind = "placed"
            elif float(pos[e + 1:w1 + 1, k, 2].min()) < float(pos[e, k, 2]) - DROP_DZ:
                kind = "dropped"
            else:
                kind = "set_down"
            releases.append(dict(t=int(e), kind=kind, h=float(h[e]), t_lift=int(s), t_grasp=int(s0), carry_steps=cdur,
                                 carry_xy=cxy, slip=bool(kind != "placed" and (cdur < SLIP_STEPS or cxy < SLIP_XY))))
        role = "subject" if o in subjects else ("target" if o in goal_objs else "non_goal")
        objs[o] = dict(
            role=role, t_contact=_first(c), t_two_finger=_first(two[:, k]), t_lift=t_lift, n_lifts=len(runs),
            max_height=float(h.max()), t_max_height=int(h.argmax()), releases=releases,
            t_loss=next((r["t"] for r in releases if r["kind"] == "dropped"), None),
            n_loss=sum(r["kind"] == "dropped" for r in releases),
            t_push=t_push, max_xy_disp_before_lift=float(pre.max()) if len(pre) else 0.0,
            final_xy_disp=float(xy[-1]), final_height=float(h[-1]),
            arm_contact=_first(np.asarray(rp["arm_obj"])[:, k]),
            carrying_at_end=bool(runs and runs[-1][1] >= T - 1),
            contact_at_end=bool(c[-GAP:].any()))
        tag = nm(o)
        if role != "target":
            if objs[o]["t_contact"] is not None:
                events.append((objs[o]["t_contact"], f"touch {tag}" + (" (NON-GOAL)" if role == "non_goal" else "")))
            if objs[o]["t_two_finger"] is not None and role == "subject":
                events.append((objs[o]["t_two_finger"], f"2-finger {tag}"))
            for r in releases:
                if "t_lift" in r:
                    events.append((r["t_lift"], f"lift {tag}" + (" (NON-GOAL)" if role == "non_goal" else "")))
                if r["kind"] in ("dropped", "set_down"):
                    events.append((r["t"], f"{'DROP' if r['kind'] == 'dropped' else 'release'} {tag} at h={100 * r['h']:.0f}cm"))
            if t_push is not None:
                events.append((t_push, f"push {tag} >{int(100 * PUSH)}cm (no grasp)"))
        elif objs[o]["t_contact"] is not None:
            events.append((objs[o]["t_contact"], f"touch {tag} (target)"))

    # ---------------- fixtures (replayed contacts; not tracked by the campaign arrays)
    gf = np.asarray(rp["grip_fix"], bool)
    fixtures = {f: dict(t_contact=_first(gf[:, j]), goal=f in goal_objs, n_contact=int(gf[:, j].sum()))
                for j, f in enumerate(info["fixtures"])}
    for f, d in fixtures.items():
        if d["t_contact"] is not None:
            events.append((d["t_contact"], f"touch fixture {nm(f)}" + ("" if d["goal"] else f" (non-goal, {d['n_contact']} steps)")))

    # ---------------- [v2] all fixture / object joints (drawers, doors, knobs), implicit containers
    impl = list(info.get("impl_preds", []))
    goal_joints = set(info["joint_names"]) | {j for i in impl for j in preds[i].get("target_joints", [])}
    fjoints = []
    if "jq_fix" in rp:
        jqf = np.asarray(rp["jq_fix"], np.float32)
        gfj = np.asarray(rp["grip_fj"], bool)
        for j, (jn, ow, ty) in enumerate(zip(info["fix_joint_names"], info["fix_joint_owner"], info["fix_joint_type"])):
            dq = np.abs(jqf[:, j] - jqf[0, j])
            thr = JMOVE_SLIDE if ty == "slide" else JMOVE_HINGE
            t_move = _first(dq > thr)
            fjoints.append(dict(joint=jn, owner=ow, type=ty, goal=jn in goal_joints, q0=float(jqf[0, j]),
                                q_end=float(jqf[-1, j]), max_move=float(dq.max()), t_move=t_move,
                                t_contact=_first(gfj[:, j]), n_contact=int(gfj[:, j].sum()),
                                touched_before_move=bool(t_move is not None and gfj[:t_move + 1, j].any())))
            if t_move is not None and not (jn in goal_joints):
                events.append((t_move, f"MOVE non-goal joint {jn} (max {dq.max():.2f})"))
    impl_info = {}
    for i in impl:
        io = np.asarray(rp["impl_open"])[:, i] if "impl_open" in rp else None
        if io is None or (io < 0).all():
            continue
        jidx = [j for j, d in enumerate(fjoints) if d["joint"] in preds[i].get("target_joints", [])]
        t_pc = [fjoints[j]["t_contact"] for j in jidx if fjoints[j]["t_contact"] is not None]
        impl_info[i] = dict(open_at_start=bool(io[0] == 1), t_open=_first(io == 1), open_end=bool(io[-1] == 1),
                            t_part_contact=min(t_pc) if t_pc else None,
                            max_move=max([fjoints[j]["max_move"] for j in jidx], default=0.0),
                            joints=[fjoints[j]["joint"] for j in jidx])
        if impl_info[i]["t_open"] is not None and not impl_info[i]["open_at_start"]:
            events.append((impl_info[i]["t_open"], f"container of P{i + 1} open"))

    # ---------------- predicates
    gp = np.asarray(rp["grip_part"], bool)
    jq = np.asarray(rp["jq"], np.float32)
    plist = []
    for i, d in enumerate(preds):
        p = pred[:, i]
        e = dict(text=d["text"], kind=d["kind"], t_first=_first(p), t_last=_last(p), holds_end=bool(p[-1]),
                 held_at_start=bool(p[0]), n_on_runs=len(_runs(p)))
        if d["kind"] == "placement":
            sp, tp = np.asarray(rp["subj_pos"])[:, i], np.asarray(rp["tgt_pos"])[:, i]
            dxy = np.linalg.norm(sp[:, :2] - tp[:, :2], axis=1)
            e.update(subject=d["subject"], target=d["target"], final_dist_xy=float(dxy[-1]),
                     final_dz=float(sp[-1, 2] - tp[-1, 2]), min_dist_xy=float(dxy.min()), t_min_dist=int(dxy.argmin()),
                     init_dist_xy=float(dxy[0]))
        else:
            js = [j for j, pi in enumerate(info["joint_pred"]) if pi == i]
            q = jq[:, js] if js else np.zeros((T, 0))
            bnd = [info["joint_boundaries"][j] for j in js]
            fr = []
            for jj, b in enumerate(bnd):
                q0 = float(q[0, jj])
                if not b:
                    fr.append(None)
                    continue
                thr = min(b, key=lambda x: abs(x - q0))
                den = thr - q0
                fr.append(dict(joint=info["joint_names"][js[jj]], q0=q0, q_end=float(q[-1, jj]), thr=thr,
                               frac_end=float((q[-1, jj] - q0) / den) if abs(den) > 1e-6 else None,
                               frac_max=float(((q[:, jj] - q0) / den).max()) if abs(den) > 1e-6 else None,
                               q_traj_every10=[round(float(x), 4) for x in q[::10, jj]]))
            e.update(entity=d["entity"], owner=d["owner"], t_part_contact=_first(gp[:, i]), joints=fr)
            if e["t_part_contact"] is not None:
                events.append((e["t_part_contact"], f"touch {nm(d['owner'])} part"))
        # stable runs: gaps <= PRED_GAP closed, runs shorter than PRED_MIN dropped unless they reach the end
        ps = _close_gaps(p, PRED_GAP)
        stable = [(a, b) for (a, b) in _runs(ps) if b - a + 1 >= PRED_MIN or b >= T - 1]
        e["stable_runs"] = [[int(a), int(b)] for a, b in stable]
        e["t_first_stable"] = int(stable[0][0]) if stable else None
        for (a, b) in stable:
            events.append((a, f"P{i + 1} holds" + (" at start" if a == 0 and e["held_at_start"] else "")))
            if b < T - 1:
                events.append((b + 1, f"P{i + 1} UNDONE"))
        plist.append(e)
    nsat = pred.sum(1) if P else np.zeros(T, int)
    prog = [int(t) for t in np.flatnonzero(np.diff(np.concatenate([[nsat[0]], nsat])) > 0)]

    # ---------------- arm motion
    eef = np.asarray(z["eef"], np.float32)
    sp_ = np.concatenate([[0.0], np.linalg.norm(np.diff(eef, axis=0), axis=1)])
    sm = np.convolve(sp_, np.ones(SMOOTH) / SMOOTH, mode="same")
    stalls = [(s, e) for (s, e) in _runs(sm < STALL_V) if e - s + 1 >= STALL_MIN]
    ends_in_stall = bool(stalls and stalls[-1][1] >= T - 1 - SMOOTH // 2 and stalls[-1][1] - stalls[-1][0] + 1 >= STALL_END)
    g = np.sign(np.asarray(z["action"], np.float32)[:, 6])
    g = g[g != 0]
    switches = int((g[1:] != g[:-1]).sum()) if len(g) > 1 else 0
    if stalls:
        s, e = stalls[-1]
        if ends_in_stall:
            events.append((s, f"STALL until end ({T - s} steps)"))
    # [v2] stall diagnostics (for the threshold check): smoothed speed and net eef displacement over the last 100 steps
    w100 = min(100, T - 1)
    stall_diag = dict(sm_speed_last100=float(sm[-w100:].mean()), sm_speed_last100_max=float(sm[-w100:].max()),
                      net_disp_last100=float(np.linalg.norm(eef[-1] - eef[-1 - w100])),
                      path_last100=float(sp_[-w100:].sum()), final_lowrun_len=int(
                          (T - _runs(sm < STALL_V)[-1][0]) if (len(_runs(sm < STALL_V)) and _runs(sm < STALL_V)[-1][1] >= T - 1 - SMOOTH // 2) else 0),
                      longest_lowrun=int(max([e - s + 1 for s, e in _runs(sm < STALL_V)], default=0)))

    # ---------------- [v2] grasp attempts on every placement subject
    # attempt = maximal run of the gripper CLOSE command (action[:, 6] > 0; gaps <= 2 steps closed); per subject:
    # min eef-object distance over the first 10 steps of the run, whether the gripper touched the object during the
    # run, whether a carry of the object starts in [start, end + GAP] (= success); t_closed = first step >= start + 2
    # at which the finger opening stops changing (< 0.5 mm / step), capped at min(end, start + 20)
    act_g = np.asarray(z["action"], np.float32)[:, 6]
    close_runs = _runs(_close_gaps(act_g > 0, 2))
    gw = np.asarray(z["grip"], np.float32)
    width = gw[:, 0] - gw[:, 1]
    dw = np.abs(np.diff(width, prepend=width[0]))
    attempts = {}
    for o in subjects:
        if o not in objs:
            continue
        k = objects.index(o)
        dist = np.linalg.norm(eef - pos[:, k], axis=1)
        lifts_o = [r["t_lift"] for r in objs[o]["releases"]]
        lst = []
        for (a, b) in close_runs:
            cap = min(b, a + 20)
            tc = next((t for t in range(min(a + 2, cap), cap + 1) if dw[t] < 5e-4), cap)
            lst.append(dict(t=int(a), t_end=int(b), t_closed=int(tc), near=float(dist[a:min(b + 1, a + 10)].min()),
                            touched=bool(touch[a:b + 1, k].any()),
                            success=any(a <= tl_ <= b + GAP for tl_ in lifts_o)))
        attempts[o] = lst

    # ---------------- engagement / milestones
    eng_t = [objs[o]["t_contact"] for o in subjects if o in objs and objs[o]["t_contact"] is not None]
    eng_t += [e["t_part_contact"] for e in plist if e["kind"] == "articulated" and e["t_part_contact"] is not None]
    eng_t += [d["t_part_contact"] for d in impl_info.values() if d["t_part_contact"] is not None]  # [v2]
    t_engage = min(eng_t) if eng_t else None
    lifts = [(objs[o]["t_lift"], o) for o in objects if objs[o]["t_lift"] is not None]
    first_lift = min(lifts) if lifts else None
    # engagement of each object: first two-finger contact, push or lift
    for o, d in objs.items():
        v = [x for x in (d["t_two_finger"], d["t_push"], d["t_lift"]) if x is not None]
        d["t_engage"] = min(v) if v else None
    ng = [(d["t_engage"], o) for o, d in objs.items() if d["role"] == "non_goal" and d["t_engage"] is not None]
    miles = list(eng_t)
    for o in subjects:
        if o in objs:
            miles += [x for x in (objs[o]["t_two_finger"],) if x is not None]
            miles += [r["t_lift"] for r in objs[o]["releases"] if "t_lift" in r]
    miles += [a for e in plist for (a, b) in e["stable_runs"] if a > 0]
    miles += prog
    # [v2] engagement of non-goal FIXTURES: >= FIX_MIN steps of gripper contact, or a non-goal joint of it moved after
    # being touched (time = first contact)
    ng_fix = []
    # [v3] fixtures that support / contain a goal subject at t = 0 (subject-fixture contact on the first state)
    support = {}
    if "obj_fix_t0" in rp:
        of0 = np.asarray(rp["obj_fix_t0"], bool)
        for k, o in enumerate(objects):
            support[o] = [f for j, f in enumerate(info["fixtures"]) if of0[k, j]]
    subj_support = sorted({f for o in subjects for f in support.get(o, [])})
    for f, d in fixtures.items():
        if d["goal"] or d["t_contact"] is None:
            continue
        moved = [x for x in fjoints if x["owner"] == f and not x["goal"] and x["touched_before_move"]]
        if d["n_contact"] >= FIX_MIN or moved:
            ng_fix.append((int(d["t_contact"]), f, "joint_moved" if moved else "contact"))
    # goal fixtures whose NON-goal joints were moved after being touched (e.g. another drawer of the target cabinet)
    for x in fjoints:
        if not x["goal"] and x["touched_before_move"] and fixtures.get(x["owner"], {}).get("goal"):
            ng_fix.append((int(x["t_contact"]), x["joint"], "non_goal_joint_of_goal_fixture"))

    events.sort(key=lambda x: (x[0], x[1]))
    return dict(
        key=meta["key"], bench=meta["bench"], task=meta["task"], task_id=meta["task_id"], seed=meta["seed"],
        init=meta["init"], instruction=meta["instruction"], success=bool(meta["success"]), T=T,
        max_steps=int(meta["max_steps"]), n_calls=int(meta["n_calls"]),
        t_success=(T - 1) if meta["success"] else None, objects=objs, fixtures=fixtures, preds=plist,
        stage=int(nsat[-1]) if P else 0, n_preds=P, progress_steps=prog, last_progress=prog[-1] if prog else None,
        last_milestone=max(miles) if miles else None, t_engage=t_engage,
        first_lift=dict(t=first_lift[0], obj=first_lift[1], role=objs[first_lift[1]]["role"]) if first_lift else None,
        non_goal_engagements=[[int(t), o] for t, o in sorted(ng)],
        non_goal_fixture_engagements=[[t, f, w] for t, f, w in sorted(ng_fix)],
        support_t0=support, subject_support_fixtures=subj_support,
        fixture_joints=fjoints, implicit_containers={str(i): d for i, d in impl_info.items()},
        grasp_attempts=attempts, stall_diag=stall_diag,
        stalls=[[int(s), int(e)] for s, e in stalls], ends_in_stall=ends_in_stall,
        final_stall_len=int(T - stalls[-1][0]) if ends_in_stall else 0, gripper_switches=switches,
        mean_eef_speed_last100=float(sp_[-100:].mean()),
        replay=dict(cond_mismatch=int(rp["cond_mismatch"]), touch_agree=float(rp["touch_agree"]),
                    pred_errors=[int(x) for x in rp["pred_err"]]),
        events=[[int(t), s] for t, s in events])


# =====================================================================================================================
# taxonomy
TYPES = ["no_engage", "wrong_object", "fixture_collision", "grasp_fail", "lost_object", "misplace", "undone", "articulation_fail",
         "carry_no_place", "stall", "slow", "other"]


def task_stats(tls: list[dict]) -> dict:
    """Per task, from SUCCESSFUL episodes: deadlines (slowest success) for engagement, first lift of each subject,
    first part contact and first hold of each predicate; typical predicate order (median first-hold step)."""
    out = {}
    for task in sorted({t["task"] for t in tls}):
        S = [t for t in tls if t["task"] == task and t["success"]]
        A = [t for t in tls if t["task"] == task]
        P = A[0]["n_preds"]
        st = dict(n_success=len(S), n=len(A))

        def dl(vals):
            v = [x for x in vals if x is not None]
            return int(max(v)) if v else None

        st["D_engage"] = dl([t["t_engage"] for t in S])
        st["D_pred"] = [dl([t["preds"][i]["t_first"] for t in S]) for i in range(P)]
        st["D_part"] = [dl([t["preds"][i].get("t_part_contact") for t in S]) for i in range(P)]
        subs = sorted({p["subject"] for p in A[0]["preds"] if p["kind"] == "placement"})
        st["D_lift"] = {s: dl([t["objects"][s]["t_lift"] for t in S if s in t["objects"]]) for s in subs}
        st["lift_rate_success"] = {s: (float(np.mean([t["objects"][s]["t_lift"] is not None for t in S])) if S else None)
                                   for s in subs}
        med = []
        for i in range(P):
            v = [t["preds"][i]["t_first"] for t in S if t["preds"][i]["t_first"] is not None]
            med.append(float(np.median(v)) if v else float("inf"))
        st["pred_order"] = [int(i) for i in np.argsort(np.array(med) + 1e-3 * np.arange(P), kind="stable")]
        # [v2] grasp-attempt radius per subject: R_NEAR_FAC x the largest eef-object distance of a SUCCESSFUL close
        # (one that starts a carry) in successful episodes, clipped to [R_NEAR_MIN, R_NEAR_MAX]
        st["R_near"] = {}
        st["R_near_n"] = {}
        for s_ in subs:
            v = [a_["near"] for t in S for a_ in t.get("grasp_attempts", {}).get(s_, []) if a_["success"]]
            st["R_near_n"][s_] = len(v)
            r_ = R_NEAR_FAC * float(np.max(v)) if v else R_NEAR_MAX
            st["R_near"][s_] = float(min(R_NEAR_MAX, max(R_NEAR_MIN, r_)))
        out[task] = st
    return out


DEADLINE_BASIS = ("slowest success", "step limit")


def label(tl: dict, st: dict) -> dict:
    """label_core (below) + [v3] t_first_anomaly for failures: the first slip / drop of any goal subject (release away
    from the target after a carry < 10 steps or < 5 cm, or a release followed by a fall) or the first contact with a
    wrong object / engaged non-goal fixture, whichever comes first (None if none)."""
    out = label_core(tl, st)
    if out["success"]:
        return out
    cand = []
    for o, d in tl["objects"].items():
        if d["role"] != "subject":
            continue
        for r in d["releases"]:
            if r["kind"] == "dropped" or (r["kind"] == "set_down" and r.get("slip")):
                cand.append((int(r["t"]), f"{'slip' if r.get('slip') else 'drop'} {o}"))
    for t, o in tl.get("non_goal_engagements", []):
        tc = tl["objects"].get(o, {}).get("t_contact")
        cand.append((int(tc if tc is not None else t), f"wrong-object contact {o}"))
    for t, f, _ in tl.get("non_goal_fixture_engagements", []):
        cand.append((int(t), f"non-goal fixture contact {f}"))
    if cand:
        t, b = min(cand)
        out["t_first_anomaly"], out["t_first_anomaly_basis"] = t, b
    else:
        out["t_first_anomaly"], out["t_first_anomaly_basis"] = None, None
    return out


def label_core(tl: dict, st: dict) -> dict:
    """Primary failure type + t_fail (+ basis) + [v2] t_event of one episode given its task stats. First match wins:
    1  no contact with any goal subject / goal part (incl. [v2] the part of an implicit container): wrong_object
       (sub non_goal_only) if some non-goal object was engaged (two-finger contact, push > 5 cm or lift), [v2] else
       wrong_object (sub non_goal_fixture) if a non-goal fixture was engaged (>= FIX_MIN steps of gripper contact, or
       one of its joints moved after being touched), else no_engage. [v3] If that fixture supports / contains a goal
       subject at t = 0 (subject-fixture contact on the first state, e.g. the drawer the bowl lies in, the stove the
       bowl stands on): fixture_collision (the robot heads for the goal object and pushes / closes its support)
    2  the first lifted object is a non-goal object: wrong_object (sub first_lift)
    focus predicate p = first predicate not holding at the end, in the typical order of successes (median first hold)
    3  p held stably (>= 10 steps, gaps <= 3 closed) at some point but not at the end: undone
    3b [v2] p is a placement INTO a region of an articulated object (drawer) that was closed at t = 0 and never
       became open: articulation_fail (sub implicit_open_no_part_contact / implicit_open_partial)
    4  p articulated (open / close / turnon / turnoff): articulation_fail (sub no_part_contact / touched_no_motion
       (< 10 % of the way to the threshold) / partial_motion)
    5  p placement with subject s, s touched:
       never lifted: grasp_fail (push task: misplace sub pushed_not_in_region)
       [v3] releases away from the target after a carry of < 10 steps (lift-off -> release) or < 5 cm (xy) from
       the lift-off point are grasp SLIPS; the others are transports:
       lifted, some drop after a transport: lost_object
       lifted, still lifted & held at the end: stall if ends_in_stall, slow if slow_flag, else carry_no_place
       lifted, released (set down) after a transport and p false: misplace ([v2] sub near_miss if final xy < 5 cm)
       lifted, only slips: grasp_fail (sub slip), t_event = t_fail = the first slip release
    6  s never touched: wrong_object (sub after_progress) if a non-goal object ([v2] or fixture) was engaged after
       the last progress event, else stall if ends_in_stall, slow if slow_flag, else other
    slow_flag = some milestone (subject contact / two-finger / lift, predicate becoming true) within the last
    max(20, 10 % of the step limit) steps; ends_in_stall = final stall >= 100 steps.

    [v2] t_event (policy step; None = no_event) = a physical event, never a deadline:
       lost_object  the first drop (gripper lets go mid-air, object falls > 3 cm)
       misplace     the first release of the focus subject away from the target (set down / dropped, no goal
                    predicate within 30 steps); push-task misplace: no_event
       grasp_fail   the first failed grasp attempt on the focus subject: a close command run that starts with the eef
                    within R_near of the object (or touches it) and starts no carry; t_event = when the fingers stop
                    closing (t_closed); no such attempt: no_event
       wrong_object the first gripper contact with the wrong object / fixture
       fixture_collision  the first gripper contact with the supporting / containing fixture
       grasp_fail/slip    the first slip release
       undone       the step after the focus predicate last held (stably)
       stall        the start of the final stall
       articulation_fail, carry_no_place, slow, other, no_engage: no_event"""
    T = tl["T"]
    lim = T - 1
    out = dict(key=tl["key"], task=tl["task"], bench=tl["bench"], seed=tl["seed"], init=tl["init"],
               success=tl["success"], T=T, max_steps=tl["max_steps"], n_calls=tl["n_calls"], stage=tl["stage"],
               n_preds=tl["n_preds"], ends_in_stall=tl["ends_in_stall"], gripper_switches=tl["gripper_switches"],
               t_success=tl["t_success"], n_success_task=st["n_success"], stall_diag=tl.get("stall_diag"))
    # failed grasp attempts are also counted for successes (recovered misses), as context for grasp_fail
    fa = {}
    for s_, lst in tl.get("grasp_attempts", {}).items():
        R = st.get("R_near", {}).get(s_, R_NEAR_MAX)
        fa[s_] = [a_ for a_ in lst if (a_["near"] <= R or a_["touched"]) and not a_["success"]]
    out["n_failed_grasps"] = {k: len(v) for k, v in fa.items()}
    if tl["success"]:
        out.update(type="success", t_fail=None, t_fail_basis=None, focus_pred=None, detail={}, t_event=None,
                   t_event_basis=None)
        return out
    slow_w = max(20, int(0.1 * tl["max_steps"]))
    slow_flag = tl["last_milestone"] is not None and tl["last_milestone"] >= T - slow_w
    out["slow_flag"] = bool(slow_flag)

    def deadline(v, what):
        if v is None:
            return lim, f"step limit (no successful episode of this task gives a {what} deadline)"
        return min(int(v), lim), f"slowest success: {what} by step {int(v)}"

    def done(typ, t, basis, t_event=None, ev_basis="no_event", **detail):
        out.update(type=typ, t_fail=int(t), t_fail_basis=basis, detail=detail,
                   t_event=None if t_event is None else int(min(t_event, lim)),
                   t_event_basis=ev_basis if t_event is not None else "no_event: " + ev_basis.replace("no_event", "").strip(": "),
                   t_fail_deadline=basis.startswith(DEADLINE_BASIS))
        return out

    objs = tl["objects"]
    preds = tl["preds"]
    unmet = [i for i, p in enumerate(preds) if not p["holds_end"]]
    order = [i for i in st["pred_order"] if i in unmet] or unmet
    focus = order[0] if order else None
    out["focus_pred"] = preds[focus]["text"] if focus is not None else None
    if focus is None:  # cannot happen for a failed episode (all predicates hold => success)
        return done("other", lim, "all predicates hold at the end but episode failed (inconsistent)")
    p = preds[focus]
    ng = tl.get("non_goal_engagements", [])
    ngf = tl.get("non_goal_fixture_engagements", [])

    sup = set(tl.get("subject_support_fixtures", []))
    owner = {x["joint"]: x["owner"] for x in tl.get("fixture_joints", [])}

    def supports(f):
        """[v3] the engaged fixture (or the owner of an engaged joint) supports / contains a goal subject at t = 0"""
        return f in sup or owner.get(f) in sup

    def t_touch(o):
        return objs[o]["t_contact"] if o in objs and objs[o]["t_contact"] is not None else None

    # 1 no engagement at all
    if tl["t_engage"] is None:
        if ng:
            tt = t_touch(ng[0][1])
            return done("wrong_object", ng[0][0], "first engagement of a non-goal object", tt if tt is not None else ng[0][0],
                        "first gripper contact with the wrong object", sub="non_goal_only", obj=ng[0][1])
        if ngf:
            if supports(ngf[0][1]):
                return done("fixture_collision", ngf[0][0], "first contact with the fixture that supports / contains "
                            "the goal object", ngf[0][0], "first gripper contact with the fixture that supports / "
                            "contains the goal object", sub=ngf[0][2], obj=ngf[0][1])
            return done("wrong_object", ngf[0][0], "first contact with an engaged non-goal fixture", ngf[0][0],
                        "first gripper contact with the wrong fixture", sub="non_goal_fixture", obj=ngf[0][1],
                        how=ngf[0][2])
        t, b = deadline(st["D_engage"], "first contact with a goal subject / goal part")
        return done("no_engage", t, b, None, "no goal contact",
                    touched=[o for o, d in objs.items() if d["t_contact"] is not None],
                    fixtures_touched=[f for f, d in tl["fixtures"].items() if d["t_contact"] is not None])
    # 2 wrong object lifted first
    fl = tl["first_lift"]
    if fl is not None and fl["role"] == "non_goal":
        tt = t_touch(fl["obj"])
        return done("wrong_object", fl["t"], "first lift of a non-goal object", tt if tt is not None else fl["t"],
                    "first gripper contact with the wrong (first lifted) object", sub="first_lift", obj=fl["obj"])
    # 3 predicate achieved (stably) and later undone
    if p["stable_runs"] and not p["holds_end"]:
        t = min(p["stable_runs"][-1][1] + 1, lim)
        return done("undone", t, "step after the focus predicate last held (stably)", t,
                    "step after the focus predicate last held (stably)", held_at_start=p["held_at_start"])
    # 3b implicit container never opened
    ic = tl.get("implicit_containers", {}).get(str(focus))
    if ic is not None and not ic["open_at_start"] and ic["t_open"] is None:
        sub = "implicit_open_no_part_contact" if ic["t_part_contact"] is None else "implicit_open_partial"
        t, b = deadline(st.get("D_pred", [None] * (focus + 1))[focus], "focus predicate (container must be opened)")
        return done("articulation_fail", t, b, None, "articulation", sub=sub, max_move=ic["max_move"],
                    t_part_contact=ic["t_part_contact"])
    # 4 articulated
    if p["kind"] == "articulated":
        j = p["joints"][0] if p["joints"] and p["joints"][0] else {}
        if p["t_part_contact"] is None:
            sub = "no_part_contact"
        elif j and j.get("frac_max") is not None and j["frac_max"] < 0.1:
            sub = "touched_no_motion"
        else:
            sub = "partial_motion"
        t, b = deadline(st["D_pred"][focus], "focus predicate")
        return done("articulation_fail", t, b, None, "articulation", sub=sub, frac_end=j.get("frac_end"),
                    frac_max=j.get("frac_max"), t_part_contact=p["t_part_contact"])
    s = p["subject"]
    o = objs[s]
    lift_req = "push" not in tl["instruction"].lower()
    if o["t_contact"] is None:
        # 6 never touched the subject of the focus predicate
        lp = tl["last_progress"] if tl["last_progress"] is not None else -1
        after = sorted([(x[0], x[1], "object") for x in ng if x[0] > lp] + [(x[0], x[1], "fixture") for x in ngf if x[0] > lp])
        if after and after[0][2] == "fixture" and supports(after[0][1]):
            return done("fixture_collision", after[0][0], "first contact with the supporting / containing fixture after "
                        "the last progress event", after[0][0], "first gripper contact with the fixture that supports / "
                        "contains the goal object", sub="after_progress", obj=after[0][1])
        if after:
            tt = t_touch(after[0][1]) if after[0][2] == "object" else after[0][0]
            return done("wrong_object", after[0][0], "first non-goal engagement after the last progress event",
                        tt if tt is not None and tt > lp else after[0][0], "first contact with the wrong object after the last progress",
                        sub="after_progress" + ("_fixture" if after[0][2] == "fixture" else ""), obj=after[0][1])
        if tl["ends_in_stall"]:
            t = T - tl["final_stall_len"]
            return done("stall", t, "start of the final stall", t, "start of the final stall", sub="subject_never_touched")
        if slow_flag:
            t, b = deadline(st["D_pred"][focus], "focus predicate")
            return done("slow", t, b, None, "slow", sub="subject_never_touched", last_milestone=tl["last_milestone"])
        t, b = deadline(st["D_engage"] if tl["stage"] == 0 else st["D_pred"][focus], "focus subject engagement")
        return done("other", t, b, None, "other", sub="subject_never_touched")
    if o["t_lift"] is None:
        if lift_req:
            t, b = deadline(st["D_lift"].get(s), f"first lift of {s}")
            f_ = fa.get(s, [])
            te = f_[0]["t_closed"] if f_ else None
            return done("grasp_fail", t, b, te, "first failed grasp attempt (fingers closed, no carry)" if f_ else
                        "no grasp attempt near the object", t_contact=o["t_contact"], t_two_finger=o["t_two_finger"],
                        pushed=o["t_push"] is not None, max_height=o["max_height"], n_failed_grasps=len(f_),
                        sub="failed_attempt" if f_ else "no_attempt")
        t, b = deadline(st["D_pred"][focus], "focus predicate")
        return done("misplace", t, b, None, "push task: no release event", sub="pushed_not_in_region",
                    final_dist_xy=p["final_dist_xy"], final_dz=p["final_dz"])
    # [v3] releases away from the target that follow a carry of < SLIP_STEPS steps or end < SLIP_XY from the lift-off
    # point are grasp slips (object never transported); only the other releases make lost_object / misplace
    rel = [r for r in o["releases"] if r["kind"] in ("set_down", "dropped")]
    ns = [r for r in rel if not r.get("slip")]
    slips = [r for r in rel if r.get("slip")]
    drops = [r for r in ns if r["kind"] == "dropped"]
    if drops:
        return done("lost_object", drops[0]["t"], "first drop (release mid-air + fall) after a transport", drops[0]["t"],
                    "first drop (release mid-air + fall) after a transport", n_loss=len(drops), n_lifts=o["n_lifts"],
                    n_slips=len(slips), carrying_at_end=o["carrying_at_end"], final_dist_xy=p["final_dist_xy"],
                    final_dz=p["final_dz"])
    if o["carrying_at_end"]:
        if tl["ends_in_stall"]:
            t = T - tl["final_stall_len"]
            return done("stall", t, "start of the final stall", t, "start of the final stall", sub="holding_object")
        t, b = deadline(st["D_pred"][focus], "focus predicate")
        if slow_flag:
            return done("slow", t, b, None, "slow", sub="carrying_at_end", final_dist_xy=p["final_dist_xy"],
                        final_dz=p["final_dz"])
        return done("carry_no_place", t, b, None, "carry_no_place", final_dist_xy=p["final_dist_xy"],
                    final_dz=p["final_dz"], t_lift_last=[r["t_lift"] for r in o["releases"]][-1])
    if ns:
        return done("misplace", ns[-1]["t"], "last release of the focus subject", ns[0]["t"],
                    "first release of the focus subject away from the target (after a transport)",
                    sub="near_miss" if p["final_dist_xy"] < 0.05 else "far", final_dist_xy=p["final_dist_xy"],
                    final_dz=p["final_dz"], min_dist_xy=p["min_dist_xy"], n_lifts=o["n_lifts"], n_releases_away=len(ns),
                    n_slips=len(slips), t_last_release=ns[-1]["t"])
    if slips:
        return done("grasp_fail", slips[0]["t"], "first grasp slip (release after a carry < 10 steps or < 5 cm)",
                    slips[0]["t"], "first grasp slip (release after a carry < 10 steps or < 5 cm from the lift-off point)",
                    sub="slip", n_slips=len(slips), slip_kind=slips[0]["kind"], carry_steps=slips[0]["carry_steps"],
                    carry_xy=slips[0]["carry_xy"], t_contact=o["t_contact"], final_dist_xy=p["final_dist_xy"])
    t, b = deadline(st["D_pred"][focus], "focus predicate")
    return done("other", t, b, None, "other", sub="lifted_but_unclassified", releases=o["releases"])
