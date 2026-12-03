"""Instrumented pi0 (LeRobot port, lerobot/pi0_libero_finetuned_v044) with the same row layout and outputs as
Pi05Scorer (see policy.py):
  row 0: requested (eps0, EXECUTED) | row 1: "" (eps0) | rows 2..1+K: alternatives (eps0) | rest: requested (eps1..S)
Differences to pi0.5: the prompt is "<task>\\n" (no "Task:" prefix, no discretized state in the text); the state is a
continuous suffix token, so the action-expert query length is 51.
"""
from __future__ import annotations

import numpy as np
import torch

from vlafd.policy import N_IMG_TOK, RUN_DIR, SEG_NAMES, AttnRecorder, make_tokenizer  # noqa: F401

CKPT = RUN_DIR / "models/pi0_libero_finetuned_v044"


class Pi0Scorer:
    def __init__(self, device="cuda", n_alt_max=3, n_samples=4, record_attn=True, include_empty=True, dtype=None):
        """include_empty=False drops row 1 (the empty instruction) from the batch; dtype (e.g. "float32") overrides
        the checkpoint's config dtype. Defaults (True, None) = the behaviour used by all campaigns so far.
        [exp-D0] pi0 diagnosis variants 'single' and 'fp32'."""
        from lerobot.configs.policies import PreTrainedConfig
        from lerobot.policies.factory import make_pre_post_processors
        from lerobot.policies.pi0.modeling_pi0 import PI0Policy

        cfg = PreTrainedConfig.from_pretrained(str(CKPT))
        cfg.compile_model = False
        cfg.gradient_checkpointing = False
        cfg.device = device
        if dtype is not None:
            cfg.dtype = getattr(torch, dtype)  # PI0Config.dtype is a torch.dtype
        self.include_empty = include_empty
        self.policy = PI0Policy.from_pretrained(str(CKPT), config=cfg)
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
        self.attn.q_len = cfg.chunk_size + 1
        if record_attn:
            self.attn.install()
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
        self.share_images = True
        model = self.policy.model
        orig_embed_images = model._embed_images

        def shared_embed_images(images):
            if self.share_images and images[0].shape[0] > 1:
                embs = orig_embed_images([im[:1] for im in images])
                return [e.expand(images[0].shape[0], -1, -1) for e in embs]
            return orig_embed_images(images)

        model._embed_images = shared_embed_images

    def _ntok(self, s: str) -> int:
        if s not in self._len_cache:
            self._len_cache[s] = len(self.tok(s)["input_ids"])
        return self._len_cache[s]

    def _segments(self, tasks, lang_mask):
        B, L = lang_mask.shape
        N_CAM = 3
        P = N_CAM * N_IMG_TOK + L
        seg = torch.full((B, P), 3, dtype=torch.long)
        seg[:, :N_IMG_TOK] = 0
        seg[:, N_IMG_TOK:2 * N_IMG_TOK] = 1
        seg[:, 2 * N_IMG_TOK:3 * N_IMG_TOK] = 3
        task_ranges = []
        for i, t in enumerate(tasks):
            a = 1  # after bos
            b = self._ntok(t) if t else 1  # bos + task tokens (the trailing "\n" is not counted)
            seg[i, N_CAM * N_IMG_TOK + a: N_CAM * N_IMG_TOK + b] = 2
            task_ranges.append((a, b))
        return seg, task_ranges

    @torch.no_grad()
    def __call__(self, img, wrist, state, requested, alternatives, gen: torch.Generator):
        alts = list(alternatives)[: self.n_alt_max]
        head = [requested, ""] if self.include_empty else [requested]
        tasks = head + alts + [requested] * self.n_samples
        B = len(tasks)
        n_shared = len(head) + len(alts)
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
        self.n_cam = 3
        seg, task_ranges = self._segments(tasks, lang_mask)
        if self.record_attn:
            self.attn.reset(seg.to(self.device), self.n_layers)
            self.attn.active = True
        try:
            acts = self.policy.predict_action_chunk(b, noise=noise)
        finally:
            self.attn.active = False
        executed = self.post(acts[:1].clone())
        out = {"chunks": acts.float().cpu().numpy(), "executed": executed.float().cpu().numpy()[0], "tasks": tasks,
               "n_shared": n_shared}
        if self.record_attn:
            nsteps = max(1, self.attn.layer // self.n_layers)
            out["attn"] = (self.attn.acc / nsteps).cpu().numpy()
        po = self._prefix_out.float()
        L0 = self.n_cam * N_IMG_TOK
        emb = []
        for r in ((0, 1) if self.include_empty else (0,)):
            lm = lang_mask[r].to(po.device)
            lang = po[r, L0:][lm]
            a, bnd = task_ranges[r]
            task_tok = po[r, L0 + a: L0 + bnd] if bnd > a else po[r, L0:L0 + 1] * 0
            emb.append(torch.stack([po[r, :N_IMG_TOK].mean(0), po[r, N_IMG_TOK:2 * N_IMG_TOK].mean(0),
                                    task_tok.mean(0), lang.mean(0)]))
        out["emb"] = torch.stack(emb).cpu().numpy().astype(np.float16)
        return out
