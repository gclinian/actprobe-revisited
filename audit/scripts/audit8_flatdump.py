"""[exp-Audit8] flat dump of a JSON file: one line per leaf, path<TAB>value. Read-only."""
import os
for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json, sys
def walk(x, p, out):
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, f"{p}/{k}", out)
    elif isinstance(x, list) and len(x) <= 40 and all(not isinstance(e, (dict, list)) for e in x):
        out.write(f"{p}\t{json.dumps(x)}\n")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, f"{p}[{i}]", out)
    else:
        out.write(f"{p}\t{x}\n")
src, dst = sys.argv[1], sys.argv[2]
with open(dst, "w") as out:
    walk(json.load(open(src)), "", out)
