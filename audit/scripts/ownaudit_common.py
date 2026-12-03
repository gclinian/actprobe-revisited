"""Shared paths / loaders for experiment F-audit (own SmolVLA nominal-LIBERO rollouts).

Layout (all under results/own/audit/):
  dataset/            own_build_dataset.py output (--out) + extra/ (ownaudit_extra.py) + audit_eps.json,
                      audit_calls.npz (ownaudit_dataset.py) + instr_emb.pkl (ownaudit_embed.py)
  folds/<setting>/    {seen_k, unseen_k}.json + folds_meta.json (ownaudit_folds.py; cv_lib-compatible)
  baselines/<setting>/<fold>/<det>/          deterministic detectors (cv_lib layout)
  runs/<setting>/<fold>/<det>/seed<S>/       ActProbe variants and SAFE probes (cv_lib layout)
Episode dict keys used by the training / scoring code: audit_id (= campaign episode key), task_id (= task string),
label (1 = failure), length (= number of policy calls), raw (L, 2) float32 = [ACM, TCE] in the chosen action space
(columns as the ActProbe repo's PAPER_FEAT_IDX order: action_norm, chunk_mse), instruction, suite, seed, init, group.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

for _v in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:   # before numpy is imported anywhere
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

RUN = Path(__file__).resolve().parents[1]
AUD = RUN / "results/own/audit"
DS = AUD / "dataset"
FOLDS = AUD / "folds"
SUITES = ["libero_10", "libero_spatial", "libero_goal", "libero_object"]
SHORT = {"libero_10": "L10", "libero_spatial": "spatial", "libero_goal": "goal", "libero_object": "object",
         "all40": "all40"}
N_SEEN = 5
N_UNSEEN = 5
SPACE = "e"      # main feature space: real action units (chunks_env); "n" = normalised policy output
MIN_CLASS = 20   # a suite is a setting if it has >= 20 failures and >= 20 successes


def fold_names(setting):
    return [f"seen_{k}" for k in range(N_SEEN)] + [f"unseen_{k}" for k in range(N_UNSEEN)]


def settings():
    p = FOLDS / "settings.json"
    return json.loads(p.read_text())["settings"] if p.exists() else []


def virtual_settings():
    """all40@<suite>: all40-trained probes evaluated on one suite (ownaudit_virtual.py)."""
    p = FOLDS / "virtual.json"
    return [v["setting"] for v in json.loads(p.read_text())["virtual"]] if p.exists() else []


def label(setting):
    if setting.startswith("all40@"):
        return f"all40-trained, evaluated on {setting.split('@', 1)[1]}"
    return setting


def sha_file(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def load_eps_table():
    return json.loads((DS / "audit_eps.json").read_text())


_CALLS = {}


def load_calls():
    if not _CALLS:
        z = np.load(DS / "audit_calls.npz", allow_pickle=False)
        _CALLS.update({k: z[k] for k in z.files})
    return _CALLS


def episodes(space=SPACE, with_init=False):
    """{audit_id: ep} for all episodes of the audit dataset (features of the chosen action space)."""
    tab = load_eps_table()
    c = load_calls()
    off = c["call_off"]
    out = {}
    for i, r in enumerate(tab):
        lo, hi = int(off[i]), int(off[i + 1])
        assert hi - lo == r["length"]
        ep = dict(r)
        ep["raw"] = np.stack([c[f"acm_{space}"][lo:hi], c[f"tce_{space}"][lo:hi]], 1).astype(np.float32)
        for k in ["samp_var", "stac_multi", "stac_energy", "instr_gap", "tce", "acm"]:
            ep[k] = c[f"{k}_{space}"][lo:hi].astype(np.float64)
        ep["hs_lo"], ep["hs_hi"] = int(c["hs_lo"][i]), int(c["hs_hi"][i])
        if with_init:
            olo, ohi = int(c["obj_off"][i]), int(c["obj_off"][i + 1])
            ep["init_obj_pos"] = c["init_obj_pos"][olo:ohi].astype(np.float64)
        out[r["audit_id"]] = ep
    return out


def hidden_states():
    """{suite: (n_calls_suite, 3, 960) float16 memmap}."""
    man = json.loads((DS / "manifest.json").read_text())
    return {b: np.load(DS / f"{b}_emb_req.npy", mmap_mode="r") for b in SUITES if b in man["suites"]}


def hs_of(ep, parts):
    """Concatenated [agent-view, wrist, language] pooled prefix vectors of row 0: (L, 2880) float32.
    hs_lo / hs_hi are rows of the episode's suite file <suite>_emb_req.npy; parts = hidden_states()."""
    x = np.asarray(parts[ep["suite"]][ep["hs_lo"]:ep["hs_hi"]], np.float32)
    return x.reshape(x.shape[0], -1)


def read_fold(setting, fold):
    return json.loads((FOLDS / setting / f"{fold}.json").read_text())


def read_meta(setting):
    return json.loads((FOLDS / setting / "folds_meta.json").read_text())


def build_partition(setting, fold, index):
    fx = read_fold(setting, fold)
    part = {g: [index[i] for i in fx[g]] for g in ["train", "val", "test"]}
    sets = [set(fx[g]) for g in ["train", "val", "test"]]
    allids = set(read_meta(setting)["episodes"])
    assert set().union(*sets) == allids and sum(map(len, sets)) == len(allids)
    if fold.startswith("unseen"):
        assert not ({e["task_id"] for e in part["test"]} & {e["task_id"] for e in part["train"] + part["val"]})
    return part, fx


def single_threads():
    os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
