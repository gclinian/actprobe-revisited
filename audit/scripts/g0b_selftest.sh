#!/usr/bin/env bash
ACTPROBE_AUDIT_ROOT="${ACTPROBE_AUDIT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"  # [release] run root; default = the audit/ directory of this checkout
# [exp-G0B] Self-test of the valid-input switch: builds a dry overlay and checks that the GPU-0 assertion FIRES (exit 86)
# on the original campaigns / GPU-0 jobs / snapshot / stale results / writes outside the output root, and stays quiet on
# the valid sets. CPU only. Usage: bash scripts/g0b_selftest.sh [overlay_dir]   (default scratch/g0b/out/selftest)
set -uo pipefail
RUN=${ACTPROBE_AUDIT_ROOT}
cd "$RUN"
export CUDA_VISIBLE_DEVICES=""
source env.sh >/dev/null
OUT=${1:-$RUN/scratch/g0b/out/selftest}
python scripts/g0b_valid.py overlay "$OUT/root" --mode dry --stage selftest >/dev/null || exit 1
R=$OUT/root
source "$R/env.sh" >/dev/null           # AP_VALID=1, hook on PYTHONPATH, RUN_DIR=$R
pass=0; fail=0
t() {   # expect(0|86) description python-code ; 86 = the assertion must fire (violation message, nonzero exit)
  local exp=$1 desc=$2 code=$3
  (cd "$R" && setsid -w nice -n 15 python -c "$code") > "$OUT/t.out" 2>&1
  local rc=$?
  local why; why=$(grep -o 'G0B-VALIDITY-VIOLATION \[[^]]*' "$OUT/t.out" | head -1 | sed 's/G0B-VALIDITY-VIOLATION //')
  local got=0; { [ -n "$why" ] && [ "$rc" != 0 ]; } && got=86
  { [ "$got" = 0 ] && [ "$rc" != 0 ]; } && got=$rc
  if [ "$got" = "$exp" ]; then pass=$((pass+1)); echo "ok    rc=$rc  $desc ${why:+-> $why]}";
  else fail=$((fail+1)); echo "FAIL  rc=$rc (expected $exp)  $desc"; tail -3 "$OUT/t.out"; fi
}
G0NPZ=$(head -1 scratch/g0b/index/gpu0_episode_files.txt)
G0RUN=$(python - <<'EOF'
import csv
for r in csv.DictReader(open("results/gpu0_rerun/inventory_jobs.csv")):
    if r["group"] == "J2" and r["device"] == "GPU0":
        print(r["original"]); break
EOF
)
G1RUN=$(find -L results/gpu0_rerun/valid/J2/runs -name scores.npz 2>/dev/null | head -1)
echo "== reading through the overlay (switch ON)"
t 0  "valid campaign 1 records (overlay data/smolvla_nominal/campaign1 = campaign1_valid)" \
     "import sys; sys.path.insert(0,'src'); from apdata import common as C; ok,bad=C.read_records(C.CAMPAIGN); print(C.CAMPAIGN, len(ok)); assert 'campaign1' in str(C.CAMPAIGN) and len(ok)>0"
t 0  "a valid campaign-1 episode npz (symlink in campaign1_valid)" \
     "import json,numpy as np; r=json.loads(open('data/smolvla_nominal/campaign1/episodes.jsonl').readline()); z=np.load('data/smolvla_nominal/campaign1/'+r['file']); print(r['gpu'], len(z.files))"
t 86 "ORIGINAL campaign 1 episodes.jsonl (has 1,900 gpu-0 records) via apdata.common.read_records" \
     "import sys; sys.path.insert(0,'src'); from apdata import common as C; C.read_records('$RUN/data/smolvla_nominal/campaign1')"
t 86 "ORIGINAL campaign 2 episodes.jsonl via rep_common.load_json_lines" \
     "import sys; sys.path.insert(0,'scripts'); import rep_common as RC; RC.load_json_lines(__import__('pathlib').Path('$RUN/data/smolvla_nominal/campaign2/episodes.jsonl'))"
t 86 "ORIGINAL campaign 4 episodes.jsonl via pandas.read_json" \
     "import pandas as pd; pd.read_json('$RUN/data/smolvla_nominal/campaign4/episodes.jsonl', lines=True)"
t 86 "ORIGINAL pi05 campaign 6 / pi0 campaign 3b episodes.jsonl" \
     "open('$RUN/data/pi05_nominal/campaign6/episodes.jsonl').read(); open('$RUN/data/pi0_nominal/campaign3b/episodes.jsonl').read()"
t 86 "a GPU-0 episode npz opened directly (np.load)" "import numpy as np; np.load('$G0NPZ')"
t 86 "a GPU-0 episode npz inside a loader that swallows exceptions (try/except Exception)" \
     "import numpy as np
try:
    np.load('$G0NPZ')
except Exception:
    pass
print('swallowed')"
t 86 "GPU-0 training run of J2 read from the ORIGINAL tree ($G0RUN)" "import numpy as np; np.load('$RUN/$G0RUN/scores.npz')"
t 0  "a valid-tree training run (via overlay results/audit_CV/runs)" "import numpy as np; p='${G1RUN#results/gpu0_rerun/valid/J2/}'; z=np.load('results/audit_CV/'+p); print(p, len(z.files))"
t 86 "own-rollout probe run (J7, retrained in full) results/own/audit/runs" \
     "import glob; f=(sorted(glob.glob('$RUN/results/gpu0_rerun/g0b_superseded/*/own/audit/runs/all40/seen_0/*/seed*/result.json')) or sorted(glob.glob('$RUN/results/own/audit/runs/all40/seen_0/*/seed*/result.json')))[0]; open(f).read()"
t 86 "experiment-B embedding (J4, device unknown)" "open('$RUN/results/expB/instr_emb.pkl','rb').read(10)"
t 86 "snapshot results_before_gpu0_rerun" "open('$RUN/results_before_gpu0_rerun/rep/summary.md').read()"
t 86 "stale (GPU-0-derived) real results/rep_decomp/summary.md (not rebuilt yet)" "open('$RUN/results/rep_decomp/summary.md').read()"
t 86 "stale derived file of a released-data tree: real results/audit_CV/metrics_summary.csv" \
     "open('$RUN/results/audit_CV/metrics_summary.csv').read()"
t 0  "unaffected result (results/safe_own via overlay)" "import os; f=[x for x in os.listdir('results/safe_own') if x.endswith('.md')][0]; open('results/safe_own/'+f).read()"
t 86 "write into the real data/ tree" "open('$RUN/data/smolvla_nominal/campaign1_valid/x.txt','w')"
t 86 "write into an unaffected result directory" "open('results/safe_own/x.txt','w')"
t 86 "write into the real results/rep (not an output of a dry run)" "open('$RUN/results/rep/x.txt','w')"
t 0  "write into the overlay output (results/rep)" "open('results/rep/selftest.txt','w').write('x')"
t 86 "forked worker (multiprocessing fork pool) reading the original campaign 1" \
     "import multiprocessing as mp
def f(_): return sum(1 for _ in open('$RUN/data/smolvla_nominal/campaign1/episodes.jsonl'))
with mp.get_context('fork').Pool(1) as p: print(p.map(f,[0]))"
t 86 "new interpreter started by subprocess (inherits the switch) reading the original campaign 2" \
     "import subprocess,sys; r=subprocess.run([sys.executable,'-c',\"open('$RUN/data/smolvla_nominal/campaign2/episodes.jsonl').read()\"]); sys.exit(r.returncode)"
echo "== switch OFF (plain env.sh, real paths): default behaviour unchanged"
( cd "$RUN" && source "$RUN/env.sh" >/dev/null && unset AP_VALID && env -u PYTHONPATH python -c "
import sys; sys.path.insert(0,'src'); from apdata import common as C; ok,bad=C.read_records(C.CAMPAIGN); print('switch off:', C.CAMPAIGN, len(ok), 'records'); assert str(C.CAMPAIGN).endswith('campaign1')" ) && pass=$((pass+1)) || fail=$((fail+1))
rm -f "$R/results/rep/selftest.txt"
echo "selftest: $pass passed, $fail failed (violations logged in $R/G0B_VIOLATIONS.txt)"
[ "$fail" = 0 ]
