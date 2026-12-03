"""[exp-T7] GPU health probe. Motivation: on 2026-11-19 from 10:24 every new CUDA process on GPU 0 doing SmolVLA / SDPA
work failed ('illegal memory access', dmesg Xid 31 MMU faults) or got NON-FINITE SDPA outputs from finite inputs, while
plain matmul tests passed. Checks: SDPA (fp32 / bf16, efficient + math backends, 12 x 12 x 1024 x 64) finite and equal
to a CPU float64 reference on a slice; 4096^2 matmul vs CPU reference. Exit 0 = healthy, 1 = fault. < 1 GB, ~10-20 s.
  CUDA_VISIBLE_DEVICES=<gpu> python scripts/t7_gpu_probe.py"""
import sys

import torch


def main():
    from torch.nn.attention import sdpa_kernel, SDPBackend
    g = torch.Generator().manual_seed(0)
    for dt, tol in ((torch.float32, 1e-3), (torch.bfloat16, 0.15)):
        for be in (SDPBackend.EFFICIENT_ATTENTION, SDPBackend.MATH):
            with sdpa_kernel(be):
                for _ in range(10):
                    q = torch.randn(12, 12, 1024, 64, generator=g)
                    o = torch.nn.functional.scaled_dot_product_attention(*(q.to("cuda", dt),) * 3)
                    torch.cuda.synchronize()
                    o = o.float().cpu()
                    if not torch.isfinite(o).all():
                        return f"SDPA {dt} {be}: non-finite output"
                    qs = q[:2, :2].double()
                    ref = torch.softmax(qs @ qs.transpose(-1, -2) / 8.0, -1) @ qs
                    err = (o[:2, :2].double() - ref).abs().max().item()
                    if err > tol:
                        return f"SDPA {dt} {be}: max |gpu - cpu| {err:.3g} > {tol}"
    a = torch.randn(4096, 4096, generator=g)
    c = (a.cuda() @ a.cuda()).cpu()
    torch.cuda.synchronize()
    err = (c[:64].double() - a[:64].double() @ a.double()).abs().max().item()
    if not torch.isfinite(c).all() or err > 1e-1:
        return f"matmul: max |gpu - cpu| {err:.3g}"
    return None


if __name__ == "__main__":
    try:
        msg = main()
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {(str(e).splitlines() or [''])[0][:150]}"
    print("probe ok" if msg is None else f"probe FAILED: {msg}", flush=True)
    sys.exit(0 if msg is None else 1)
