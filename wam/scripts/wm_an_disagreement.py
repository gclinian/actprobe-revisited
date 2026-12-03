"""[exp-an] Table 6: how much consecutive chunks disagree, on a scale comparable across policies.

Usage: python scripts/wm_an_disagreement.py <tag-or-stem> [...]     (stems c3A, c3B, smS, lwL resolve to <stem>_env7)
Out:   results/an/<stem or tag>/disagreement.csv (one row per space x measure x outcome [x pair type])

Per call k >= 1 of the detector stream (chunks read from the rollout files; the episodes are those of the feature
set), with s = env steps between the two compared calls (the detector stride) and H the chunk length:
  r_full  = sqrt(TCE_k) / ACM_k, TCE_k = mean over the whole overlap of (prev[s:] - cur[:H-s])^2 (= official
            chunk_mse), ACM_k = sqrt(mean(cur[:s]^2)) (= official action_norm): RMS overlap difference over RMS
            executed action;
  r_ov8   = the same with the overlap restricted to its first 8 positions (prev[s:s+8] vs cur[0:8]), ACM unchanged;
both in env7 (all 7 env-space dimensions) and env6 (gripper dropped). Per episode the median over its calls, then
the median (and IQR) over episodes, separately for successes and failures (descriptive; failures with < 15 episodes
are marked). Released pi0: only the released per-call features exist, so r_full env7 is computed from them
(sqrt(chunk_mse) / action_norm) and everything needing the chunks is "not available".
Cosmos3 arm A (monitoring stream, stride 8, 16 executed steps): additionally split by the pair type of call k:
  exec->mon : call k is a monitoring query, call k-1 the executed chunk issued 8 steps earlier;
  mon->exec : call k is a newly executed chunk, call k-1 the monitoring query issued 8 steps earlier.
In both cases prev[8:16] and cur[0:8] are predictions for the same env steps 8k .. 8k+7 (call k is issued at env step
8k, asserted), i.e. the two chunks always overlap in time; they differ in which of the two is (being) executed.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wm_an import common as C  # noqa: E402
from wm_an import sources  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def resolve(tag):
    if (C.feature_dir(tag) / "meta.json").exists():
        return tag, tag
    if (C.feature_dir(f"{tag}_env7") / "meta.json").exists():
        return f"{tag}_env7", tag
    return None, tag


def rows_of(tag):
    out = []
    for p in sorted((C.feature_dir(tag) / "metrics_logs").glob("task_*.jsonl")):
        out += C.read_jsonl(p)
    return out


def ratios(ch, s, executed=None):
    """Per call k >= 1: r_full and r_ov8 in env7 and env6. ch (K, H, 7) float32 env-space chunks."""
    K, H, _ = ch.shape
    out = []
    for k in range(1, K):
        prev, cur = ch[k - 1].astype(np.float64), ch[k].astype(np.float64)
        r = dict(k=k, pair=None if executed is None else
                 ("exec->mon" if executed[k - 1] and not executed[k] else
                  "mon->exec" if (not executed[k - 1]) and executed[k] else "exec->exec"))
        for sp, dims in [("env7", slice(0, 7)), ("env6", slice(0, 6))]:
            acm = np.sqrt(np.mean(cur[:s, dims] ** 2))
            if H > s and acm > 0:
                tce = np.mean((prev[s:, dims] - cur[:H - s, dims]) ** 2)
                n8 = min(8, H - s)
                tce8 = np.mean((prev[s:s + n8, dims] - cur[:n8, dims]) ** 2)
                r[f"r_full_{sp}"], r[f"r_ov8_{sp}"] = np.sqrt(tce) / acm, np.sqrt(tce8) / acm
            else:
                r[f"r_full_{sp}"] = r[f"r_ov8_{sp}"] = np.nan
        out.append(r)
    return out


def load_chunks(tag, rec, meta):
    """(K, H, 7) env-space chunks of the episode, call_executed, or None when the source ships no chunks."""
    org = str(meta.get("origin", ""))
    if tag.startswith("pi0_released"):
        return None, None
    if tag in sources.LW_TAGS:     # earlier-run sets (smolvla_lw*, pi05_lw*, pi05_full*): per-record source dir
        base = sources.LW_TAGS[tag][0]
        if "_lwrec" not in globals():
            globals()["_lwrec"] = {}
        if base not in _lwrec:
            _lwrec[base] = {r["key"]: r for r in sources.lw_records(base)[0]}
        r = _lwrec[base][rec["key"]]
        with np.load(Path(r["_valid_dir"]) / r["file"], allow_pickle=False) as z:
            return np.asarray(z["chunks_env"][:, 0], np.float32), None
    src = Path(rec["source"])
    src = src if src.is_absolute() else C.RUN / src
    with np.load(sources.npz_path(src, rec["key"]), allow_pickle=False) as z:
        ex = np.asarray(z["call_executed"], bool) if "call_executed" in z.files else None
        ct = np.asarray(z["call_t"])
        assert np.array_equal(ct, np.arange(len(ct)) * int(meta["s"])), rec["key"]
        return np.asarray(z["chunk_env"], np.float32), ex
    del org


def summarise(df, by):
    out = []
    for keys, d in df.groupby(by, dropna=False):
        e = d.groupby(["key", "success"])[[c for c in d.columns if c.startswith("r_")]].median().reset_index()
        for outcome, eo in [("success", e[e.success]), ("failure", e[~e.success])]:
            for c in [c for c in e.columns if c.startswith("r_")]:
                v = eo[c].dropna().to_numpy()
                meas, sp = c.rsplit("_", 1)
                out.append(dict(zip(by, keys if isinstance(keys, tuple) else (keys,)), outcome=outcome,
                                measure=meas, space=sp, n_episodes=len(v),
                                median=float(np.median(v)) if len(v) else np.nan,
                                q25=float(np.percentile(v, 25)) if len(v) else np.nan,
                                q75=float(np.percentile(v, 75)) if len(v) else np.nan,
                                few=bool(outcome == "failure" and len(v) < C.MIN_FAIL_METRICS)))
    return out


def one(arg):
    tag, stem = resolve(arg)
    if tag is None:
        print(f"{arg}: no feature set (no data yet)")
        return None
    meta = C.load_feature_meta(tag)
    s, H = int(meta["s"]), int(meta["H"])
    calls = []
    avail = True
    for rec in rows_of(tag):
        ch, ex = load_chunks(tag, rec, meta)
        if ch is None:
            avail = False
            for st in rec["steps"][1:]:
                calls.append(dict(key=rec["key"], success=bool(rec["success"]), k=st["t"], pair=None,
                                  r_full_env7=np.sqrt(st["chunk_mse"]) / st["action_norm"] if st["action_norm"] > 0
                                  else np.nan))
            continue
        for r in ratios(ch, s, ex):
            calls.append(dict(r, key=rec["key"], success=bool(rec["success"])))
    D = pd.DataFrame(calls)
    rows = [dict(r, pair="all") for r in summarise(D.drop(columns=["pair"]).assign(_g="all"), ["_g"])]
    if D["pair"].notna().any() and int(meta.get("monitor_stride", 0) or 0) > 0:
        rows += summarise(D, ["pair"])
    R = pd.DataFrame(rows).drop(columns=["_g"], errors="ignore")
    R.insert(0, "tag", tag)
    R["s_steps_apart"] = s
    R["H"] = H
    R["overlap"] = H - s
    R["chunks_available"] = avail
    R["status"] = C.status_label(meta)
    out = C.RES / stem
    out.mkdir(parents=True, exist_ok=True)
    R.to_csv(out / "disagreement.csv", index=False, float_format="%.6g")
    print(R[R.pair == "all"][["tag", "outcome", "measure", "space", "n_episodes", "median"]].to_string(index=False))
    if (R.pair != "all").any():
        print(R[R.pair != "all"][["pair", "outcome", "measure", "space", "n_episodes", "median"]].to_string(index=False))
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    a = ap.parse_args()
    for t in a.tags:
        one(t)


if __name__ == "__main__":
    main()
