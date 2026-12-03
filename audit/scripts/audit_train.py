"""Input-masked ActProbe variants + non-learned baselines on the 27 official Table-1 cells.

One process = one benchmark (each benchmark has its own package named `lib`).
Data loading / partition construction is copied verbatim (logic) from
third_party/actprobe/scripts/reproduce_table1.py::worker; training is the official
_table1_core.train() (imported, unmodified on CPU). Variants mask inputs only:
z-scoring happens first (inside the official CachedDataset), masking after (in a subclass).

GPU (--device cuda:N): the official train()/predict() are CPU-only, so -- like
scripts/train_seeded.py (read-only reference) -- the _table1_core source is patched in memory
to move tensors to the device. Nothing in third_party/ is edited. Device is recorded per run.

Usage:
  python -B scripts/audit_train.py --benchmark B --cells allseen_run_1 --variants full lang_only [--device cuda:1]
  python -B scripts/audit_train.py --benchmark B --baselines           # all cells, non-learned baselines + raw dump
"""
import argparse
import importlib.util
import inspect
import json
import os
import sys
import time
import types
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"
OUT_DEFAULT = RUN / "results/audit_P"

# variant -> (keep ACM+TCE columns, keep t/100 column, keep task embedding)
VARIANTS = {
    "full":      (True,  True,  True),
    "no_lang":   (True,  True,  False),
    "feat_only": (True,  False, False),
    "feat_lang": (True,  False, True),
    "lang_time": (False, True,  True),
    "lang_only": (False, False, True),
    "time_only": (False, True,  False),
}

ap = argparse.ArgumentParser()
ap.add_argument("--benchmark", required=True)
ap.add_argument("--cells", nargs="*", help="e.g. allseen_run_1 unseen_run_2 (default: all cells of the benchmark)")
ap.add_argument("--variants", nargs="*", default=list(VARIANTS))
ap.add_argument("--device", default="cpu")
ap.add_argument("--baselines", action="store_true", help="write non-learned baselines + raw test features instead of training")
ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
ap.add_argument("--overwrite", action="store_true")
ap.add_argument("--rescore-val", action="store_true", help="write val_scores.npz/val_episodes.json from saved model.pt")
ap.add_argument("--epochs", type=int, default=None, help="timing/smoke only; never used for reported results")
a = ap.parse_args()
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): CUDA only on physical GPU 1 (CUDA_VISIBLE_DEVICES=1,
# device cuda / cuda:0); a CPU run hides all GPUs. [exp-G0J guard]
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
if a.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
else:
    assert_gpu1(render=False)

# ---- environment exactly as the official worker ----
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
for key in ["ACTPROBE_Q_AUC_MODE", "GROOT_ROOT", "PI0_ROOT", "PI05_ROOT", "OPENVLA_LIBERO_ROOT"]:
    os.environ.pop(key, None)
if a.device != "cpu":
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
benchmark = a.benchmark
sys.path[:0] = [str(REPO / "benchmarks" / benchmark / "code"), str(REPO), str(REPO / "scripts")]

import numpy as np  # noqa: E402
import torch  # noqa: E402

import _table1_core as core  # noqa: E402

if a.device != "cpu":
    # same in-memory patch idea as scripts/train_seeded.py --device (moves tensors to GPU)
    src = inspect.getsource(core)
    reps = [
        ("    model = model_module.ActProbeNet()\n", f"    model = model_module.ActProbeNet().to('{a.device}')\n"),
        ("        for x, lang, lengths, labels, _ in tr_loader:\n",
         "        for x, lang, lengths, labels, _ in tr_loader:\n"
         f"            x, lang, lengths, labels = x.to('{a.device}'), lang.to('{a.device}'), lengths.to('{a.device}'), labels.to('{a.device}')\n"),
        ("torch.arange(scores.shape[1])[None, :]", "torch.arange(scores.shape[1], device=scores.device)[None, :]"),
        ("    for x, lang, lengths, labels, tasks in batches:\n        scores = model(x, lang, lengths)\n",
         "    for x, lang, lengths, labels, tasks in batches:\n        _d = next(model.parameters()).device\n"
         "        scores = model(x.to(_d), lang.to(_d), lengths).cpu()\n"),
        ("    model.load_state_dict(best_state)\n", "    model.load_state_dict(best_state)\n    model = model.cpu()\n"),
    ]
    for o, n in reps:
        assert src.count(o) == 1, f"patch anchor not unique/found: {o!r}"
        src = src.replace(o, n)
    mod = types.ModuleType("_table1_core")
    mod.__file__ = core.__file__
    exec(compile(src, core.__file__ + f"[device={a.device}]", "exec"), mod.__dict__)
    sys.modules["_table1_core"] = mod
    core = mod

spec = importlib.util.spec_from_file_location("reproduce_table1", REPO / "scripts/reproduce_table1.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
from lib import data, splits  # noqa: E402
from lib.methods import actprobe  # noqa: E402
from lib_shared import metrics  # noqa: E402

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)

config = json.loads(runner.CONFIG.read_text())
setting = config["benchmarks"][benchmark]
runner.verify_files(setting["data_sha256"])
runs = setting["runs"]
if a.cells:
    runs = [r for r in runs if f"{r['split']}_{r['id']}" in a.cells]
    assert len(runs) == len(a.cells), f"unknown cell in {a.cells}"
runner.verify_files({r["partition"]: r["partition_sha256"] for r in runs})

# ---- data loading: same steps/checks as runner.worker ----
episodes = data.load_metrics_logs()
for task, items in episodes.items():
    for index, ep in enumerate(items):
        ep["audit_id"] = f"{task}/loader_row_{index}"
if benchmark == "openvla_libero":
    episodes = data.subsample_50eps(episodes, seed=42)
if {k: len(v) for k, v in episodes.items()} != setting["cohort_per_task"]:
    raise ValueError("Loaded cohort differs from the configured release")
embeddings = data.load_qwen3_embeddings() if benchmark.startswith("pi05_") else data.load_task_embeddings()
episodes = actprobe.subset_2feat(episodes)
EMB_KEY = (lambda ep: ep["instruction"]) if benchmark.startswith("pi05_") else (lambda ep: ep["task_id"])
for task, items in episodes.items():
    for ep in items:
        if ep["length"] != len(ep["raw"]) or ep["raw"].shape[1] != 2:
            raise ValueError(f"Bad feature dimensions: {ep['audit_id']}")
        if not np.isfinite(ep["raw"]).all() or EMB_KEY(ep) not in embeddings:
            raise ValueError(f"Bad features or missing embedding: {ep['audit_id']}")
episode_index = {e["audit_id"]: e for items in episodes.values() for e in items}
assert len(episode_index) == sum(map(len, episodes.values()))
# column order check: raw[:, 0] must be action_norm, raw[:, 1] chunk_mse
_full_key = "raw_full" if benchmark == "openvla_libero" else "raw10"
_names = getattr(data, "METRIC_KEYS", None) or getattr(data, "FEATURE_NAMES", None)
_idx = list(actprobe.PAPER_FEAT_IDX)
if _names is not None:
    assert [_names[i] for i in _idx] == ["action_norm", "chunk_mse"], (_names, _idx)
COLS_CHECKED = dict(feat_idx=_idx, names=[_names[i] for i in _idx] if _names else None)


def build_partition(run):
    fixed = json.loads((REPO / run["partition"]).read_text())
    assert set(fixed) == {"train", "val", "test"}
    partition = {g: [episode_index[i] for i in fixed[g]] for g in ["train", "val", "test"]}
    ids = {g: [e["audit_id"] for e in partition[g]] for g in partition}
    sets = [set(v) for v in ids.values()]
    assert not any(sets[i] & sets[j] for i in range(3) for j in range(i))
    assert set().union(*sets) == set(episode_index)
    if run["split"] == "unseen":
        assert not ({e["task_id"] for e in partition["test"]} &
                    {e["task_id"] for e in partition["train"] + partition["val"]})
    return partition, ids


def dump(path, value):
    core.dump(path, value)


def save_scores(d, test_eps, score_list, extra=None, prefix=""):
    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"{prefix}scores.npz", **{f"episode_{j}": np.asarray(s, dtype=np.float64)
                                            for j, s in enumerate(score_list)})
    dump(d / f"{prefix}episodes.json", [dict(audit_id=e["audit_id"], task_id=e["task_id"], label=int(e["label"]),
                                    length=int(e["length"]), **({"instruction": e["instruction"]}
                                                                if "instruction" in e else {}))
                               for e in test_eps])
    if extra is not None:
        dump(d / "meta.json", extra)


class MaskedDataset(core.CachedDataset):
    """Official CachedDataset (z-scoring + t/100 inside), then zero the masked inputs."""
    keep = (True, True, True)

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        kf, kt, kl = self.keep
        if kf and kt and kl:
            return
        new = []
        for x, lang, length, label, task in self.items:
            x = x.clone()
            if not kf:
                x[:, 0:2] = 0.
            if not kt:
                x[:, 2] = 0.
            if not kl:
                lang = torch.zeros_like(lang)
            if not kf:
                assert torch.count_nonzero(x[:, 0:2]) == 0
            if not kt:
                assert torch.count_nonzero(x[:, 2]) == 0
            if not kl:
                assert torch.count_nonzero(lang) == 0
            new.append((x, lang, length, label, task))
        self.items = new


core.CachedDataset = MaskedDataset   # core.loader looks the class up in this module namespace


def check_batch(batch, keep):
    x, lang, lengths, labels, tasks = batch
    kf, kt, kl = keep
    assert x.shape[-1] == 3 and lang.shape[-1] == 1024
    if not kf:
        assert torch.count_nonzero(x[..., 0:2]) == 0
    else:
        assert torch.count_nonzero(x[..., 0:2]) > 0
    if not kt:
        assert torch.count_nonzero(x[..., 2]) == 0
    else:
        assert torch.count_nonzero(x[..., 2]) > 0
    if not kl:
        assert torch.count_nonzero(lang) == 0
    else:
        assert torch.count_nonzero(lang) > 0


def train_cells():
    for run in runs:
        cell = f"{run['split']}_{run['id']}"
        partition, ids = build_partition(run)
        for variant in a.variants:
            keep = VARIANTS[variant]
            d = a.out / benchmark / cell / variant
            if (d / "result.json").exists() and not a.overwrite:
                print(f"skip existing {d}", flush=True)
                continue
            d.mkdir(parents=True, exist_ok=True)
            try:   # per-job lock so two pools can never train the same (cell, variant) concurrently
                fd = os.open(d / ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"{os.getpid()} {a.device} {time.time()}\n".encode()); os.close(fd)
            except FileExistsError:
                print(f"locked by another process, skip {d}", flush=True)
                continue
            if (d / "result.json").exists() and not a.overwrite:   # finished between check and lock
                os.remove(d / ".lock")
                print(f"skip existing {d}", flush=True)
                continue
            MaskedDataset.keep = keep
            t0 = time.monotonic()
            model, mean, std, epoch = core.train(partition, embeddings, splits, actprobe, benchmark, d, a.epochs)
            elapsed = time.monotonic() - t0
            n_params = sum(p.numel() for p in model.parameters())
            test_loader = core.loader(partition["test"], embeddings, mean, std, benchmark)
            check_batch(next(iter(test_loader)), keep)
            preds = core.predict(model, test_loader)
            auc, values, cutoffs = core.score(preds)
            assert abs(auc - 100 * metrics.q_auc(preds, mode="taskmax", q=.25)) < 1e-10
            for p, e in zip(preds, partition["test"]):
                assert p["length"] == e["length"] and p["task_id"] == e["task_id"] and p["label"] == int(e["label"])
            torch.save(dict(model_state_dict=model.state_dict(), norm_mean=mean.tolist(), norm_std=std.tolist(),
                            selected_epoch=epoch, device=a.device, variant=variant, keep=list(keep)), d / "model.pt")
            save_val(model, partition, mean, std, keep, d, scored_on="in-process after training (CPU model)")
            hist = json.loads((d / "history.json").read_text())
            save_scores(d, partition["test"], [p["scores"] for p in preds])
            dump(d / "result.json", dict(benchmark=benchmark, split=run["split"], run=run["id"], variant=variant,
                                         keep_feat=keep[0], keep_time=keep[1], keep_lang=keep[2],
                                         auc_taskmax_q25=auc, selected_epoch=epoch, epochs_limit=a.epochs,
                                         epochs_run=hist.get("epochs_run"), device=a.device,
                                         torch=str(torch.__version__), n_params=n_params,
                                         train_seconds=elapsed, norm_mean=mean.tolist(), norm_std=std.tolist(),
                                         counts={g: len(v) for g, v in ids.items()}, columns=COLS_CHECKED))
            os.remove(d / ".lock")
            print(f"{benchmark} {cell} {variant} [{a.device}]: auc={auc:.4f} epoch={epoch} "
                  f"({elapsed:.0f}s, {hist.get('epochs_run')} epochs)", flush=True)


def save_val(model, partition, mean, std, keep, d, scored_on):
    MaskedDataset.keep = keep
    val_loader = core.loader(partition["val"], embeddings, mean, std, benchmark)
    check_batch(next(iter(val_loader)), keep)
    vp = core.predict(model, val_loader)
    for p, e in zip(vp, partition["val"]):
        assert p["length"] == e["length"] and p["task_id"] == e["task_id"] and p["label"] == int(e["label"])
    save_scores(d, partition["val"], [p["scores"] for p in vp], prefix="val_")
    dump(d / "val_meta.json", dict(scored_on=scored_on, n=len(vp)))


def rescore_val():
    for run in runs:
        cell = f"{run['split']}_{run['id']}"
        partition, ids = build_partition(run)
        for variant in a.variants:
            d = a.out / benchmark / cell / variant
            if not (d / "result.json").exists() or (d / "val_scores.npz").exists():
                continue
            ck = torch.load(d / "model.pt", map_location="cpu", weights_only=True)
            model = actprobe.ActProbeNet()
            model.load_state_dict(ck["model_state_dict"])
            mean = np.array(ck["norm_mean"], dtype=np.float32); std = np.array(ck["norm_std"], dtype=np.float32)
            # consistency: re-scoring test from the checkpoint must reproduce the saved test scores
            MaskedDataset.keep = VARIANTS[variant]
            tp = core.predict(model, core.loader(partition["test"], embeddings, mean, std, benchmark))
            z = np.load(d / "scores.npz")
            err = max(float(np.abs(z[f"episode_{j}"] - p["scores"]).max()) for j, p in enumerate(tp))
            assert err < 1e-6, (d, err)
            save_val(model, partition, mean, std, VARIANTS[variant], d,
                     scored_on=f"rescored later from model.pt on CPU (test re-score max diff {err:.1e})")
            print(f"rescored val {d} (test check diff {err:.1e})", flush=True)


def failure_rates(eps, key):
    out = {}
    for e in eps:
        out.setdefault(key(e), []).append(int(e["label"]))
    return {k: float(np.mean(v)) for k, v in out.items()}


def baselines():
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    try:
        from lib.methods import stac
    except ImportError:
        stac = None
    for run in runs:
        cell = f"{run['split']}_{run['id']}"
        partition, ids = build_partition(run)
        tr, te = partition["train"], partition["test"]
        cd = a.out / benchmark / cell
        cd.mkdir(parents=True, exist_ok=True)
        # raw (un-normalised) test features
        np.savez_compressed(cd / "raw_test.npz", **{f"episode_{j}": e["raw"] for j, e in enumerate(te)})
        dump(cd / "raw_test_columns.json", dict(columns=["action_norm (ACM)", "chunk_mse (TCE)"], **COLS_CHECKED))
        train_rate = failure_rates(tr, lambda e: e["task_id"])
        test_rate = failure_rates(te, lambda e: e["task_id"])
        global_rate = float(np.mean([int(e["label"]) for e in tr]))
        dump(cd / "cell_meta.json", dict(benchmark=benchmark, split=run["split"], run=run["id"],
                                         counts={g: len(v) for g, v in ids.items()},
                                         train_task_failure_rate=train_rate, test_task_failure_rate=test_rate,
                                         train_global_failure_rate=global_rate,
                                         test_tasks=sorted(test_rate), train_tasks=sorted(train_rate),
                                         val_tasks=sorted({e["task_id"] for e in partition["val"]}),
                                         emb_key="instruction" if benchmark.startswith("pi05_") else "task_id"))
        T = [e["length"] for e in te]
        const = lambda vals: [np.full(t, v, dtype=np.float64) for t, v in zip(T, vals)]  # noqa: E731
        det = {}
        det["task_prior"] = const([train_rate.get(e["task_id"], global_rate) for e in te])
        det["task_oracle"] = const([test_rate[e["task_id"]] for e in te])
        # language-only learned priors (train split only)
        Xtr = np.stack([np.asarray(embeddings[EMB_KEY(e)], dtype=np.float64) for e in tr])
        ytr = np.array([int(e["label"]) for e in tr])
        Xte = np.stack([np.asarray(embeddings[EMB_KEY(e)], dtype=np.float64) for e in te])
        sc = StandardScaler().fit(Xtr)
        lr = LogisticRegression(penalty="l2", C=1.0, max_iter=2000).fit(sc.transform(Xtr), ytr)
        # evaluate once per distinct embedding key, then map (batched BLAS gave 1e-16 within-key differences,
        # which would break the exact within-task ties of a constant-per-task score)
        ukeys = sorted({EMB_KEY(e) for e in te})
        Xu = np.stack([np.asarray(embeddings[k], dtype=np.float64) for k in ukeys])
        pu = dict(zip(ukeys, lr.predict_proba(sc.transform(Xu))[:, 1]))
        det["lang_logreg"] = const([pu[EMB_KEY(e)] for e in te])

        def knn(unit_emb, unit_rate):
            keys = sorted(unit_emb)
            E = np.stack([unit_emb[k] for k in keys])
            E = E / np.linalg.norm(E, axis=1, keepdims=True)
            r = np.array([unit_rate[k] for k in keys])
            Q = Xu / np.linalg.norm(Xu, axis=1, keepdims=True)
            s = Q @ E.T / 0.05
            w = np.exp(s - s.max(1, keepdims=True))
            w /= w.sum(1, keepdims=True)
            vu = dict(zip(ukeys, w @ r))
            return [vu[EMB_KEY(e)] for e in te]
        key_rate = failure_rates(tr, EMB_KEY)
        key_emb = {k: np.asarray(embeddings[k], dtype=np.float64) for k in key_rate}
        det["lang_knn"] = const(knn(key_emb, key_rate))   # units = embedding keys (task; instruction for pi05)
        if benchmark.startswith("pi05_"):
            task_emb = {}
            for t in train_rate:
                ks = sorted({EMB_KEY(e) for e in tr if e["task_id"] == t})
                v = np.stack([np.asarray(embeddings[k], dtype=np.float64) for k in ks])
                v = v / np.linalg.norm(v, axis=1, keepdims=True)
                task_emb[t] = v.mean(0)
            det["lang_knn_task"] = const(knn(task_emb, train_rate))
        det["step_index"] = [np.arange(t, dtype=np.float64) for t in T]
        det["tce_max"] = [e["raw"][:, 1].astype(np.float64) for e in te]
        det["acm_max"] = [e["raw"][:, 0].astype(np.float64) for e in te]
        det["neg_acm"] = [-e["raw"][:, 0].astype(np.float64) for e in te]
        cums = [np.cumsum(e["raw"][:, 1].astype(np.float32)) for e in te]
        stac_src = "manual cumsum(chunk_mse) (no stac.py in this benchmark)"
        if stac is not None:
            full_eps = [dict(e, raw=e[_full_key]) for e in te]
            rep = stac.score_episodes(full_eps, variant="cumsum")
            for r_, c_ in zip(rep, cums):
                np.testing.assert_array_equal(r_["scores"], c_)
            cums = [r_["scores"] for r_ in rep]
            stac_src = "lib.methods.stac.score_episodes(variant='cumsum') on full-feature raw"
        det["stac_cumsum"] = cums
        for name in ["task_prior", "task_oracle", "lang_logreg", "lang_knn", "lang_knn_task"]:
            if name in det:
                seen = {}
                for e, arr in zip(te, det[name]):
                    k = EMB_KEY(e) if name.startswith("lang_") else e["task_id"]
                    assert seen.setdefault(k, arr[0]) == arr[0]
        for name, s in det.items():
            for arr, t in zip(s, T):
                assert arr.shape == (t,) and np.isfinite(arr).all()
            save_scores(cd / name, te, s, dict(detector=name, learned=name.startswith("lang_"),
                                                uses_test_labels=(name == "task_oracle"),
                                                note=stac_src if name == "stac_cumsum" else None))
        print(f"{benchmark} {cell}: baselines written ({len(det)})", flush=True)


if a.baselines:
    baselines()
elif a.rescore_val:
    rescore_val()
else:
    train_cells()
