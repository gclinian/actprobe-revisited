"""Instrumented pi0.5 (LeRobot port) for multi-instruction, shared-noise scoring.

One call = one observation, B rows:
  row 0            : requested instruction, noise eps0   (EXECUTED)
  row 1            : empty instruction "",   noise eps0   (language-unconditional branch, as in CAG)
  rows 2..1+K      : alternative instructions, noise eps0
  rows 2+K..1+K+S  : requested instruction, noise eps1..epsS  (sample-diversity baseline)
Returns normalized action chunks for all rows, the unnormalized executed chunk, pooled prefix
embeddings (rows 0 and 1) and attention-mass summaries of the action expert over prefix segments.
"""
from __future__ import annotations
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
_SIBLING_ROOT = _os.environ.get("ACTPROBE_SIBLING_ROOT", _os.path.join(_os.path.dirname(_AUDIT_ROOT), "vla-language-failure-detection"))  # [release] the earlier (sibling) run's directory

import os
from pathlib import Path

import numpy as np
import torch

RUN_DIR = Path(os.environ.get("RUN_DIR", _SIBLING_ROOT))
CKPT = RUN_DIR / "models/pi05_libero_finetuned_v044"
TOK = RUN_DIR / "models/paligemma_tokenizer/tokenizer.model"

N_IMG_TOK = 256  # SigLIP tokens per camera at 224x224
SEG_NAMES = ["img_main", "img_wrist", "task_text", "state_and_rest", "action_self"]


class SPTokenizer:
    """Exact PaliGemma tokenization as in openpi: [bos] + sentencepiece.encode(text); right-pad with 0."""

    def __init__(self, model_file=str(TOK)):
        import sentencepiece as spm

        self.sp = spm.SentencePieceProcessor(model_file=model_file)
        self.bos_token_id = self.sp.bos_id()
        self.pad_token_id = 0
        self.padding_side = "right"

    def encode(self, text):
        return [self.bos_token_id] + self.sp.encode(text)

    def __call__(self, text, max_length=None, truncation=False, padding=False, padding_side="right", return_tensors=None, **kw):
        single = isinstance(text, str)
        texts = [text] if single else list(text)
        ids = [self.encode(t) for t in texts]
        if truncation and max_length:
            ids = [x[:max_length] for x in ids]
        if padding == "max_length" and max_length:
            L = max_length
        elif padding:
            L = max(len(x) for x in ids)
        else:
            L = None
        if L is not None:
            mask = [[1] * len(x) + [0] * (L - len(x)) for x in ids]
            ids = [x + [self.pad_token_id] * (L - len(x)) for x in ids]
        else:
            mask = [[1] * len(x) for x in ids]
        if return_tensors == "pt":
            return {"input_ids": torch.tensor(ids, dtype=torch.long), "attention_mask": torch.tensor(mask, dtype=torch.long)}
        if single:
            return {"input_ids": ids[0], "attention_mask": mask[0]}
        return {"input_ids": ids, "attention_mask": mask}


def make_tokenizer():
    return SPTokenizer()


class AttnRecorder:
    """Wraps transformers' gemma eager attention to accumulate action-expert attention mass."""

    def __init__(self):
        self.active = False
        self.seg_index = None  # (B, K) long tensor with segment id per key position (prefix part)
        self.acc = None  # (B, L, n_seg)
        self.layer = 0
        self.n_calls = 0
        self.q_len = 50  # suffix query length: 50 for pi0.5, 51 for pi0 (state token + 50 actions)

    def reset(self, seg_index, n_layers):
        self.seg_index = seg_index
        self.acc = torch.zeros(seg_index.shape[0], n_layers, len(SEG_NAMES), device=seg_index.device)
        self.layer = 0
        self.n_calls = 0
        self.n_layers = n_layers

    def install(self):
        from transformers.models.gemma import modeling_gemma

        orig = modeling_gemma.eager_attention_forward
        rec = self

        def wrapped(module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
            out, w = orig(module, query, key, value, attention_mask, scaling, dropout=dropout, **kw)
            if rec.active and w is not None and query.shape[2] == rec.q_len and key.shape[2] > rec.q_len:
                # w: (B, H, Q=50, Kfull)
                m = w.float().mean(dim=(1, 2))  # (B, Kfull)
                P = rec.seg_index.shape[1]
                seg = torch.zeros(m.shape[0], len(SEG_NAMES), device=m.device)
                seg.scatter_add_(1, rec.seg_index, m[:, :P])
                seg[:, 4] += m[:, P:].sum(1)
                rec.acc[:, rec.layer % rec.n_layers] += seg
                rec.layer += 1
            return out, w

        modeling_gemma.eager_attention_forward = wrapped
        self._orig = orig


class Pi05Scorer:
    def __init__(self, device="cuda", n_alt_max=3, n_samples=4, record_attn=True):
        from lerobot.configs.policies import PreTrainedConfig
        from lerobot.policies.factory import make_pre_post_processors
        from lerobot.policies.pi05.modeling_pi05 import PI05Policy

        cfg = PreTrainedConfig.from_pretrained(str(CKPT))
        cfg.compile_model = False
        cfg.gradient_checkpointing = False
        cfg.device = device
        self.policy = PI05Policy.from_pretrained(str(CKPT), config=cfg)
        self.policy.eval().to(device)
        self.cfg = cfg
        self.tok = make_tokenizer()
        self.pre, self.post = make_pre_post_processors(
            cfg,
            pretrained_path=str(CKPT),
            preprocessor_overrides={"tokenizer_processor": {"tokenizer": self.tok}, "device_processor": {"device": device}},
        )
        self.device = device
        self.n_samples = n_samples
        self.n_alt_max = n_alt_max
        self.record_attn = record_attn
        self.n_layers = len(self.policy.model.paligemma_with_expert.gemma_expert.model.layers)
        self.attn = AttnRecorder()
        if record_attn:
            self.attn.install()
        # capture prefix hidden states
        pwe = self.policy.model.paligemma_with_expert
        orig_fwd = pwe.forward
        self._prefix_out = None

        def fwd(*a, **kw):
            out, pkv = orig_fwd(*a, **kw)
            ie = kw.get("inputs_embeds")
            if ie is not None and ie[1] is None:
                self._prefix_out = out[0]
            return out, pkv

        pwe.forward = fwd
        self._len_cache = {}
        # --- exact speedups (all rows share the same images) ---
        self.share_images = True  # exact (verified max|diff|=0)
        self.drop_empty_cameras = False  # ~13% faster but not bit-exact (bf16); keep reference behaviour
        model = self.policy.model
        model.use_on_device_suffix_mask = True  # same mask values, avoids host sync
        orig_embed_images = model._embed_images

        def shared_embed_images(images, img_masks):
            if self.share_images and images[0].shape[0] > 1:
                embs = orig_embed_images([im[:1] for im in images], [m[:1] for m in img_masks])
                return [e.expand(images[0].shape[0], -1, -1) for e in embs]
            return orig_embed_images(images, img_masks)

        model._embed_images = shared_embed_images
        orig_prep = self.policy._preprocess_images

        def prep(batch):
            images, masks = orig_prep(batch)
            if self.drop_empty_cameras:
                keep = [i for i, m in enumerate(masks) if bool(m.any())]
                images, masks = [images[i] for i in keep], [masks[i] for i in keep]
            return images, masks

        self.policy._preprocess_images = prep

    def _ntok(self, s: str) -> int:
        if s not in self._len_cache:
            self._len_cache[s] = len(self.tok(s)["input_ids"])
        return self._len_cache[s]

    def _segments(self, tasks, lang_mask):
        """Segment id per prefix key position. lang_mask: (B, Lmax) bool."""
        B, L = lang_mask.shape
        N_CAM = self.n_cam
        P = N_CAM * N_IMG_TOK + L
        seg = torch.full((B, P), 3, dtype=torch.long)  # default: state_and_rest
        seg[:, :N_IMG_TOK] = 0
        seg[:, N_IMG_TOK:2 * N_IMG_TOK] = 1
        if N_CAM == 3:
            seg[:, 2 * N_IMG_TOK:3 * N_IMG_TOK] = 3  # empty camera (masked anyway -> ~0 mass)
        task_ranges = []
        for i, t in enumerate(tasks):
            clean = t.strip().replace("_", " ").replace("\n", " ")
            a = self._ntok("Task: ")
            b = self._ntok(f"Task: {clean}") if clean else a
            seg[i, N_CAM * N_IMG_TOK + a: N_CAM * N_IMG_TOK + b] = 2
            task_ranges.append((a, b))
        return seg, task_ranges

    @torch.no_grad()
    def __call__(self, img, wrist, state, requested, alternatives, gen: torch.Generator):
        """img, wrist: HWC uint8 (already flipped 180 deg); state: (8,) float."""
        alts = list(alternatives)[: self.n_alt_max]
        tasks = [requested, ""] + alts + [requested] * self.n_samples
        B = len(tasks)
        n_shared = 2 + len(alts)
        im = torch.from_numpy(img).permute(2, 0, 1).float().div(255.0)
        wr = torch.from_numpy(wrist).permute(2, 0, 1).float().div(255.0)
        batch = {
            "observation.images.image": im[None].expand(B, -1, -1, -1).contiguous(),
            "observation.images.image2": wr[None].expand(B, -1, -1, -1).contiguous(),
            "observation.state": torch.from_numpy(np.asarray(state, dtype=np.float32))[None].expand(B, -1).contiguous(),
            "task": tasks,
        }
        b = self.pre(batch)
        ch, ad = self.cfg.chunk_size, self.cfg.max_action_dim
        eps = torch.randn(1 + self.n_samples, ch, ad, generator=gen)
        noise = torch.cat([eps[:1].expand(n_shared, -1, -1), eps[1:]], 0).to(self.device)
        lang_mask = b["observation.language.attention_mask"].bool().cpu()
        self.n_cam = 2 if self.drop_empty_cameras else 3
        seg, task_ranges = self._segments(tasks, lang_mask)
        if self.record_attn:
            self.attn.reset(seg.to(self.device), self.n_layers)
            self.attn.active = True
        try:
            acts = self.policy.predict_action_chunk(b, noise=noise)  # (B, 50, 7) normalized
        finally:
            self.attn.active = False
        executed = self.post(acts[:1].clone())  # unnormalized
        out = {"chunks": acts.float().cpu().numpy(), "executed": executed.float().cpu().numpy()[0], "tasks": tasks,
               "n_shared": n_shared}
        if self.record_attn:
            nsteps = max(1, self.attn.layer // self.n_layers)
            out["attn"] = (self.attn.acc / nsteps).cpu().numpy()  # (B, L, n_seg)
        # pooled prefix embeddings for rows 0 (requested) and 1 (empty)
        po = self._prefix_out.float()  # (B, P, D)
        L0 = self.n_cam * N_IMG_TOK
        emb = []
        for r in (0, 1):
            lm = lang_mask[r].to(po.device)
            lang = po[r, L0:][lm]
            a, bnd = task_ranges[r]
            task_tok = po[r, L0 + a: L0 + bnd] if bnd > a else po[r, L0:L0 + 1] * 0
            emb.append(torch.stack([po[r, :N_IMG_TOK].mean(0), po[r, N_IMG_TOK:2 * N_IMG_TOK].mean(0),
                                    task_tok.mean(0), lang.mean(0)]))
        out["emb"] = torch.stack(emb).cpu().numpy().astype(np.float16)  # (2, 4, D)
        return out
