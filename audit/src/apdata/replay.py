"""Rebuild the LIBERO env of a campaign episode and evaluate quantities on the LOGGED simulator states (F2/F3).

No physics is stepped: for every policy step t the logged state sim_state[t] (float32 copy of [time, qpos, qvel]
recorded after env.step) is written into the sim with the logged per-episode body poses injected (fixture
placement is re-sampled at every LIBERO reset; see [exp-R] journal), followed by mj_forward. On that state we
evaluate each BDDL goal predicate separately (env._eval_predicate, the same function the env's success check uses),
all gripper / arm contacts (incl. fixtures, which the campaign arrays do not track), articulated joint values, and
subject / target positions; [v2] also the value of every non-robot hinge / slide joint (all drawers / doors / knobs),
the gripper contact with each joint's moving subtree, and the `open` predicate of placement targets that are regions
of an articulated object (implicit "open the drawer first" preconditions). Optionally renders camera frames (needs EGL; set MUJOCO_EGL_DEVICE_ID).

Caveat: contacts after mj_forward on the final state can differ slightly from the contacts MuJoCo held at the end
of env.step (computed before the last integration substep); the campaign's own touch flags are the latter. Both
are compared in the replay output (`touch_agree`).
"""
from __future__ import annotations

import json

import numpy as np

UNARY = {"open": "is_open", "close": "is_close", "turnon": "turn_on", "turnoff": "turn_off"}


def _is_grip(name: str) -> bool:
    n = name.lower()
    return ("gripper" in n) or ("finger" in n) or ("hand" in n)  # same rule as vlafd.rollout.SceneTracker


class TaskReplayer:
    def __init__(self, bddl_rel: str, goal: list[str], render: bool = False, size: int = 256):
        from vlafd import rollout as R
        from vlafd import specs as S

        R.write_libero_config()
        if render:
            from libero.libero.envs import OffScreenRenderEnv

            env = OffScreenRenderEnv(bddl_file_name=str(S.BDDL_ROOT / bddl_rel), camera_heights=size, camera_widths=size)
        else:
            from libero.libero.envs.env_wrapper import ControlEnv

            env = ControlEnv(bddl_file_name=str(S.BDDL_ROOT / bddl_rel), has_renderer=False,
                             has_offscreen_renderer=False, use_camera_obs=False)
        env.seed(0)
        env.reset()
        self.env, self.inner = env, env.env
        self.sim = self.inner.sim
        self.size = size
        m = self.model = self.sim.model
        self.goal = list(goal)
        self.tracker = R.SceneTracker(env)  # same object order / root resolution as the campaign arrays
        self.objects = list(self.tracker.objects)
        nb = m.nbody
        self.body_names = [m.body_id2name(i) or "" for i in range(nb)]
        parent = np.array(m.body_parentid)
        root = np.zeros(nb, int)
        for b in range(nb):
            x = b
            while parent[x] > 0:
                x = parent[x]
            root[b] = x
        self.root = root
        self.is_grip = np.array([_is_grip(n) for n in self.body_names])
        self.is_arm = np.array([(n.startswith("robot0_") or n.startswith("mount0_")) and not g
                                for n, g in zip(self.body_names, self.is_grip)])
        # tracked movable objects
        self.obj_of_body = np.full(nb, -1)
        for k, o in enumerate(self.objects):
            r = self.tracker.obj_root.get(o)
            if r is None:
                continue
            rid = m.body_name2id(r)
            self.obj_of_body[root == rid] = k
        # fixtures (not tracked by the campaign arrays)
        self.fixtures = sorted(self.inner.fixtures_dict.keys())
        self.fix_of_body = np.full(nb, -1)
        for k, f in enumerate(self.fixtures):
            try:
                rid = m.body_name2id(self.inner.fixtures_dict[f].root_body)
            except Exception:
                continue
            self.fix_of_body[root == rid] = k
        # movable bodies (free joints) that are not tracked objects
        free_bodies = [int(m.jnt_bodyid[j]) for j in range(m.njnt) if int(m.jnt_type[j]) == 0]
        self.untracked_free = [self.body_names[b] for b in free_bodies
                               if self.obj_of_body[b] < 0 and not self.body_names[b].startswith(("robot0", "gripper0"))]
        # goal predicates
        self.preds = []
        for p in self.goal:
            toks = p.split()
            op = toks[0].lower()
            d = dict(text=p, op=op, args=toks[1:])
            if op in UNARY:
                name = toks[1]
                if name in self.inner.object_sites_dict:
                    joints = list(self.inner.object_sites_dict[name].joints)
                    owner = self.inner.object_states_dict[name].parent_name
                else:
                    joints = list(self.inner.get_object(name).joints)
                    owner = name
                d.update(kind="articulated", entity=name, owner=owner, joints=joints)
            else:
                subj, tgt = toks[1], toks[2]
                tkind = "site" if tgt in self.inner.object_sites_dict else "body"
                owner = self.inner.object_states_dict[tgt].parent_name if tkind == "site" else tgt
                d.update(kind="placement", subject=subj, target=tgt, target_kind=tkind, target_owner=owner)
            self.preds.append(d)
        # articulated parts: bodies moved by the goal joints (+ their subtrees)
        self.part_of_body = np.zeros((nb, len(self.preds)), bool)
        self.joint_addr, self.joint_names, self.joint_pred = [], [], []
        for i, d in enumerate(self.preds):
            if d["kind"] != "articulated":
                continue
            for jn in d["joints"]:
                jid = m.joint_name2id(jn)
                jb = int(m.jnt_bodyid[jid])
                sub = np.zeros(nb, bool)
                for b in range(nb):
                    x = b
                    while x > 0:
                        if x == jb:
                            sub[b] = True
                            break
                        x = parent[x]
                self.part_of_body[:, i] |= sub
                self.joint_addr.append(int(m.jnt_qposadr[jid]))
                self.joint_names.append(jn)
                self.joint_pred.append(i)
        self.geom_body = np.array(m.geom_bodyid)
        # [v2] every hinge / slide joint of a non-robot body (drawers, doors, knobs of ALL fixtures / objects, not only
        # the goal ones) + the gripper contact with its moving subtree
        self.fj_addr, self.fj_names, self.fj_owner, self.fj_type = [], [], [], []
        fj_sub = []
        for j in range(m.njnt):
            if int(m.jnt_type[j]) not in (2, 3):
                continue
            jb = int(m.jnt_bodyid[j])
            rname = self.body_names[root[jb]]
            if rname.startswith(("robot0", "gripper0", "mount0")) or self.body_names[jb].startswith(("robot0", "gripper0")):
                continue
            sub = np.zeros(nb, bool)
            for b in range(nb):
                x = b
                while x > 0:
                    if x == jb:
                        sub[b] = True
                        break
                    x = parent[x]
            k_f = self.fix_of_body[jb]
            k_o = self.obj_of_body[jb]
            owner = self.fixtures[k_f] if k_f >= 0 else (self.objects[k_o] if k_o >= 0 else rname)
            self.fj_addr.append(int(m.jnt_qposadr[j]))
            self.fj_names.append(m.joint_id2name(j))
            self.fj_owner.append(owner)
            self.fj_type.append("slide" if int(m.jnt_type[j]) == 2 else "hinge")
            fj_sub.append(sub)
        self.fj_part = np.stack(fj_sub, 1) if fj_sub else np.zeros((nb, 0), bool)
        # [v2] implicit containers: placement targets that are regions of an articulated object (drawer region):
        # the region's own `open` predicate is evaluated at every step
        self.impl = []
        for i, d in enumerate(self.preds):
            if d["kind"] == "placement" and d["target_kind"] == "site":
                try:
                    js = list(self.inner.object_sites_dict[d["target"]].joints)
                except Exception:
                    js = []
                if js:
                    d["target_joints"] = js
                    self.impl.append(i)

    # ------------------------------------------------------------------
    def joint_boundaries(self) -> list[list[float]]:
        """Joint values at which the predicate function of each goal joint switches (scan of the object's own
        is_open / is_close / turn_on / turn_off(qpos) over [-3.2, 3.2])."""
        out = []
        grid = np.linspace(-3.2, 3.2, 12801)
        for jn, i in zip(self.joint_names, self.joint_pred):
            d = self.preds[i]
            fn = getattr(self.inner.get_object(d["owner"]), UNARY[d["op"]])
            v = np.array([bool(fn(float(q))) for q in grid])
            sw = np.flatnonzero(v[1:] != v[:-1])
            out.append([float((grid[s] + grid[s + 1]) / 2) for s in sw])
        return out

    def load_episode(self, z):
        names = [str(x) for x in z["body_names"]]
        assert names == self.body_names, "body names differ between logged model and rebuilt env"
        self.model.body_pos[:] = z["model_body_pos"]
        self.model.body_quat[:] = z["model_body_quat"]
        objs = [str(o) for o in z["objects"]]
        assert objs == self.objects, (objs, self.objects)

    def set_state(self, x):
        self.sim.set_state_from_flattened(np.asarray(x, np.float64))
        self.sim.forward()

    def contacts(self):
        raw = self.sim.data._data
        n = int(raw.ncon)
        if n == 0:
            return np.zeros(0, int), np.zeros(0, int)
        g1 = np.asarray(raw.contact.geom1[:n])
        g2 = np.asarray(raw.contact.geom2[:n])
        return self.geom_body[g1], self.geom_body[g2]

    def eval_episode(self, z) -> dict:
        self.load_episode(z)
        S = np.asarray(z["sim_state"])
        T, P, n_obj, n_fix = len(S), len(self.preds), len(self.objects), len(self.fixtures)
        pred = np.zeros((T, P), bool)
        pred_err = np.zeros(P, int)
        grip_obj = np.zeros((T, n_obj), bool)
        grip_fix = np.zeros((T, n_fix), bool)
        grip_part = np.zeros((T, P), bool)
        arm_obj = np.zeros((T, n_obj), bool)
        jq = np.zeros((T, len(self.joint_addr)), np.float32)
        subj_pos = np.full((T, P, 3), np.nan, np.float32)
        tgt_pos = np.full((T, P, 3), np.nan, np.float32)
        data = self.sim.data
        obj_bid = self.inner.obj_body_id
        nfj = len(self.fj_addr)
        jq_fix = np.zeros((T, nfj), np.float32)
        grip_fj = np.zeros((T, nfj), bool)
        impl_open = np.full((T, P), -1, np.int8)
        for t in range(T):
            self.set_state(S[t])
            if nfj:
                jq_fix[t] = data.qpos[self.fj_addr]
            for i in self.impl:
                try:
                    impl_open[t, i] = int(bool(self.inner._eval_predicate(["open", self.preds[i]["target"]])))
                except Exception:
                    pass
            for i, d in enumerate(self.preds):
                try:
                    pred[t, i] = bool(self.inner._eval_predicate(d["text"].split()))
                except Exception:
                    pred_err[i] += 1
                if d["kind"] == "placement":
                    subj_pos[t, i] = data.body_xpos[obj_bid[d["subject"]]]
                    if d["target_kind"] == "site":
                        tgt_pos[t, i] = data.get_site_xpos(d["target"])
                    else:
                        tgt_pos[t, i] = data.body_xpos[obj_bid[d["target"]]]
            if self.joint_addr:
                jq[t] = data.qpos[self.joint_addr]
            b1, b2 = self.contacts()
            for ba, bb in ((b1, b2), (b2, b1)):
                g = self.is_grip[ba] & ~self.is_grip[bb]
                if g.any():
                    o = self.obj_of_body[bb[g]]
                    grip_obj[t, o[o >= 0]] = True
                    f = self.fix_of_body[bb[g]]
                    grip_fix[t, f[f >= 0]] = True
                    grip_part[t] |= self.part_of_body[bb[g]].any(0)
                    if nfj:
                        grip_fj[t] |= self.fj_part[bb[g]].any(0)
                a = self.is_arm[ba]
                if a.any():
                    o = self.obj_of_body[bb[a]]
                    arm_obj[t, o[o >= 0]] = True
        # [v3] support / containment at t = 0: contacts between each tracked object and each fixture (and between
        # tracked objects) on the first logged state
        obj_fix_t0 = np.zeros((n_obj, n_fix), bool)
        obj_obj_t0 = np.zeros((n_obj, n_obj), bool)
        if T:
            self.set_state(S[0])
            b1, b2 = self.contacts()
            for ba, bb in ((b1, b2), (b2, b1)):
                oa = self.obj_of_body[ba]
                fb = self.fix_of_body[bb]
                ob = self.obj_of_body[bb]
                m1 = (oa >= 0) & (fb >= 0)
                obj_fix_t0[oa[m1], fb[m1]] = True
                m2 = (oa >= 0) & (ob >= 0) & (oa != ob)
                obj_obj_t0[oa[m2], ob[m2]] = True
        cond_rep = pred.all(1) if P else np.zeros(T, bool)
        logged_touch = np.asarray(z["touch"], bool)
        return dict(pred=pred, pred_err=pred_err, cond_replay=cond_rep, grip_obj=grip_obj, grip_fix=grip_fix,
                    grip_part=grip_part, arm_obj=arm_obj, jq=jq, subj_pos=subj_pos, tgt_pos=tgt_pos,
                    jq_fix=jq_fix, grip_fj=grip_fj, impl_open=impl_open, obj_fix_t0=obj_fix_t0, obj_obj_t0=obj_obj_t0,
                    cond_mismatch=int((cond_rep != np.asarray(z["cond"][:, 0], bool)).sum()),
                    touch_agree=float((grip_obj == logged_touch).mean()) if n_obj else 1.0,
                    touch_logged_only=int((logged_touch & ~grip_obj).sum()),
                    touch_replay_only=int((grip_obj & ~logged_touch).sum()))

    def static_info(self) -> dict:
        return dict(preds=self.preds, objects=self.objects, fixtures=self.fixtures, joint_names=self.joint_names,
                    joint_pred=self.joint_pred, joint_boundaries=self.joint_boundaries(),
                    fix_joint_names=self.fj_names, fix_joint_owner=self.fj_owner, fix_joint_type=self.fj_type, impl_preds=self.impl,
                    untracked_free_bodies=self.untracked_free)

    # ------------------------------------------------------------------ rendering (render=True only)
    def render(self, x, camera: str = "agentview") -> np.ndarray:
        self.set_state(x)
        img = self.sim.render(width=self.size, height=self.size, camera_name=camera)
        return np.ascontiguousarray(img[::-1, ::-1])  # same orientation as the policy input (vlafd.rollout)

    def close(self):
        try:
            self.env.close()
        except Exception:
            pass


def static_json(info: dict) -> str:
    return json.dumps(info)
