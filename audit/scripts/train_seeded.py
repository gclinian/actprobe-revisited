"""Run the repo's Table-1 TRAIN worker unchanged except for the model/optimizer RNG seed.

The released runner (scripts/_table1_core.py::train) hard-codes torch/np/random seed 0 for every run;
the 3 "runs" differ only by their fixed data partition. To measure init/shuffle variance we re-run
the identical worker with seed S by source-patching those three lines (nothing else changes).

Usage: python -B scripts/train_seeded.py --seed S --benchmark B --split {allseen,unseen} --output DIR
"""
import argparse
import importlib.util
import inspect
import sys
import types
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
REPO = RUN / "third_party/actprobe"

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--benchmark", required=True)
ap.add_argument("--split", required=True)
ap.add_argument("--output", type=Path, required=True)
ap.add_argument("--run", default=None, help="only this run id (run_1/run_2/run_3); default all three")
ap.add_argument("--device", default="cpu", help="cpu (= repo) or cuda: same recipe, tensors moved to GPU")
a = ap.parse_args()
import os  # noqa: E402
# One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): CUDA only on physical GPU 1 (CUDA_VISIBLE_DEVICES=1,
# device cuda / cuda:0); a CPU run hides all GPUs. [exp-G0J guard]
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from gpuguard import assert_gpu1  # noqa: E402
if a.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
else:
    assert_gpu1(render=False)
import os  # noqa: E402
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # needed by use_deterministic_algorithms on CUDA

sys.path.insert(0, str(REPO / "scripts"))
import _table1_core  # noqa: E402

src = inspect.getsource(_table1_core)
old = "    torch.manual_seed(0)\n    np.random.seed(0)\n    random.seed(0)\n"
assert src.count(old) == 1, "unexpected _table1_core source; refusing to patch"
src = src.replace(old, f"    torch.manual_seed({a.seed})\n    np.random.seed({a.seed})\n    random.seed({a.seed})\n")
if a.device != "cpu":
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
mod.__file__ = _table1_core.__file__
exec(compile(src, _table1_core.__file__ + f"[seed={a.seed}]", "exec"), mod.__dict__)
sys.modules["_table1_core"] = mod

spec = importlib.util.spec_from_file_location("reproduce_table1", REPO / "scripts/reproduce_table1.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
import json  # noqa: E402
config = json.loads(runner.CONFIG.read_text())
if a.run:
    rs = config["benchmarks"][a.benchmark]["runs"]
    config["benchmarks"][a.benchmark]["runs"] = [r for r in rs if r["id"] == a.run]
a.output = a.output.resolve()
a.output.mkdir(parents=True, exist_ok=True)
args = argparse.Namespace(worker=a.benchmark, mode="train", output=a.output, splits=[a.split], epochs=None)
runner.worker(args, config)
