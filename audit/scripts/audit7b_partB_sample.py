"""[exp-Audit7b] Part B, step 2: numbers in the own-rollout parts of paper/A/draft.md that are NOT covered by a row of
the patch list; random sample of 30 (seed 20261121). Prints the candidate pool and the sample; the sampled numbers are
then checked against the rebuilt files in scripts/audit7b_partB_sample_check.py.

Scope (current draft lines): abstract own-rollout sentences (50-51, 57-61), contributions 7-8 (120-132), Sections
7.1-7.3 (591-755), own-rollout block of 8.1 (862-901).
A number token counts as covered when it appears in the 'new' value, the derived value or the expected draft text of
a patch-list row mapped to the same draft line (+-1) by scripts/audit7b_partB.py (scratch/audit7b/partB_rows_patch.csv).
Excluded from the pool (not results): section / table / figure / paper numbers, arXiv ids, design constants of the
data set and protocol (chunk length 50, re-planning every 10, 40 tasks, 50 initial states, 2 / 4 / 5 / 6 seeds,
2,880 dimensions, 25 % window, nominal alpha / budgets), the published reference values of SmolVLA's authors
(90 / 96 / 92 / 71 / 87.3, 80.3 / 82.8, ten trials), and numbers inside `[pending re-run: ...]` markers or in
sentences the patch list declares pending.
"""
import random
import re
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parents[1]
D = (RUN / "paper/A/draft.md").read_text().splitlines()
P = pd.read_csv(RUN / "scratch/audit7b/partB_rows_patch.csv")
SCOPE = list(range(50, 52)) + list(range(57, 62)) + list(range(120, 133)) + list(range(591, 756)) + list(range(862, 902))
NUM = re.compile(r"(?<![\w.\-])[−+]?\d[\d,]*(?:\.\d+)?|(?<![\w.\-])-\d[\d,]*(?:\.\d+)?")


def norm(t):
    return t.replace("−", "-").replace(",", "").lstrip("+")


PENDING_LINES = {609, 610, 611, 612, 632, 715, 716, 752, 753, 754}
cover = {}
for _, r in P.iterrows():
    if pd.isna(r.dl):
        continue
    toks = set()
    for col in ("pnew", "dnew"):
        if isinstance(r[col], str):
            toks |= {norm(x).lstrip("-") for x in NUM.findall(r[col])}
    for k in ((0,) if str(r.text).startswith("\\|") or "…" in str(r.text) else (-1, 0, 1)):
        cover.setdefault(int(r.dl) + k, set()).update(toks)

STOP_CTX = re.compile(r"(Level|Sections? [\d.]+–|Section|Sections|Table|Tables|Fig\.|Figure|Paper [AB],? Section|its Section|item|items|Table 2|Table 13)\s*$")
CONST = {"2880", "90", "96", "92", "71", "87.3", "80.3", "82.8", "2506.01844", "2506.09937", "2606.08508"}
DESIGN = re.compile(r"^\s*(tasks|initial states|noise seeds|policy calls\)|steps, re-planned|% of the suite|% of the task|trials|"
                    r"-dimensional|seeds\)|% budget|% target|budget|executed actions|for one and ten)")
pool = []
for ln in SCOPE:
    line = D[ln - 1]
    clean = re.sub(r"\[pending re-run:[^\]]*\]", "", line)
    clean = re.sub(r"`[^`]*`", "", clean)
    clean = re.sub(r"^\s*\d+\. ", "", clean)
    if clean.startswith("#"):
        continue
    if ln in PENDING_LINES:
        clean = ""  # sentences whose numbers the patch list declares pending (S-D, S-C3, S-F)
    for m in NUM.finditer(clean):
        t = m.group(0)
        n = norm(t).lstrip("-")
        pre = clean[:m.start()]
        post = clean[m.end():]
        if STOP_CTX.search(pre) or n in CONST or DESIGN.match(post) or re.search(r"(α|alpha|nominal)\s*=?\s*$", pre):
            continue
        # not results: section sign, 'x 100' scaling, budgets 'at 5 %', 're-planned every 10', suite name 'Goal / 10',
        # 'seed 0' (a seed index)
        if re.search(r"(§|× |every |Goal / |seed )$", pre) or (re.search(r"at $", pre) and post.startswith(" %") and n in ("5", "10")):
            continue
        if n in cover.get(ln, set()):
            continue
        pool.append((ln, t, clean[max(0, m.start() - 50):m.end() + 25].strip()))

random.seed(20261121)
sample = sorted(random.sample(pool, min(30, len(pool))))
print(f"pool: {len(pool)} uncovered result numbers in scope")
for ln, t, ctx in pool:
    print(f"  pool L{ln}: {t}  | {ctx}")
print("\nSAMPLE (seed 20261121):")
for k, (ln, t, ctx) in enumerate(sample, 1):
    print(f"S{k:02d} L{ln}: {t}  | {ctx}")
