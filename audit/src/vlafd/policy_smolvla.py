"""Instrumented SmolVLA (lerobot/smolvla_libero) with the same multi-row, shared-noise interface as Pi05Scorer.
Rows: 0 requested (eps0, executed), 1 empty instruction (eps0), 2.. alternatives (eps0), then S samples.
No attention recording; pooled prefix embeddings are recorded (image cams, -, lang) for rows 0/1."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import torch

HF_HOME = Path(os.environ.get("HF_HOME", ""))


def _snap(repo, allow_patterns=None):
    from huggingface_hub import snapshot_download

    return snapshot_download(repo, local_files_only=True, allow_patterns=allow_patterns)


class SmolVLAScorer:
    def __init__(self, device="cuda", n_alt_max=3, n_samples=4, record_attn=False):
        from lerobot.configs.policies import PreTrainedConfig
        from lerobot.policies.factory import make_pre_post_processors
        from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy

        ck = _snap("lerobot/smolvla_libero")
        vlm = _snap("HuggingFaceTB/SmolVLM2-500M-Video-Instruct", ["*.json", "*.txt", "*.jinja", "tokenizer*", "*.model"])
        cfg = PreTrainedConfig.from_pretrained(ck)
        cfg.load_vlm_weights = False  # all weights come from the checkpoint
        cfg.vlm_model_name = vlm
        cfg.device = device
        self.policy = SmolVLAPolicy.from_pretrained(ck, config=cfg)
        self.policy.eval().to(device)
        self.cfg = cfg
        self.pre, self.post = make_pre_post_processors(
            cfg, pretrained_path=ck,
            preprocessor_overrides={"tokenizer_processor": {"tokenizer_name": vlm}, "device_processor": {"device": device}})
        self.device = device
        self.n_samples = n_samples
        self.n_alt_max = n_alt_max
        m = self.policy.model
        vwe = m.vlm_with_expert
        self._ncam_tok = []
        orig_embed_image = vwe.embed_image

        def embed_image(img):
            out = orig_embed_image(img)
            self._ncam_tok.append(out.shape[1])
            return out

        vwe.embed_image = embed_image
        orig_fwd = vwe.forward
        self._prefix_out = None

        def fwd(*a, **kw):
            res = orig_fwd(*a, **kw)
            ie = kw.get("inputs_embeds")
            if ie is not None and ie[1] is None:
                self._prefix_out = res[0][0]
            return res

        vwe.forward = fwd

    @torch.no_grad()
    def __call__(self, img, wrist, state, requested, alternatives, gen: torch.Generator):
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
        self.policy.reset()
        ch, ad = self.cfg.chunk_size, self.cfg.max_action_dim
        eps = torch.randn(1 + self.n_samples, ch, ad, generator=gen)
        noise = torch.cat([eps[:1].expand(n_shared, -1, -1), eps[1:]], 0).to(self.device)
        self._ncam_tok = []
        acts = self.policy.predict_action_chunk(b, noise=noise)
        executed = self.post(acts[:1].clone())
        out = {"chunks": acts.float().cpu().numpy(), "executed": executed.float().cpu().numpy()[0], "tasks": tasks,
               "n_shared": n_shared, "attn": np.zeros(1, np.float16)}
        po = self._prefix_out.float()
        n1 = self._ncam_tok[0] if self._ncam_tok else 64
        lm = b["observation.language.attention_mask"].bool()
        L0 = 2 * n1
        emb = []
        for r in (0, 1):
            lang = po[r, L0:L0 + lm.shape[1]][lm[r]]
            emb.append(torch.stack([po[r, :n1].mean(0), po[r, n1:2 * n1].mean(0), lang.mean(0), lang.mean(0)]))
        out["emb"] = torch.stack(emb).cpu().numpy().astype(np.float16)
        return out
