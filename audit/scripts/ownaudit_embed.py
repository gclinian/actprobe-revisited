"""F-audit A1 (part 4): Qwen3-Embedding-0.6B embeddings of the requested instructions, same model and pooling as
experiment B (scripts/expB_embed.py, chosen variant `hf_doc` = plain transformers, last-token pooling with left
padding, no prompt, L2 normalised; results/expB/embedding_validation.json). The function hf_embed is imported from
expB_embed.py (not copied). Runs on CPU, 1 thread (40 short sentences). Incremental: only instructions not yet in
results/own/audit/dataset/instr_emb.pkl are embedded. Each instruction is embedded alone (batch of 1, no padding),
so the vector does not depend on which other instructions exist yet.
Usage: python scripts/ownaudit_embed.py
"""
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownaudit_common as O  # noqa: E402

O.single_threads()
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)
import expB_embed as EB  # noqa: E402

assert json.loads((O.RUN / "results/expB/embedding_validation.json").read_text())["chosen"] == "hf_doc"
EB.DEV = "cpu"
P = O.DS / "instr_emb.pkl"
emb = pickle.load(open(P, "rb")) if P.exists() else {}
need = sorted({r["instruction"] for r in O.load_eps_table()} - set(emb))
if need:
    from transformers import AutoModel, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(EB.MODEL, padding_side="left")
    model = AutoModel.from_pretrained(EB.MODEL, dtype=torch.float32).eval()
    for t in need:
        v = EB.hf_embed([t], tok, model, "")[0].astype(np.float32)
        assert v.shape == (1024,) and abs(np.linalg.norm(v) - 1) < 1e-4
        emb[t] = v
    pickle.dump(emb, open(str(P) + ".tmp", "wb"))
    Path(str(P) + ".tmp").replace(P)
n_task = len({r["task_id"] for r in O.load_eps_table()})
print(f"instruction embeddings: {len(emb)} stored, {len(need)} new; tasks in data: {n_task}")
