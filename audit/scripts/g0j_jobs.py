"""[exp-G0J] Job files for the GPU-1 re-runs: every job of a group whose device in
results/gpu0_rerun/inventory_jobs.csv is GPU0 or unknown->GPU0 (J4: all 90 trainings, because their embedding input
was computed on an unknown GPU). Same script, seed, configuration and inputs as the original; only the output root
(results/gpu0_rerun/jobs/<group>/<same relative path>) and the device (physical GPU 1 = cuda:0 under
CUDA_VISIBLE_DEVICES=1) differ.
Usage: python scripts/g0j_jobs.py J2 [J1 ...]   -> logs/gpu0_rerun/<group>/jobs.jsonl
"""
import csv
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
PY = str(RUN / "env/bin/python")
INV = list(csv.DictReader(open(RUN / "results/gpu0_rerun/inventory_jobs.csv")))
J = "results/gpu0_rerun/jobs"


def bad(r):
    return r["device"] in ("GPU0", "unknown->GPU0")


def j2():
    out = []
    for r in INV:
        if r["group"] == "J2" and bad(r):
            b, f, v, s = r["job"].split("/")
            o = f"{J}/J2/runs/{b}/{f}/{v}/{s}"
            out.append(dict(id=r["job"], group="J2", out=o, done=o + "/result.json", orig=r["original"],
                            cmd=[PY, "-B", "scripts/cv_train.py", "--benchmark", b, "--fold", f, "--variant", v,
                                 "--seed", s[4:], "--device", "cuda:0", "--out", f"{J}/J2/runs"]))
    # GR00T (slow) first, so that the small jobs fill the tail (cv_launch.py also started GR00T first)
    out.sort(key=lambda x: x["id"].split("/")[0] != "groot_robocasa")
    return out


def j1():
    out = []
    for r in INV:
        if r["group"] == "J1" and bad(r):
            if r["job"].startswith("_sanity/"):
                _, tag, b, cell, v = r["job"].split("/")
                root = f"{J}/J1/_sanity/{tag}"
            else:
                b, cell, v = r["job"].split("/")
                root = f"{J}/J1"
            o = f"{root}/{b}/{cell}/{v}"
            out.append(dict(id=r["job"], group="J1", out=o, done=o + "/result.json", orig=r["original"],
                            cmd=[PY, "-B", "scripts/audit_train.py", "--benchmark", b, "--cells", cell, "--variants", v,
                                 "--device", "cuda:0", "--out", root]))
    out.sort(key=lambda x: "groot_robocasa" not in x["id"])
    return out


def j5():
    out = []
    for r in INV:
        if r["group"] == "J5" and bad(r):
            b, f, m, s = r["job"].split("/")
            o = f"{J}/J5/runs/{b}/{f}/{m}/{s}"
            cmd = [PY, "-B", "scripts/hs_train.py", "--benchmark", b, "--fold", f, "--method", m, "--seeds", s[4:],
                   "--out", f"{J}/J5/runs"]
            if m in ("safe_mlp", "safe_lstm"):          # as scripts/hs_launch.py did
                cmd += ["--num-workers", "0"]
            out.append(dict(id=r["job"], group="J5", out=o, done=o + "/result.json", orig=r["original"], cmd=cmd))
    return out


def j4():
    env = dict(PYTHONDONTWRITEBYTECODE="1", CUBLAS_WORKSPACE_CONFIG=":4096:8")   # as scripts/expB_launch_train.sh
    out = [dict(id="expB_embed", group="J4", out=f"{J}/J4", done=f"{J}/J4/instr_emb.pkl", orig="results/expB/instr_emb.pkl",
                env=dict(env, EXPB_EMBED_OUT=str(RUN / f"{J}/J4"), HF_HUB_OFFLINE="1"),
                cmd=[PY, "scripts/expB_embed.py"])]
    return out


def j4_train():
    env = dict(PYTHONDONTWRITEBYTECODE="1", CUBLAS_WORKSPACE_CONFIG=":4096:8")
    # the original ran 4 worker processes, each a fixed slice jobs[w::4] in sequence (scripts/expB_launch_train.sh);
    # the re-run keeps exactly that partition and order, all four on GPU 1
    return [dict(id=f"expB_train_w{w}", group="J4", out=f"{J}/J4/train", done=f"{J}/J4/train/.worker{w}_done",
                 orig="results/expB/train", env=env,
                 cmd=["bash", "-c", f"{PY} scripts/expB_train.py --jobs all --worker {w} --nworkers 4 --impl copy "
                                    f"--device cuda --outroot {J}/J4/train --emb {J}/J4/instr_emb.pkl "
                                    f"&& touch {J}/J4/train/.worker{w}_done"]) for w in range(4)]


def j3():
    out = []
    for r in INV:
        if r["group"] == "J3" and bad(r):
            if r["job"].startswith("gpu_seed0_test_"):
                bs = r["job"][len("gpu_seed0_test_"):]
                tagdir, seed = "table1_train_gpu_seed0_test", "0"
            else:
                tag, bs = r["job"].split("_", 2)[0:2], r["job"].split("_", 2)[2]
                seed = r["job"].split("_")[1][len("seed"):]
                tagdir = f"table1_train_gpu_seed{seed}"
            b, s = bs.rsplit("_", 1)
            o = f"{J}/J3/{tagdir}/{b}_{s}"
            out.append(dict(id=f"{tagdir}/{b}_{s}", group="J3", out=o, done=o + f"/{b}/results.json", orig=r["original"],
                            env=dict(CUBLAS_WORKSPACE_CONFIG=":4096:8"),
                            cmd=[PY, "-B", "scripts/train_seeded.py", "--device", "cuda", "--seed", seed, "--benchmark", b,
                                 "--split", s, "--output", o]))
    out.sort(key=lambda x: "groot_robocasa" not in x["id"])
    return out


def j6():
    out = []
    for r in INV:
        if r["group"] == "J6" and bad(r):
            kind, b, f, m, s = r["job"].split("/")
            o = f"{J}/J6/{kind}/{b}/{f}/{m}/{s}"
            out.append(dict(id=r["job"], group="J6", out=o, done=o + "/result.json", orig=r["original"],
                            cmd=[PY, "-B", "scripts/rl_train.py", "--benchmark", b, "--fold", f, "--model", m,
                                 "--seed", s[4:], "--device", "cuda:0", "--out", f"{J}/J6/{kind}"]))
    out.sort(key=lambda x: "groot_robocasa" not in x["id"])
    return out


GEN = dict(J1=j1, J2=j2, J3=j3, J4=j4, J4train=j4_train, J5=j5, J6=j6)
for g in sys.argv[1:]:
    jobs = GEN[g]()
    d = RUN / "logs/gpu0_rerun" / g
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "jobs.jsonl", "w") as f:
        for j in jobs:
            f.write(json.dumps(j) + "\n")
    print(g, len(jobs), "jobs ->", d / "jobs.jsonl")
