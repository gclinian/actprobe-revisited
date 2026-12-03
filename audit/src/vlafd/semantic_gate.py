"""Zero-shot semantic gate: does the requested instruction ask for the same task as a training instruction
retrieved for this scene? Uses a small local instruct LLM (Qwen2.5-1.5B-Instruct), text only, once per episode.
P(same) is read from the next-token probabilities of "Yes" vs "No". Results are cached.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import torch

PROMPT = (
    "Two instructions were given to a robot arm in the same kitchen scene.\n"
    "Instruction A: \"{a}\"\n"
    "Instruction B: \"{b}\"\n"
    "Do A and B ask the robot to do the same task, i.e. manipulate the same object(s) and put them in the same "
    "place or state? Rewording does not matter; a different object or a different target does. "
    "Answer with Yes or No."
)


# pinned revisions for models downloaded with an explicit revision (no refs/main in the HF cache)
REVISIONS = {"Qwen/Qwen2.5-7B-Instruct": "a09a35458c702b33eeacc393d103063234e8bc28"}


class SemanticGate:
    def __init__(self, cache_path, device="cuda", model="Qwen/Qwen2.5-1.5B-Instruct"):
        self.model_name = model
        self.cache_path = Path(cache_path)
        self.cache = json.load(open(self.cache_path)) if self.cache_path.exists() else {}
        self.device = device
        self.model = None

    def _load(self):
        if os.environ.get("VLAFD_LLM_CACHE_ONLY"):
            raise RuntimeError(f"semantic gate cache miss ({self.model_name}, {self.cache_path}) with "
                               "VLAFD_LLM_CACHE_ONLY set: refusing to load the model")
        from huggingface_hub import snapshot_download
        from transformers import AutoModelForCausalLM, AutoTokenizer

        p = snapshot_download(self.model_name, revision=REVISIONS.get(self.model_name), local_files_only=True)
        self.tok = AutoTokenizer.from_pretrained(p)
        self.model = AutoModelForCausalLM.from_pretrained(p, dtype=torch.bfloat16).to(self.device).eval()
        self.yes = [self.tok.encode(w, add_special_tokens=False)[0] for w in ["Yes", " Yes", "yes"]]
        self.no = [self.tok.encode(w, add_special_tokens=False)[0] for w in ["No", " No", "no"]]

    @torch.no_grad()
    def p_same(self, a: str, b: str) -> float:
        key = f"{a}|||{b}"
        if key in self.cache:
            return self.cache[key]
        if a.strip() == b.strip():
            self.cache[key] = 1.0
            return 1.0
        if self.model is None:
            self._load()
        msgs = [{"role": "user", "content": PROMPT.format(a=a, b=b)}]
        text = self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = self.tok(text, return_tensors="pt").to(self.device)
        logits = self.model(**ids).logits[0, -1].float()
        pr = torch.softmax(logits, -1)
        py, pn = pr[self.yes].sum().item(), pr[self.no].sum().item()
        v = py / max(py + pn, 1e-9)
        self.cache[key] = v
        return v

    # ---- round 3: symmetric judge -------------------------------------------------------------------------------
    SYM_PREFIX = "SYM|||"

    @classmethod
    def sym_key(cls, a: str, b: str) -> str:
        """Cache key of the symmetric judge; order-invariant, distinct from the one-order keys 'a|||b'."""
        x, y = sorted([a, b])
        return f"{cls.SYM_PREFIX}{x}|||{y}"

    def p_same_sym(self, a: str, b: str) -> float:
        """Symmetric judge: mean of P(same | a, b) and P(same | b, a) (both one-order values are cached as well).
        Cached under sym_key(a, b)."""
        key = self.sym_key(a, b)
        if key in self.cache:
            return self.cache[key]
        v = 0.5 * (self.p_same(a, b) + self.p_same(b, a))
        self.cache[key] = v
        return v

    def cached(self, a: str, b: str, sym: bool = False):
        """Cache-only lookup: the judge value, or None if it is not cached (never loads the model).
        Identical strings (after strip) give 1.0, as in p_same."""
        if a.strip() == b.strip():
            return 1.0
        return self.cache.get(self.sym_key(a, b) if sym else f"{a}|||{b}")

    def save(self):
        """Merge with the entries currently on disk (another process may have added some since this one loaded the
        file; values are deterministic per key) and write atomically."""
        cur = {}
        if self.cache_path.exists():
            try:
                cur = json.load(open(self.cache_path))
            except json.JSONDecodeError:
                cur = {}
        cur.update(self.cache)
        self.cache = cur
        tmp = self.cache_path.with_name(self.cache_path.name + f".tmp{os.getpid()}")
        json.dump(cur, open(tmp, "w"), indent=0)
        os.replace(tmp, self.cache_path)
