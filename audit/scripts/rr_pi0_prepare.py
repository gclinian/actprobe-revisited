"""[exp-G0P] R6 preparation (CPU only): key lists and subset plans for the GPU-1 re-runs of every pi0 episode that ran
on GPU 0. Nothing is run on a GPU.

  python scripts/rr_pi0_prepare.py      (rollout env; CUDA_VISIBLE_DEVICES="")

Targets (data/pi0_nominal/<name>_gpu1, preset 'subset' of the source = same key, noise seed, reset seed, reset index,
recording mode and, for the diagnosis batches, the same one changed factor; keys in the source plan order):
  campaign3b_gpu1        <- campaign3b: the 1,073 keys whose last record has gpu 0 + the key whose campaign-3b record
                            is an error (it was re-run on GPU 0 in campaign3b_rerun_b1)  = 1,074 keys
  _diag_fp32_gpu1        <- _diag_fp32: its 51 finished keys (the batch was stopped at 51 of 100)
  _diag_replan10_gpu1    <- _diag_replan10: 100 keys
  _diag_replan50_gpu1    <- _diag_replan50: 100 keys
  _validate_gpu1         <- _validate: 20 keys (six-row 'full' recording)
  _validate_rerun_gpu1   <- _validate: the 2 keys of _validate_rerun (determinism re-run)
Writes <target>/keys.txt and the plan (plan.jsonl, units.jsonl, meta.json) and results/gpu0_rerun/pi0_rerun_plan.json.
"""
import json
import subprocess
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
P0 = RUN / "data/pi0_nominal"


def last(camp):
    out = {}
    for l in open(camp / "episodes.jsonl"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        out[r["key"]] = r
    return out


def plan_order(camp):
    return [json.loads(l)["key"] for l in open(camp / "plan.jsonl") if l.strip()]


def main():
    jobs = []
    L3 = last(P0 / "campaign3b")
    rb = last(P0 / "campaign3b_rerun_b1")
    k3 = [k for k in plan_order(P0 / "campaign3b") if str(L3[k].get("gpu")) == "0" or (L3[k].get("error") and k in rb)]
    jobs.append(("campaign3b_gpu1", "campaign3b", k3, dict(gpu0_records=sum(str(r.get("gpu")) == "0" for r in L3.values()),
                                                         error_key_rerun_on_gpu0=list(rb))))
    for d in ["_diag_fp32", "_diag_replan10", "_diag_replan50"]:
        Ld = last(P0 / d)
        ks = [k for k in plan_order(P0 / d) if k in Ld and not Ld[k].get("error")]
        assert all(str(Ld[k].get("gpu")) == "0" for k in ks)
        jobs.append((d + "_gpu1", d, ks, {}))
    Lv = last(P0 / "_validate")
    jobs.append(("_validate_gpu1", "_validate", [k for k in plan_order(P0 / "_validate") if k in Lv], {}))
    jobs.append(("_validate_rerun_gpu1", "_validate", plan_order(P0 / "_validate_rerun"), {}))
    info = []
    for tgt, src, keys, extra in jobs:
        T = P0 / tgt
        T.mkdir(parents=True, exist_ok=True)
        (T / "keys.txt").write_text("".join(k + "\n" for k in keys))
        r = subprocess.run([sys.executable, "-m", "aprollout.rollout_pi0", "plan", "--campaign", str(T), "--preset", "subset",
                            "--src", str(P0 / src), "--keys-file", str(T / "keys.txt")], capture_output=True, text=True)
        msg = [l for l in (r.stdout + r.stderr).splitlines() if "plan" in l and "WARNING" not in l]
        assert r.returncode == 0, r.stderr[-2000:]
        m = json.load(open(T / "meta.json"))
        ms = json.load(open(P0 / src / "meta.json"))
        same = {k: m.get(k) == ms.get(k) for k in ["policy", "replan", "n_samples", "row_layout", "mode", "max_steps", "camera", "diag", "dtype"]}
        info.append(dict(target=tgt, source=src, keys=len(keys), plan_msg=msg[-1] if msg else "", settings_equal=same, **extra))
        print(tgt, len(keys), same, msg[-1] if msg else "")
    (RUN / "results/gpu0_rerun").mkdir(parents=True, exist_ok=True)
    (RUN / "results/gpu0_rerun/pi0_rerun_plan.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
