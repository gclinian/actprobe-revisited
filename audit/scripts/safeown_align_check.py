"""Alignment check of env records vs sequentially assigned policy records, using the policy-record camera images
(step_N_observation_image.jpg, independent of the pickles): at every assigned episode boundary s (first call of an
episode) the image change |img[s]-img[s-1]| must be much larger than the neighbouring within-episode changes
|img[s-1]-img[s-2]| and |img[s+1]-img[s]|. A shift of the assignment by j calls would move the jump to s+-j.
Usage: python -I -B safeown_align_check.py <zip> <reduced_dir> <out_json>"""
import json, os, sys, zipfile
import numpy as np, cv2

zp, d, out = sys.argv[1], sys.argv[2], sys.argv[3]
z = zipfile.ZipFile(zp)
meta = [json.loads(l) for l in open(os.path.join(d, "meta.jsonl"))]
def img(s):
    b = np.frombuffer(z.read(f"pi0fast-libero_10/policy_records/step_{s}_observation_image.jpg"), np.uint8)
    return cv2.imdecode(b, cv2.IMREAD_GRAYSCALE).astype(np.float32)
rows = []
for m in meta[1:]:
    s = int(m["policy_record_first"].split("_")[1])
    a, b, c, e = img(s - 2), img(s - 1), img(s), img(s + 1)
    rows.append((np.abs(b - a).mean(), np.abs(c - b).mean(), np.abs(e - c).mean()))
r = np.array(rows)
ratio = r[:, 1] / np.maximum(r[:, 0], r[:, 2])
res = {"n_boundaries": len(r), "boundary_diff_min_median": [float(r[:, 1].min()), float(np.median(r[:, 1]))],
       "within_diff_max_median": [float(r[:, [0, 2]].max()), float(np.median(r[:, [0, 2]]))],
       "ratio_boundary_over_neighbours_min_median": [float(ratio.min()), float(np.median(ratio))],
       "n_boundaries_where_boundary_diff_is_largest_of_3": int((ratio > 1).sum()),
       "ratio_boundary_over_next_within_min_median": [float((r[:, 1] / r[:, 2]).min()), float(np.median(r[:, 1] / r[:, 2]))],
       "n_boundaries_with_boundary_diff_gt_2x_next": int((r[:, 1] > 2 * r[:, 2]).sum()),
       "note": "previous-episode tail often moves fast (failures thrash), so the diff before s can be as large; the next-call diff is the sharp test"}
json.dump(res, open(out, "w"), indent=1); print(res)
