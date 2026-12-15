"""Frozen image encoder for RQ3 (pre-registration 5.1).

The encoder is independent of the robot policy. Features per image: the CLS token and the mean of the patch tokens
(register tokens excluded), both taken after the final norm of the backbone.

    from comp.vision import load_encoder
    enc = load_encoder("dinov3_vitb16")          # downloads into $HF_HOME on first use
    cls, pm = enc.encode(images_uint8)            # images: (N, H, W, 3) uint8 -> two float32 arrays (N, D)

Weights come from the official model repositories only (see ENCODERS); the revision is pinned so that a rerun uses
the same file. Arithmetic is float32 with TF32 disabled and deterministic kernels, so the same input gives the same
output; see encode() for the remaining caveat about batch composition.
"""
from __future__ import annotations

import os

# must be set before the first CUDA call for deterministic cuBLAS
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F


@dataclass(frozen=True)
class EncoderSpec:
    tag: str
    timm_arch: str            # timm architecture name
    hf_repo: str              # official repository that holds the weights
    revision: str             # pinned commit of that repository
    input_size: int           # square input resolution fed to the model
    mean: tuple
    std: tuple
    note: str = ""


ENCODERS = {
    # Pre-registered encoder. The authors' repository facebook/dinov3-vitb16-pretrain-lvd1689m is gated (manual
    # approval, needs a login); timm's own repository carries the same ViT-B/16 LVD-1689M weights without a login gate,
    # under the DINOv3 License (LICENSE.md in that repository).
    "dinov3_vitb16": EncoderSpec(
        tag="dinov3_vitb16",
        timm_arch="vit_base_patch16_dinov3",
        hf_repo="timm/vit_base_patch16_dinov3.lvd1689m",
        revision="c6a5fb7d12bbd3cf3b0079253141c3332aaed7da",
        input_size=256,
        mean=(0.485, 0.456, 0.406),
        std=(0.229, 0.224, 0.225),
        note="RoPE periods truncated to bfloat16 to match the original DINOv3 release (timm model card)",
    ),
    # Pre-registered fallback (not used unless DINOv3 is unavailable). 224 px gives a 16 x 16 patch grid.
    "dinov2_vitb14_reg": EncoderSpec(
        tag="dinov2_vitb14_reg",
        timm_arch="vit_base_patch14_reg4_dinov2",
        hf_repo="timm/vit_base_patch14_reg4_dinov2.lvd142m",
        revision="main",
        input_size=224,
        mean=(0.485, 0.456, 0.406),
        std=(0.229, 0.224, 0.225),
    ),
}


def _set_deterministic() -> None:
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.set_float32_matmul_precision("highest")
    torch.use_deterministic_algorithms(True, warn_only=True)


class FrozenEncoder:
    def __init__(self, spec: EncoderSpec, device: str | None = None):
        import timm
        from huggingface_hub import hf_hub_download

        _set_deterministic()
        self.spec = spec
        self.tag = spec.tag
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        path = hf_hub_download(spec.hf_repo, "model.safetensors", revision=spec.revision)
        self.weights_path = path
        # timm loads the local file strictly, through the model's own checkpoint filter (which resamples the
        # position embedding of the DINOv2 fallback to the 224 px grid)
        model = timm.create_model(spec.timm_arch, pretrained=True, pretrained_cfg_overlay=dict(file=path, hf_hub_id=None, url=None, source=None),
                                  num_classes=0, img_size=spec.input_size)
        if spec.tag.startswith("dinov3") and hasattr(model, "rope"):
            model.rope.periods = model.rope.periods.to(torch.bfloat16).to(torch.float32)
        model.eval().requires_grad_(False)
        self.model = model.to(self.device, dtype=torch.float32)
        self.n_prefix = int(model.num_prefix_tokens)   # CLS + register tokens
        self.dim = int(model.embed_dim)
        self._mean = torch.tensor(spec.mean, device=self.device).view(1, 3, 1, 1)
        self._std = torch.tensor(spec.std, device=self.device).view(1, 3, 1, 1)

    def preprocess(self, images: np.ndarray | torch.Tensor) -> torch.Tensor:
        """(N, H, W, 3) uint8 -> (N, 3, S, S) float32 normalised, on the device."""
        x = torch.as_tensor(images)
        if x.dtype != torch.uint8 or x.ndim != 4 or x.shape[-1] != 3:
            raise ValueError(f"expected (N,H,W,3) uint8, got {tuple(x.shape)} {x.dtype}")
        x = x.to(self.device, non_blocking=True).permute(0, 3, 1, 2).float().div_(255.0)
        s = self.spec.input_size
        if x.shape[-2:] != (s, s):
            x = F.interpolate(x, size=(s, s), mode="bicubic", align_corners=False, antialias=True).clamp_(0, 1)
        return (x - self._mean) / self._std

    @torch.inference_mode()
    def encode_tensor(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        tok = self.model.forward_features(x)               # (N, prefix + patches, D), final norm applied
        return tok[:, 0], tok[:, self.n_prefix:].mean(dim=1)

    @torch.inference_mode()
    def encode(self, images: np.ndarray, batch_size: int = 128) -> tuple[np.ndarray, np.ndarray]:
        """Encode uint8 images (N, H, W, 3). Returns cls (N, D) and patch_mean (N, D) as float32 numpy arrays.

        Same input and same batch_size -> bit-identical output. Splitting the same images into different batches can
        change the last bits (different GPU kernels per shape); the extraction always uses one fixed batch size.
        """
        n = len(images)
        cls = np.empty((n, self.dim), np.float32)
        pm = np.empty((n, self.dim), np.float32)
        for i in range(0, n, batch_size):
            c, p = self.encode_tensor(self.preprocess(images[i:i + batch_size]))
            cls[i:i + batch_size] = c.float().cpu().numpy()
            pm[i:i + batch_size] = p.float().cpu().numpy()
        return cls, pm


def load_encoder(tag: str = "dinov3_vitb16", device: str | None = None) -> FrozenEncoder:
    if tag not in ENCODERS:
        raise KeyError(f"unknown encoder tag {tag!r}; known: {sorted(ENCODERS)}")
    return FrozenEncoder(ENCODERS[tag], device=device)
