"""Second pass over the (untrusted) zip: exact float32 token-mean of pre_logits and encoded per policy call
(alternative to SAFE's bf16-accumulated mean; sensitivity check). Same natsort / sequential assignment as
safeown_reduce_pi0fast.py; checks that per-rollout call counts match meta.jsonl.
Usage: python -I -B safeown_reduce_meanf32.py <zip> <reduced_dir>"""
import json, os, sys, zipfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeown_unpickle import restricted_load, bf16_bits_to_f32
from safeown_reduce_pi0fast import natsorted_direct

zp, d = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(zp)
names = [i.filename for i in z.infolist() if not i.is_dir()]
root = "pi0fast-libero_10/"
pol = natsorted_direct(names, root + "policy_records/", lambda b: b.endswith("meta.pkl"))
meta = [json.loads(l) for l in open(os.path.join(d, "meta.jsonl"))]
os.makedirs(os.path.join(d, "rollouts_meanf32"), exist_ok=True)
k = 0
for m in meta:
    pl, en = [], []
    assert os.path.basename(pol[k]) == m["policy_record_first"]
    for c in range(m["n_calls"]):
        pr = restricted_load(z.read(pol[k])); k += 1
        pl.append(bf16_bits_to_f32(pr["pre_logits"].u16).mean(0, dtype=np.float64).astype(np.float32))
        en.append(bf16_bits_to_f32(pr["encoded"].u16).mean(0, dtype=np.float64).astype(np.float32))
    assert os.path.basename(pol[k - 1]) == m["policy_record_last"]
    np.savez(os.path.join(d, "rollouts_meanf32", f"r{m['idx']:04d}.npz"),
             feat_pre_logits_meanf32=np.stack(pl).astype(np.float16), feat_encoded_meanf32=np.stack(en).astype(np.float32))
    if m["idx"] % 50 == 0:
        print(m["idx"], k, flush=True)
assert k == len(pol)
print("done", k)
