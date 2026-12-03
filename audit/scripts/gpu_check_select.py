"""[exp-P5] GPU-0 fault check, part B: choose the campaign-6 keys to re-run on GPU 1 (CPU, deterministic).

  python scripts/gpu_check_select.py <out_dir>        -> <out_dir>/selection.csv, <out_dir>/keys.txt

Pool = finished (error-free) campaign-6 episodes (data/pi05_nominal/campaign6, last record per key).
  (i)   every episode that FAILED on GPU 0
  (ii)  GPU-0 successes: per task as many as GPU-0 failures of that task (same task proportions), drawn at random
        (numpy default_rng(20261119), per task), half from episodes started before 10:24 and half from 10:24 on; if a
        period has too few, the rest comes from the other period (if both run out, fewer are taken and it is counted)
  (iii) every episode that failed on GPU 1, and GPU-1 successes drawn the same way (control)
Keys are ordered by (task_id, seed, init) for the subset plan.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
C6 = RUN / "data/pi05_nominal/campaign6"
T_FAULT = time.mktime(time.strptime("2026-11-19 10:24:00", "%Y-%m-%d %H:%M:%S"))
SEED = 20261119


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    last = {}
    for l in open(C6 / "episodes.jsonl"):
        r = json.loads(l)
        last[r["key"]] = r
    ok = [r for r in last.values() if not r.get("error")]
    df = pd.DataFrame([dict(key=r["key"], task_id=r["task_id"], seed=r["seed"], init=r["init"], gpu=str(r["gpu"]),
                            worker=r["worker"], t_start=r["t_start"], after=bool(r["t_start"] >= T_FAULT),
                            success=bool(r["success"]), T=r["T"]) for r in ok])
    rng = np.random.default_rng(SEED)
    sel, short = [], []
    for gpu in ["0", "1"]:
        d = df[df.gpu == gpu]
        F = d[~d.success]
        for r in F.itertuples():
            sel.append(dict(r._asdict(), role="failure"))
        for t, nf in F.task_id.value_counts().sort_index().items():
            S = d[(d.success) & (d.task_id == t)]
            want = int(nf)
            nb, na = want - want // 2, want // 2       # half before / half after (odd: one more before)
            pre, post = S[~S.after], S[S.after]
            nb2, na2 = min(nb, len(pre)), min(na, len(post))
            rest = want - nb2 - na2                    # fill from the other period
            if rest:
                extra_b = min(rest, len(pre) - nb2)
                nb2 += extra_b
                na2 += min(rest - extra_b, len(post) - na2)
            if nb2 + na2 < want:
                short.append(dict(gpu=gpu, task_id=int(t), wanted=want, got=nb2 + na2))
            for part, n in ((pre, nb2), (post, na2)):
                if n:
                    idx = rng.choice(len(part), size=n, replace=False)
                    for r in part.iloc[np.sort(idx)].itertuples():
                        sel.append(dict(r._asdict(), role="success_sample"))
    S = pd.DataFrame(sel).drop(columns=["Index"]).sort_values(["task_id", "seed", "init"])
    assert S.key.is_unique
    S.to_csv(out / "selection.csv", index=False)
    (out / "keys.txt").write_text("".join(k + "\n" for k in S.key))
    info = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), pool_episodes=len(df), selected=len(S), seed=SEED,
                by=S.groupby(["gpu", "role", "after"]).size().rename("n").reset_index().to_dict("records"),
                shortfalls=short, pool_by_gpu={g: dict(n=int((df.gpu == g).sum()), failures=int(((df.gpu == g) & ~df.success).sum()))
                                               for g in ["0", "1"]})
    (out / "selection_info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps(info, indent=1, default=str))


if __name__ == "__main__":
    main()
