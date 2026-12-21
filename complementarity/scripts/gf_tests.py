"""Gated fusion supplement (EXPLORATORY): unit tests of docs/plan/PLAN_GATED_FUSION.md section 6, items 1-6.

  --synthetic   tests that need no real cache (random tensors; the real slot dimensions A 350, P 8, V 3072):
                1 bit-identity with MonitorLSTM (M6, M7 weights copied, gates exact ones), 2a-2d input reach,
                3 gates and parameter counts, 6b initial weights equal to MonitorLSTM under the same seed
  --real        tests on the real data (server): 4 splits, labels and standardisation statistics, 5 metric code on
                the real 815 pairs with ARTIFICIAL scores, 6a fit_gf (MonitorLSTM, M7) = rq3_train.fit_lstm bit for
                bit, 6c GF4 image projections and gates unchanged by training, 6d GF6 / GF7 gates changed by training
                (fold 0, seed 0, first grid configuration, 2 epochs)
Both flags may be given together. No test computes or reads a test-set metric of a trained model: the trained
models of 6a, 6c, 6d are compared with each other and with their initial weights only, and test 5 uses artificial
scores. Where possible a test also runs on an input for which it must fail ("fails_on_bad_input" must be true).

  source <mirror>/complementarity/env.sh
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_tests.py --synthetic
  CUDA_VISIBLE_DEVICES="" nice -n 10 $COMP_PY -B complementarity/scripts/gf_tests.py --real
Output: unit_tests.json (default $COMP_WORK/out/gated_fusion/gf25_v1/unit_tests.json). Results of the other mode
already in the file are kept if they were made with the same comp/gf.py (code_sha); all_passed is true only when every
test of both modes is present and passed. Exit code 1 if a test of this call fails.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

from comp import gf as GF, rq3_data as RD, rq3_train as RT  # noqa: E402
from comp.rq3_models import MonitorLSTM, arch_signature, n_params  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gf_run as GR  # noqa: E402

SYNTHETIC = ("1_bitwise_equal_monitorlstm", "2a_gf4_ignores_images", "2b_gf6_ignores_later_images",
             "2c_future_inputs_do_not_change_earlier_outputs", "2d_padding_calls", "3_gates_and_parameter_counts",
             "6b_initial_weights_equal_monitorlstm")
REAL = ("4_splits_labels_statistics", "5_metric_artificial_scores", "6a_fit_gf_equals_fit_lstm",
        "6c_gf4_unused_parameters_unchanged", "6d_gf6_gf7_gates_changed")
C = GF.C
N_SYN = 12


def now_tpe() -> str:
    return GR.now_tpe()


# ----------------------------------------------------------------------------------------------------------------
# synthetic data and helpers
def synth_data(seed: int = 0, n: int = N_SYN) -> RD.Data:
    rng = np.random.default_rng(seed)
    T = RD.T_MAX
    L = rng.integers(3, T + 1, n)
    L[0], L[1], L[2] = T, 1, 7                          # full length, one call only, short
    A = rng.standard_normal((n, T, RD.A_DIM)).astype(np.float16)
    P = rng.standard_normal((n, T, RD.P_DIM)).astype(np.float32)
    V = rng.standard_normal((n, T, RD.V_SLOT_DIM)).astype(np.float16)
    pad = np.arange(T)[None, :] >= L[:, None]
    A[pad], P[pad], V[pad] = 0, 0, 0                    # as in dataset.npz / vis file: zero beyond L
    return RD.Data(keys=np.array([f"syn{i}" for i in range(n)]), A=A, P=P, L=L.astype(np.int64),
                   fail=rng.integers(0, 2, n).astype(np.int64), task_id=(np.arange(n) % 10).astype(np.int64),
                   cell_id=(np.arange(n) // 2).astype(np.int64), fold=((np.arange(n) // 2) % 5).astype(np.int64),
                   in_E=np.ones(n, np.int64), n_tasks=10, V=V, tasks=np.array([f"t{i}" for i in range(10)]),
                   n_calls=L.astype(np.int64))


def copy_data(d: RD.Data) -> RD.Data:
    return RD.Data(keys=d.keys.copy(), A=d.A.copy(), P=d.P.copy(), L=d.L.copy(), fail=d.fail.copy(),
                   task_id=d.task_id.copy(), cell_id=d.cell_id.copy(), fold=d.fold.copy(), in_E=d.in_E.copy(),
                   n_tasks=d.n_tasks, V=np.array(d.V).copy(), tasks=d.tasks, n_calls=d.n_calls.copy())


def random_stats(model, seed: int) -> None:
    g = np.random.default_rng(seed)
    model.set_stats({s: (g.standard_normal(dm).astype(np.float32) * 0.1,
                         (0.5 + g.random(dm)).astype(np.float32)) for s, dm in model.dims.items()})


def gated(group: str, seed: int = 1, stats_seed: int = 2):
    torch.manual_seed(seed)
    m = GF.make_model(group, 10)
    random_stats(m, stats_seed)
    m.eval()
    return m


@torch.no_grad()
def logits(model, d: RD.Data, slot_group: str) -> tuple:
    dd = RT.DevData(d, "cpu", True)
    x, sh, m = dd.inputs(RD.GROUPS[slot_group], torch.arange(d.N), C)
    model.eval()
    return model(x, sh), m, x, sh


def eq(a: torch.Tensor, b: torch.Tensor) -> bool:
    return bool(torch.equal(a, b))


# ----------------------------------------------------------------------------------------------------------------
# synthetic tests
def t1_bitwise() -> dict:
    """Item 1: MonitorLSTM (M6, M7) weights and statistics buffers copied into the gated model, both gates exact ones,
    eval mode: outputs bit-identical. Must fail: the same copy with the sigmoid gates."""
    d = synth_data(1)
    out, ok, bad_differs = {}, True, True
    for src in ("M6", "M7"):
        torch.manual_seed(11)
        base = MonitorLSTM(RD.slot_dims(src), 10)
        random_stats(base, 12)
        base.eval()
        gm = GF.GatedMonitorLSTM(RD.slot_dims("M7"), 10, vision=True)
        res = gm.load_state_dict(base.state_dict(), strict=False)
        missing_ok = sorted(res.missing_keys) == sorted(GF.GATE_PARAMS["gate0"] + GF.GATE_PARAMS["gatet"]) \
            and not res.unexpected_keys
        gm.exact_gates = True
        y0, _, _, _ = logits(base, d, src)
        y1, _, _, _ = logits(gm, d, src)
        same = eq(y0, y1)
        gm.exact_gates = False
        y2, _, _, _ = logits(gm, d, src)
        bad_differs &= not eq(y0, y2)
        ok &= same and missing_ok
        out[src] = dict(bitwise_equal=same, only_gate_keys_missing=missing_ok,
                        max_abs_diff=float((y0 - y1).abs().max()))
    return dict(expected="gated model with copied MonitorLSTM weights and exact-one gates = MonitorLSTM bit for bit "
                         "(eval, real dims, M6 and M7 slot filling)", groups=out, passed=bool(ok),
                bad_input="sigmoid gates instead of exact ones", fails_on_bad_input=bool(bad_differs))


def t2a_gf4() -> dict:
    """Item 2: changing every image does not change GF4. (i) GF4 fed with the M7 slots (images present), images of
    all calls replaced; (ii) GF4 fed with the M4 slots (no image in the input at all) gives the same output as (i).
    Must fail: GF7 with the same change."""
    d = synth_data(2)
    d2 = copy_data(d)
    d2.V = np.random.default_rng(99).standard_normal(d.V.shape).astype(np.float16)
    m4 = gated("GF4")
    y_a, _, _, _ = logits(m4, d, "M7")
    y_b, _, _, _ = logits(m4, d2, "M7")
    y_c, _, _, _ = logits(m4, d, "M4")
    m7 = gated("GF7")
    z_a, _, _, _ = logits(m7, d, "M7")
    z_b, _, _, _ = logits(m7, d2, "M7")
    ok = eq(y_a, y_b) and eq(y_a, y_c)
    return dict(expected="GF4 outputs bit-identical when all images change; identical without any image input",
                images_changed_equal=eq(y_a, y_b), no_image_input_equal=eq(y_a, y_c), passed=bool(ok),
                bad_input="GF7 with all images changed", fails_on_bad_input=not eq(z_a, z_b))


def t2b_gf6() -> dict:
    """Item 2: changing the images of calls >= 1 does not change GF6 (slots filled as M6). Must fail: GF7."""
    d = synth_data(3)
    d2 = copy_data(d)
    rng = np.random.default_rng(98)
    d2.V[:, 1:] = rng.standard_normal(d2.V[:, 1:].shape).astype(np.float16)
    m6 = gated("GF6")
    m7 = gated("GF7")
    a, _, _, _ = logits(m6, d, "M6")
    b, _, _, _ = logits(m6, d2, "M6")
    za, _, _, _ = logits(m7, d, "M7")
    zb, _, _, _ = logits(m7, d2, "M7")
    return dict(expected="GF6 outputs bit-identical when the images of calls >= 1 change", equal=eq(a, b),
                passed=eq(a, b), bad_input="GF7 with the same change", fails_on_bad_input=not eq(za, zb))


def t2c_causal() -> dict:
    """Item 2: changing A, P and the image at calls > t leaves the outputs at calls <= t bit-identical (GF7; also
    GF6 and GF4), for t = 0, 1, 6, 12, 23. Must fail: changing call t itself changes the GF7 output at t."""
    d = synth_data(4)
    rng = np.random.default_rng(97)
    out, ok, bad = {}, True, True
    for t in (0, 1, 6, 12, 23):
        d2 = copy_data(d)
        d2.A[:, t + 1:] = rng.standard_normal(d2.A[:, t + 1:].shape).astype(np.float16)
        d2.P[:, t + 1:] = rng.standard_normal(d2.P[:, t + 1:].shape).astype(np.float32)
        d2.V[:, t + 1:] = rng.standard_normal(d2.V[:, t + 1:].shape).astype(np.float16)
        d3 = copy_data(d)
        d3.A[:, t] = rng.standard_normal(d3.A[:, t].shape).astype(np.float16)
        d3.V[:, t] = rng.standard_normal(d3.V[:, t].shape).astype(np.float16)
        r = {}
        for g in GF.GF_GROUPS:
            m = gated(g)
            sg = GF.SLOT_GROUP[g]
            a, _, _, _ = logits(m, d, sg)
            b, _, _, _ = logits(m, d2, sg)
            r[g] = eq(a[:, :t + 1], b[:, :t + 1])
            ok &= r[g]
            if g == "GF7":
                c3, _, _, _ = logits(m, d3, sg)
                bad &= not eq(a[:, t], c3[:, t])
        out[f"t{t}"] = r
    return dict(expected="outputs at calls <= t bit-identical after changing every input at calls > t",
                cases=out, passed=bool(ok), bad_input="change at call t itself (GF7)", fails_on_bad_input=bool(bad))


def t2d_padding() -> dict:
    """Item 2: padding calls (index >= L) changed -> the scores of the valid calls (rq3_train.score_lstm, NaN beyond
    L) and the masked BCE (rq3_train._masked_bce) bit-identical, for the three groups. Must fail: a change of the
    last valid call changes the loss (GF7)."""
    d = synth_data(5)
    rng = np.random.default_rng(96)
    pad = np.arange(RD.T_MAX)[None, :] >= d.L[:, None]
    d2 = copy_data(d)
    d2.A[pad] = rng.standard_normal((int(pad.sum()), RD.A_DIM)).astype(np.float16)
    d2.P[pad] = rng.standard_normal((int(pad.sum()), RD.P_DIM)).astype(np.float32)
    d2.V[pad] = rng.standard_normal((int(pad.sum()), RD.V_SLOT_DIM)).astype(np.float16)
    d3 = copy_data(d)
    last = d.L - 1
    d3.A[np.arange(d.N), last] = rng.standard_normal((d.N, RD.A_DIM)).astype(np.float16)
    y = torch.as_tensor(rng.integers(0, 2, d.N), dtype=torch.float32)
    out, ok, bad = {}, True, True
    for g in GF.GF_GROUPS:
        m = gated(g)
        sg = GF.SLOT_GROUP[g]
        res = []
        for dx in (d, d2, d3):
            dd = RT.DevData(dx, "cpu", True)
            sc = RT.score_lstm(m, dd, sg, np.arange(dx.N), C)
            lg, mk, _, _ = logits(m, dx, sg)
            s_, n_ = RT._masked_bce(lg, y, mk)
            res.append((sc, float(s_), float(n_)))
        same_sc = bool(np.array_equal(res[0][0], res[1][0], equal_nan=True))
        same_loss = res[0][1] == res[1][1] and res[0][2] == res[1][2]
        out[g] = dict(valid_scores_equal=same_sc, masked_loss_equal=same_loss, n_padding_calls=int(pad.sum()))
        ok &= same_sc and same_loss
        if g == "GF7":
            bad = res[0][1] != res[2][1]
    return dict(expected="valid-call scores and masked loss bit-identical after changing every padding call",
                groups=out, passed=bool(ok), bad_input="last valid call changed (GF7)", fails_on_bad_input=bool(bad))


def t3_gates() -> dict:
    """Item 3: GF6 and GF7 gates finite and strictly between 0 and 1 on non-degenerate synthetic input; both gate
    weights get a non-zero gradient from the masked BCE; parameter increment over MonitorLSTM = 16,512; GF6 and GF7
    have the same architecture, input dims and parameter count (and the LSTM input width 267). Must fail: GF4's gates
    get no gradient (they are not in its computation)."""
    d = synth_data(6)
    rng = np.random.default_rng(95)
    y = torch.as_tensor(rng.integers(0, 2, d.N), dtype=torch.float32)
    out, ok = {}, True
    for g in ("GF6", "GF7"):
        m = gated(g)
        _, mk, x, sh = logits(m, d, GF.SLOT_GROUP[g])
        g0, gt = m.gate_values(x, sh)
        valid = mk > 0
        vals = {k: v[valid] for k, v in (("g0", g0), ("gt", gt))}
        rng_ok = all(bool(torch.isfinite(v).all()) and float(v.min()) > 0.0 and float(v.max()) < 1.0
                     for v in vals.values())
        m.train()
        m.zero_grad(set_to_none=True)
        s_, n_ = RT._masked_bce(m(x, sh), y, mk)
        (s_ / n_).backward()
        grads = {k: (None if getattr(m, k).weight.grad is None else float(getattr(m, k).weight.grad.abs().sum()))
                 for k in ("gate0", "gatet")}
        grad_ok = all(v is not None and v > 0 and np.isfinite(v) for v in grads.values())
        out[g] = dict(gate_range_ok=rng_ok, gate_min={k: float(v.min()) for k, v in vals.items()},
                      gate_max={k: float(v.max()) for k, v in vals.items()}, gate_weight_grad_abs_sum=grads,
                      grad_nonzero=grad_ok)
        ok &= rng_ok and grad_ok
    m4 = gated("GF4")
    _, mk, x, sh = logits(m4, d, "M4")
    m4.train()
    s_, n_ = RT._masked_bce(m4(x, sh), y, mk)
    (s_ / n_).backward()
    gf4_no_grad = m4.gate0.weight.grad is None and m4.gatet.weight.grad is None \
        and m4.proj["V0"].weight.grad is None and m4.proj["Vt"].weight.grad is None
    mods = {g: GF.make_model(g, 10) for g in GF.GF_GROUPS}
    base = {g: n_params(MonitorLSTM(RD.slot_dims(g), 10)) for g in ("M6", "M7")}
    inc = {g: n_params(mods[g]) - base["M6" if g == "GF6" else "M7"] for g in ("GF6", "GF7")}
    same_arch = arch_signature(mods["GF6"]) == arch_signature(mods["GF7"]) == arch_signature(mods["GF4"])
    same_dims = mods["GF6"].dims == mods["GF7"].dims == RD.slot_dims("M7")
    width = {g: mods[g].lstm.input_size for g in GF.GF_GROUPS}
    cnt_ok = all(v == GF.GATE_PARAM_INCREMENT == 16512 for v in inc.values()) and same_arch and same_dims \
        and n_params(mods["GF6"]) == n_params(mods["GF7"]) and all(w == 267 for w in width.values())
    ok &= cnt_ok
    return dict(expected="gates finite in (0, 1); non-zero gate gradients; +16,512 parameters; GF6 = GF7 "
                         "architecture", groups=out, n_params={g: n_params(mods[g]) for g in GF.GF_GROUPS},
                n_params_monitorlstm=base, increment=inc, same_architecture=same_arch, same_input_dims=same_dims,
                lstm_input_width=width, passed=bool(ok), bad_input="GF4 (gates and image projections outside the "
                "computation)", gf4_gates_and_image_proj_no_grad=gf4_no_grad, fails_on_bad_input=bool(gf4_no_grad))


def t6b_init() -> dict:
    """Item 6b: under the same torch seed the shared parameters of the gated model (GF4, GF6, GF7) start equal to
    those of MonitorLSTM (M6 and M7 slots), for the 15 (fold, seed) torch seeds of c = 25. Must fail: another seed."""
    out, ok, bad = {}, True, True
    for f in range(RD.N_FOLDS):
        for s in (0, 1, 2):
            si = RT.seed_int(s, f, C)
            ref = {}
            for src in ("M6", "M7"):
                torch.manual_seed(si)
                ref[src] = MonitorLSTM(RD.slot_dims(src), 10).state_dict()
            r = True
            for g in GF.GF_GROUPS:
                torch.manual_seed(si)
                st = GF.make_model(g, 10).state_dict()
                for src in ("M6", "M7"):
                    r &= all(torch.equal(st[k], v) for k, v in ref[src].items())
            ok &= r
            out[f"f{f}s{s}"] = r
    torch.manual_seed(RT.seed_int(0, 0, C) + 1)
    other = GF.make_model("GF7", 10).state_dict()
    torch.manual_seed(RT.seed_int(0, 0, C))
    ref0 = MonitorLSTM(RD.slot_dims("M7"), 10).state_dict()
    bad = not all(torch.equal(other[k], v) for k, v in ref0.items() if k.endswith("weight"))
    return dict(expected="shared parameters and buffers of the gated models = MonitorLSTM under the same seed",
                folds_seeds=out, passed=bool(ok), bad_input="gated model built with seed + 1",
                fails_on_bad_input=bool(bad))


# ----------------------------------------------------------------------------------------------------------------
# real-data tests
def fit_small(dd, d, sp, y, group, model_cls=None, use_orig=False):
    gc = RT.grid_configs()[0]
    if use_orig:
        return RT.fit_lstm(dd, d, sp, y, group, C, gc["lr"], gc["wd"], 0, max_epochs=2)
    return GF.fit_gf(dd, d, sp, y, group, C, gc["lr"], gc["wd"], 0, max_epochs=2, model_cls=model_cls)


def t6a(dd, d, sp, y, fit_gf7) -> dict:
    m1, i1 = fit_small(dd, d, sp, y, "M7", use_orig=True)
    m2, i2 = fit_small(dd, d, sp, y, "M7", model_cls=MonitorLSTM)
    s1 = GF.state_sha1(m1)
    same = s1 == i2["state_sha1"] and i1["history"] == i2["history"] and i1["val_loss"] == i2["val_loss"] \
        and i1["best_epoch"] == i2["best_epoch"]
    bad = fit_gf7["state_sha1"] != s1 and fit_gf7["history"] != i1["history"]
    return dict(expected="fit_gf with MonitorLSTM and the M7 slots = rq3_train.fit_lstm (fold 0, seed 0, "
                         + RT.grid_configs()[0]["cfg"] + ", 2 epochs, true labels): state sha1 and every epoch's train "
                         "and validation BCE identical", state_sha1_fit_lstm=s1, state_sha1_fit_gf=i2["state_sha1"],
                history_fit_lstm=i1["history"], history_fit_gf=i2["history"], model_cls=i2["model_cls"],
                passed=bool(same), bad_input="fit_gf with the gated GF7 model (same seed and data)",
                fails_on_bad_input=bool(bad))


def init_model(group: str, fold: int = 0, seed: int = 0):
    torch.manual_seed(RT.seed_int(seed, fold, C))
    return GF.make_model(group, 10)


def t6c(model4, info4) -> dict:
    ref = init_model("GF4").state_dict()
    fin = {k: v.cpu() for k, v in model4.state_dict().items()}
    names = GF.IMAGE_PARAMS + GF.GATE_PARAMS["gate0"] + GF.GATE_PARAMS["gatet"]
    same = {k: bool(torch.equal(ref[k], fin[k])) for k in names}
    a_changed = not torch.equal(ref["proj.A.weight"], fin["proj.A.weight"])
    vbuf = all(bool((fin[f"mu_{s}"] == 0).all()) and bool((fin[f"sd_{s}"] == 1).all()) for s in ("V0", "Vt"))
    ok = all(same.values()) and info4["unused_unchanged"] is True and vbuf
    return dict(expected="GF4 (2 epochs): image projections and gates bit-identical to the initial weights rebuilt "
                         "from the seed; image statistics buffers untouched (0 / 1); info unused_unchanged true",
                params_unchanged=same, info_unused_unchanged=info4["unused_unchanged"], image_buffers_default=vbuf,
                history=info4["history"], passed=bool(ok), bad_input="the same comparison on proj.A (trained)",
                fails_on_bad_input=bool(a_changed))


def t6d(fits: dict, info4) -> dict:
    out, ok = {}, True
    for g in ("GF6", "GF7"):
        m, info = fits[g]
        ref = init_model(g).state_dict()
        fin = {k: v.cpu() for k, v in m.state_dict().items()}
        ch = {k: not all(torch.equal(ref[n], fin[n]) for n in names) for k, names in GF.GATE_PARAMS.items()}
        gs = info["gate_stats"]
        gs_ok = all(np.isfinite([v["mean"], v["min"], v["max"]]).all() and 0 < v["min"] <= v["mean"] <= v["max"] < 1
                    for v in gs.values())
        r = all(ch.values()) and info["gate_changed"] == {"gate0": True, "gatet": True} and gs_ok
        out[g] = dict(gate_changed_vs_rebuilt_init=ch, info_gate_changed=info["gate_changed"],
                      gate_stats_validation=gs, gate_stats_in_0_1=gs_ok, history=info["history"])
        ok &= r
    return dict(expected="GF6, GF7 (2 epochs): both gate weights differ from the initial weights rebuilt from the "
                         "seed; info gate_changed true; validation gate statistics finite in (0, 1)", groups=out,
                passed=bool(ok), bad_input="GF4 gates (not in the computation)",
                fails_on_bad_input=bool(info4["unused_unchanged"]))


def np_slot_stats(d: RD.Data, src: str, idx: np.ndarray, c: int = C) -> tuple:
    """Independent implementation: mean and sd over the valid calls (t < min(L, c)) of the episodes idx."""
    s1, s2, n = 0.0, 0.0, 0
    for i in idx:
        k = int(min(d.L[i], c))
        if src == "V0":
            x = np.repeat(np.asarray(d.V[i, 0], np.float64)[None], k, 0)
        elif src == "Vt":
            x = np.asarray(d.V[i, :k], np.float64)
        else:
            x = np.asarray(getattr(d, src)[i, :k], np.float64)
        s1 = s1 + x.sum(0)
        s2 = s2 + (x * x).sum(0)
        n += k
    mu = s1 / n
    return mu, np.sqrt(np.maximum(s2 / n - mu * mu, 0.0))


def t4(d: RD.Data, fits: dict) -> dict:
    splits = {f: RD.make_split(d, f) for f in range(RD.N_FOLDS)}
    # splits
    sizes, disjoint, test_count = {}, True, np.zeros(d.N, int)
    for f, sp in splits.items():
        cs = [set(np.unique(d.cell_id[x]).tolist()) for x in (sp.train, sp.val, sp.test)]
        dj = not (cs[0] & cs[1] or cs[0] & cs[2] or cs[1] & cs[2])
        sizes[f] = [len(sp.train), len(sp.val), len(sp.test)]
        disjoint &= dj and tuple(sizes[f]) == GR.SPLIT_SIZES and bool((d.fold[sp.test] == f).all())
        test_count[sp.test] += 1
    test_once = bool((test_count == 1).all())
    # labels: through the runner's job list and label cache (the path every fit takes)
    rd_settings = GR.make_settings(False, "-", "-", RD.keys_sha(d.keys), d.N)
    jobs = GR.all_jobs(rd_settings, list(GF.LABEL_SCHEMES))
    cache = GR.LabelCache(d, splits)
    sha = {}
    nan_ok = True
    for j in jobs:
        y = cache.for_job(j)
        nan_ok &= bool(np.isnan(y[splits[j["fold"]].test]).all())
        nan_ok &= bool(np.isfinite(y[np.concatenate([splits[j["fold"]].train, splits[j["fold"]].val])]).all())
        sha.setdefault((j["labels"], j["fold"], j["seed"]), {}).setdefault(j["group"], set()).add(GF.y_fit_sha(y))
    same_groups = all(len(set().union(*v.values())) == 1 and set(v) == set(GF.GF_GROUPS) for v in sha.values())
    one = {k: next(iter(set().union(*v.values()))) for k, v in sha.items()}
    differ = all(one[("perm", f, s)] != one[("true", f, s)] and one[("bern", f, s)] != one[("true", f, s)]
                 for f in range(RD.N_FOLDS) for s in (0, 1, 2))
    # y_fit_sha recorded by V4 E1 for the same (labels, fold, seed)
    v4p = GR.REPO / "audit" / "results" / "final_1223_v4" / "e1" / "fits.csv"
    v4 = {}
    has_col = False
    if v4p.exists():
        with open(v4p, newline="") as fh:
            rows = list(csv.DictReader(fh))
        has_col = bool(rows) and "y_fit_sha" in rows[0]
        if has_col:
            for r in rows:
                v4.setdefault((r["labels"], int(r["fold"]), int(r["seed"])), set()).add(r["y_fit_sha"])
    v4_cmp = {}
    v4_ok = True
    if has_col:
        for k, s in one.items():
            if k in v4:
                m = len(v4[k]) == 1 and s in v4[k]
                v4_cmp[f"{k[0]}-f{k[1]}-s{k[2]}"] = m
                v4_ok &= m
        v4_ok &= len(v4_cmp) == len(one)
    bad_v4 = has_col and ("perm", 0, 1) in v4 and one[("perm", 0, 0)] not in v4[("perm", 0, 1)]
    # standardisation statistics: buffers of the fitted fold-0 models = independent train-only statistics
    sp0 = splits[0]
    st = {}
    st_ok, st_bad = True, True
    for g in GF.GF_GROUPS:
        m = fits[g][0]
        r = {}
        for name, src in RD.GROUPS[GF.SLOT_GROUP[g]]:
            mu, sd = np_slot_stats(d, src, sp0.train)
            bm = getattr(m, f"mu_{name}").cpu().double().numpy()
            bs = getattr(m, f"sd_{name}").cpu().double().numpy()
            dm = float(np.max(np.abs(bm - mu)))
            dsd = float(np.max(np.abs(bs - np.maximum(sd, 1e-6))))
            tol = 1e-4 * max(1.0, float(np.max(np.abs(mu))))
            r[name] = dict(max_abs_mu=dm, max_abs_sd=dsd, ok=dm <= tol and dsd <= 1e-4 * max(1.0, float(sd.max())))
            st_ok &= r[name]["ok"]
            mu_all, _ = np_slot_stats(d, src, np.concatenate([sp0.train, sp0.val]))
            st_bad &= float(np.max(np.abs(bm - mu_all))) > dm
        if g == "GF4":
            r["image_buffers_default"] = all(bool((getattr(m, f"mu_{s}") == 0).all())
                                             and bool((getattr(m, f"sd_{s}") == 1).all()) for s in ("V0", "Vt"))
            st_ok &= r["image_buffers_default"]
        st[g] = r
    ok = disjoint and test_once and same_groups and differ and nan_ok and st_ok and (v4_ok if has_col else True)
    return dict(expected="scenes disjoint per fold, sizes 1920 / 480 / 600, every episode a test episode of exactly "
                         "one fold; y_fit_sha identical for the three groups of every (labels, fold, seed) and equal "
                         "to V4 E1 fits.csv; perm and bern differ from true; test labels NaN; standardisation "
                         "buffers = train-only statistics (independent implementation)",
                split_sizes=sizes, splits_ok=bool(disjoint), test_once=test_once,
                y_fit_sha_same_for_groups=bool(same_groups), perm_bern_differ_from_true=bool(differ),
                labels_nan_on_test_only=bool(nan_ok), v4_fits_csv_has_column=has_col,
                v4_y_fit_sha_equal=v4_cmp, v4_all_equal=bool(v4_ok), y_fit_sha={f"{k[0]}-f{k[1]}-s{k[2]}": v
                                                                                for k, v in one.items()},
                stats=st, stats_train_only=bool(st_ok), passed=bool(ok),
                bad_input="statistics over train + validation (must differ from the buffers more); V4 sha of perm "
                          "seed 1 against ours of perm seed 0",
                fails_on_bad_input=bool(st_bad and (bad_v4 if has_col else True)))


def t5(d: RD.Data) -> dict:
    """Item 5 on the real 815 pairs with ARTIFICIAL scores (no model is involved): all right -> 1, all wrong -> 0,
    all tied -> 0.5 (also ties within 1e-6); a score set minus itself -> difference 0 and interval [0, 0]; through
    rq3_train.running_max_at, comp.pairs pair_value_matrix / bootstrap_distribution / percentile_ci."""
    from comp import pairs as CP
    pairs = CP.build_pairs(C)
    L = np.minimum(d.L, C)
    valid = np.arange(C)[None, :] < L[:, None]
    rng = np.random.default_rng(7)

    def percall(v):
        pc = np.broadcast_to(np.asarray(v, np.float64)[:, None], (d.N, C)).copy()
        pc[~valid] = np.nan
        return pc

    def sdict(pc):
        return dict(zip(d.keys.tolist(), RT.running_max_at(pc, C).tolist()))

    fail = d.fail.astype(float)
    sets = {"all_right": percall(0.2 + 0.6 * fail), "all_wrong": percall(0.8 - 0.6 * fail),
            "all_tied": percall(np.full(d.N, 0.4)), "tied_within_1e-6": percall(0.4 + 5e-7 * fail)}
    exp = {"all_right": 1.0, "all_wrong": 0.0, "all_tied": 0.5, "tied_within_1e-6": 0.5}
    out, ok = {}, True
    for k, pc in sets.items():
        M = CP.pair_value_matrix([sdict(pc)] * 3, pairs, 1e-6)
        v = M.mean(0)
        auc = float(v.mean())
        lo, hi = CP.percentile_ci(CP.bootstrap_distribution(v, pairs, "init"), 0.95)
        r = abs(auc - exp[k]) < 1e-12 and abs(lo - exp[k]) < 1e-12 and abs(hi - exp[k]) < 1e-12
        out[k] = dict(auroc=auc, ci=[lo, hi], expected=exp[k], ok=bool(r))
        ok &= r
    # a random artificial score set (3 seeds) minus itself
    rs = [sdict(np.where(valid, rng.random((d.N, C)), np.nan)) for _ in range(3)]
    A = CP.pair_value_matrix(rs, pairs, 1e-6).mean(0)
    diff = A - A
    bt = CP.bootstrap_distribution(diff, pairs, "init")
    lo, hi = CP.percentile_ci(bt, 0.95)
    self_ok = float(diff.mean()) == 0.0 and lo == 0.0 and hi == 0.0
    ok &= self_ok
    # must fail: the random set against a second random set
    rs2 = [sdict(np.where(valid, rng.random((d.N, C)), np.nan)) for _ in range(3)]
    B = CP.pair_value_matrix(rs2, pairs, 1e-6).mean(0)
    lo2, hi2 = CP.percentile_ci(CP.bootstrap_distribution(A - B, pairs, "init"), 0.95)
    return dict(expected="AUROC 1 / 0 / 0.5 / 0.5 with intervals at the same value; self-difference 0, interval "
                         "[0, 0]", n_pairs=int(pairs.n_pairs), n_scenes=int(pairs.n_cells), n_tasks=int(pairs.n_tasks),
                cases=out, self_difference=dict(point=float(diff.mean()), ci=[lo, hi], ok=bool(self_ok)),
                passed=bool(ok and pairs.n_pairs == 815), bad_input="two independent random score sets",
                bad_ci=[lo2, hi2], fails_on_bad_input=bool(not (lo2 == 0.0 and hi2 == 0.0)))


# ----------------------------------------------------------------------------------------------------------------
def run_synthetic() -> dict:
    RT.setup_torch(1)
    return {"1_bitwise_equal_monitorlstm": t1_bitwise(), "2a_gf4_ignores_images": t2a_gf4(),
            "2b_gf6_ignores_later_images": t2b_gf6(), "2c_future_inputs_do_not_change_earlier_outputs": t2c_causal(),
            "2d_padding_calls": t2d_padding(), "3_gates_and_parameter_counts": t3_gates(),
            "6b_initial_weights_equal_monitorlstm": t6b_init()}


def run_real(device: str) -> dict:
    RT.setup_torch(1)
    d = RD.load_dataset(GR.dataset_path(), GR.vis_file(), mmap_vis=False)
    dd = RT.DevData(d, device, True)
    sp = RD.make_split(d, 0)
    y = GF.fit_labels(d, sp, "true", 0)
    fits = {g: fit_small(dd, d, sp, y, g) for g in GF.GF_GROUPS}
    tests = {}
    tests["4_splits_labels_statistics"] = t4(d, fits)
    tests["5_metric_artificial_scores"] = t5(d)
    tests["6a_fit_gf_equals_fit_lstm"] = t6a(dd, d, sp, y, fits["GF7"][1])
    tests["6c_gf4_unused_parameters_unchanged"] = t6c(*fits["GF4"])
    tests["6d_gf6_gf7_gates_changed"] = t6d(fits, fits["GF4"][1])
    return tests


def test_ok(t: dict) -> bool:
    return bool(t.get("passed")) and bool(t.get("fails_on_bad_input", True))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"], help="device of the --real fits")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if not (a.synthetic or a.real):
        sys.exit("give --synthetic and / or --real")
    if a.device == "cpu" and os.environ.get("CUDA_VISIBLE_DEVICES", None) != "":
        sys.exit('run with CUDA_VISIBLE_DEVICES="" (CPU)')
    if a.device == "cuda":
        GR.pick_device()
    out = Path(a.out) if a.out else GR.out_dir(GR.FORMAL) / "unit_tests.json"
    csha = GF.code_sha()
    tsha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    prev = json.loads(out.read_text()) if out.exists() else {}
    keep = prev.get("tests", {}) if prev.get("code_sha") == csha else {}
    modes = prev.get("modes", {}) if prev.get("code_sha") == csha else {}
    new = {}
    for mode, fn in (("synthetic", run_synthetic), ("real", lambda: run_real(a.device))):
        if not getattr(a, mode):
            continue
        t0 = time.time()
        res = fn()
        for k, t in res.items():
            t["mode"] = mode
        new.update(res)
        modes[mode] = dict(time=now_tpe(), seconds=round(time.time() - t0, 1), device="cpu" if mode == "synthetic"
                           else a.device, torch=torch.__version__, commit=GR.git_commit(), tests_sha=tsha,
                           all_passed=all(test_ok(t) for t in res.values()))
    tests = {**keep, **new}
    expected = list(SYNTHETIC) + list(REAL)
    complete = all(k in tests for k in expected)
    doc = dict(all_passed=bool(complete and all(test_ok(tests[k]) for k in expected)), complete=bool(complete),
               expected_tests=expected, code_sha=csha, modes=modes, tests=tests)
    GF.write_json_atomic(out, doc)
    for k in expected:
        if k in new:
            t = new[k]
            print(f"{k:<50} passed={t['passed']} fails_on_bad_input={t.get('fails_on_bad_input', '-')}")
    print(f"this call: {'ALL PASSED' if all(test_ok(t) for t in new.values()) else 'FAILED'}; file: complete="
          f"{complete} all_passed={doc['all_passed']} -> {out}")
    sys.exit(0 if all(test_ok(t) for t in new.values()) else 1)


if __name__ == "__main__":
    main()
