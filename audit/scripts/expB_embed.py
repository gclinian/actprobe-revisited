"""Exp B3a: Qwen3-Embedding-0.6B instruction embeddings, validated against ActProbe's shipped vectors.

Variants: (st_doc) sentence-transformers default = document, no prompt; (st_query) prompt_name='query';
(hf_doc / hf_query) plain transformers last-token pooling (left padding) + L2 normalize, as in the model card.
Validation targets: pi0_libero data/task_embeddings.npy (10 tasks, task_instructions.json) and, as an extra check,
pi05_robocasa data/qwen3_emb.pkl (236 instruction-keyed vectors).
Output: results/expB/embedding_validation.json, results/expB/instr_emb.pkl ({instruction: (1024,) float32}).
        (directory overridable with EXPB_EMBED_OUT; the dataset is always read from results/expB/dataset.json)
"""
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import torch

RUN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUN / "cache/pylib_st"))  # sentence-transformers installed with --no-deps (isolated)
AP = RUN / "third_party/actprobe/benchmarks"
OUT = RUN / "results/expB"
MODEL = "Qwen/Qwen3-Embedding-0.6B"
QUERY_PROMPT = "Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:"
DEV = "cuda" if torch.cuda.is_available() else "cpu"


def hf_embed(texts, tok, model, prompt=""):
    batch = tok([prompt + t for t in texts], padding=True, truncation=True, max_length=8192, return_tensors="pt").to(DEV)
    with torch.no_grad():
        h = model(**batch).last_hidden_state
    # left padding -> last position is the last token
    assert (batch["attention_mask"][:, -1] == 1).all()
    v = h[:, -1].float()
    return torch.nn.functional.normalize(v, dim=-1).cpu().numpy()


def cos(a, b):
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def main():
    # One GPU (index 0) of the server was faulty (DECISIONS.md, 2026-11-19): DEV is 'cuda' whenever a GPU is visible, so
    # CUDA_VISIBLE_DEVICES must be '1' or '' (CPU). [exp-G0J guard]
    sys.path.append(str(RUN / "src"))
    from gpuguard import assert_gpu1
    if __name__ == "__main__":
        assert_gpu1(cuda=os.environ.get("CUDA_VISIBLE_DEVICES", "unset") != "", render=False)
    out = Path(os.environ.get("EXPB_EMBED_OUT", str(OUT)))
    out.mkdir(parents=True, exist_ok=True)
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModel, AutoTokenizer

    st = SentenceTransformer(MODEL, device=DEV)
    tok = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
    hf = AutoModel.from_pretrained(MODEL, dtype=torch.float32).to(DEV).eval()
    encoders = {
        "st_doc": lambda T: st.encode(T, normalize_embeddings=True, convert_to_numpy=True),
        "st_query": lambda T: st.encode(T, prompt_name="query", normalize_embeddings=True, convert_to_numpy=True),
        "hf_doc": lambda T: hf_embed(T, tok, hf, ""),
        "hf_query": lambda T: hf_embed(T, tok, hf, QUERY_PROMPT),
    }
    instr = json.load(open(AP / "pi0_libero/data/task_instructions.json"))
    ship = np.load(AP / "pi0_libero/data/task_embeddings.npy", allow_pickle=True).item()
    keys = sorted(instr, key=lambda k: int(k.split("_")[1]))
    texts = [instr[k] for k in keys]
    target = [ship[int(k.split("_")[1])] for k in keys]
    rc = pickle.load(open(AP / "pi05_robocasa/data/qwen3_emb.pkl", "rb"))
    rc_texts = sorted(rc)
    res = {"device": DEV, "model": MODEL, "pi0_libero": {}, "pi05_robocasa": {}, "notes": []}
    vecs = {}
    for name, enc in encoders.items():
        v = enc(texts)
        vecs[name] = v
        cs = [cos(a, b) for a, b in zip(v, target)]
        res["pi0_libero"][name] = dict(per_task={k: c for k, c in zip(keys, cs)}, min=min(cs), mean=float(np.mean(cs)))
        vr = np.concatenate([enc(rc_texts[i:i + 32]) for i in range(0, len(rc_texts), 32)])
        cr = [cos(a, rc[t]) for a, t in zip(vr, rc_texts)]
        res["pi05_robocasa"][name] = dict(min=min(cr), median=float(np.median(cr)), mean=float(np.mean(cr)))
        print(name, "pi0_libero cos min/mean", min(cs), np.mean(cs), "| robocasa min/median", min(cr), np.median(cr), flush=True)
    res["st_vs_hf_doc_maxabs"] = float(np.abs(vecs["st_doc"] - vecs["hf_doc"]).max())
    res["st_vs_hf_query_maxabs"] = float(np.abs(vecs["st_query"] - vecs["hf_query"]).max())
    res["shipped_norms"] = dict(pi0_libero=float(np.linalg.norm(target[0])),
                                pi05_robocasa_median=float(np.median([np.linalg.norm(rc[t]) for t in rc_texts])))
    best = max(encoders, key=lambda n: res["pi0_libero"][n]["mean"])
    res["chosen"] = best
    # embed all distinct requested instructions of the exp-B dataset
    E = json.load(open(OUT / "dataset.json"))["episodes"]
    uniq = sorted({e["instruction"] for e in E})
    V = np.concatenate([encoders[best](uniq[i:i + 32]) for i in range(0, len(uniq), 32)]).astype(np.float32)
    pickle.dump({t: v for t, v in zip(uniq, V)}, open(out / "instr_emb.pkl", "wb"))
    res["n_instructions_embedded"] = len(uniq)
    (out / "embedding_validation.json").write_text(json.dumps(res, indent=1))
    print("chosen", best, "embedded", len(uniq))


if __name__ == "__main__":
    main()
