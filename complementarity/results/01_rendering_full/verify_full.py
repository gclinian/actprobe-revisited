"""Verify the full render (W2b) and feature extraction (W4). Writes to $COMP_WORK/out/01_rendering_full/."""
import json, os, random, zipfile, time
from collections import Counter
from pathlib import Path
import numpy as np
from comp.render import l10_episodes

W = Path(os.environ["COMP_WORK"])
FR, FE = W / "frames", W / "feats/dinov3_vitb16"
OUT = W / "out/01_rendering_full"; OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()
eps = l10_episodes()
exp = {e["stem"]: e for e in eps}

def npy_shape(zf, name):
    with zf.open(name + ".npy") as f:
        v = np.lib.format.read_magic(f)
        shape, fo, dt = np.lib.format._read_array_header(f, v)
    return shape, str(dt)

frame_stems = {p.name[:-4] for p in FR.glob("*.npz")}
feat_stems = {p.name[:-4] for p in FE.glob("*.npz")}
man = {}
for line in open(FR / "manifest.jsonl"):
    line = line.strip()
    if line:
        r = json.loads(line); man[r["stem"]] = r

rows, bad = [], []
for s, e in exp.items():
    n_exp = min(e["n_calls"], 25)
    row = dict(stem=s, task_id=e["task_id"], success=e["success"], n_calls=e["n_calls"], n_expected=n_exp)
    p = FR / f"{s}.npz"
    if not p.exists():
        row["frames_ok"] = False; rows.append(row); bad.append((s, "no frame file")); continue
    with zipfile.ZipFile(p) as zf:
        sa, da = npy_shape(zf, "agent"); sw, dw = npy_shape(zf, "wrist")
    with np.load(p) as z:
        ci, ct, key = z["call_idx"], z["call_t"], str(z["key"])
    ok = (sa == (n_exp, 256, 256, 3) and sw == sa and da == "uint8" and dw == "uint8" and key == e["key"]
          and np.array_equal(ci, np.arange(n_exp)) and len(ct) == n_exp and bool(np.all(np.diff(ct) > 0)))
    row.update(n_frames=sa[0], frames_ok=bool(ok))
    m = man.get(s, {})
    row.update(pos_err_max=m.get("pos_err_max"), settle_err=m.get("settle_err"), n_anchored=m.get("n_anchored"),
               track_qpos_err_max=m.get("track_qpos_err_max"))
    fp = FE / f"{s}.npz"
    if fp.exists():
        with np.load(fp) as f:
            fok = all(f[k].shape == (n_exp, 768) and f[k].dtype == np.float16
                      for k in ("agent_cls", "agent_pm", "wrist_cls", "wrist_pm"))
            fok = fok and np.array_equal(f["call_idx"], ci) and np.array_equal(f["call_t"], ct) and str(f["key"]) == key
            arrs = [f[k].astype(np.float32) for k in ("agent_cls", "agent_pm", "wrist_cls", "wrist_pm")]
        row.update(feats_ok=bool(fok), feat_nonfinite=int(sum((~np.isfinite(a)).sum() for a in arrs)),
                   feat_max_abs=float(max(np.abs(a).max() for a in arrs)))
    else:
        row["feats_ok"] = False
    if not ok: bad.append((s, "frames shape/keys"))
    if not row["feats_ok"]: bad.append((s, "feats"))
    rows.append(row)

import pandas as pd
df = pd.DataFrame(rows)
df.to_csv(OUT / "per_episode_check.csv", index=False)
rng = random.Random(20261216)
sample = rng.sample(sorted(feat_stems & set(exp)), 300)
ds = df.set_index("stem").loc[sample]
F16 = 65504.0
per_task = df.groupby("task_id").agg(n_episodes=("stem", "size"), n_success=("success", "sum"),
                                       n_frames_total=("n_frames", "sum"),
                                       n_short=("n_expected", lambda x: int((x < 25).sum()))).reset_index()
per_task.to_csv(OUT / "counts_per_task.csv", index=False)
summary = dict(
    n_expected_episodes=len(exp), n_frame_files=len(frame_stems), frame_files_not_in_set=len(frame_stems - set(exp)),
    n_manifest_lines=sum(1 for _ in open(FR / "manifest.jsonl")), n_manifest_unique=len(man),
    errors_jsonl_exists=(FR / "errors.jsonl").exists(),
    n_frames_ok=int(df["frames_ok"].sum()),
    n_frames_total=int(df["n_frames"].sum()), n_expected_frames_total=int(df["n_expected"].sum()),
    n_episodes_short=int((df["n_expected"] < 25).sum()),
    n_feat_files=len(feat_stems), feat_files_not_in_frames=len(feat_stems - frame_stems),
    frames_without_feat=len(frame_stems - feat_stems), n_feats_ok=int(df["feats_ok"].sum()),
    overflow_jsonl_exists=(FE / "overflow.jsonl").exists(),
    all_nonfinite=int(df["feat_nonfinite"].sum()), all_max_abs=float(df["feat_max_abs"].max()),
    sample300_seed=20261216, sample300_nonfinite=int(ds["feat_nonfinite"].sum()),
    sample300_max_abs=float(ds["feat_max_abs"].max()), sample300_overflow=bool(ds["feat_max_abs"].max() > F16),
    manifest_pos_err_max=float(df["pos_err_max"].max()), manifest_settle_err_max=float(df["settle_err"].max()),
    manifest_n_anchored_total=int(df["n_anchored"].sum()),
    manifest_track_qpos_err_max=float(df["track_qpos_err_max"].max()),
    frames_complete=(FR / "COMPLETE").read_text().strip(), feats_complete=(FE / "COMPLETE").read_text().strip(),
    n_problems=len(bad), problems=bad[:20], check_seconds=round(time.time() - t0, 1))
json.dump(summary, open(OUT / "verify_summary.json", "w"), indent=1)
print(json.dumps(summary, indent=1)); print(per_task.to_string())
