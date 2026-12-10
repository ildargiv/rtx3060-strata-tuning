"""Quick FP16/BF16/TF32/FP32 matmul throughput check (post nv-uefi-unlocker).

Usage:
  python -m venv /tmp/torchvenv
  /tmp/torchvenv/bin/pip install torch --index-url https://download.pytorch.org/whl/cu128
  /tmp/torchvenv/bin/python scripts/bench_tensor_unlock_matmul.py
"""
import json
import time
import torch

assert torch.cuda.is_available(), "CUDA not available"

def bench(dtype, n=8192, iters=40, warmup=10):
    a = torch.randn(n, n, device='cuda', dtype=dtype)
    b = torch.randn(n, n, device='cuda', dtype=dtype)
    for _ in range(warmup):
        c = a @ b
    torch.cuda.synchronize()
    t0 = time.time()
    for _ in range(iters):
        c = a @ b
    torch.cuda.synchronize()
    dt = time.time() - t0
    return 2 * n * n * n * iters / dt / 1e12


def main():
    res = {
        "device": torch.cuda.get_device_name(0),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "shape": "8192x8192",
        "iters": 40,
    }
    for label, dtype in [("fp16", torch.float16), ("bf16", torch.bfloat16)]:
        res[label + "_tflops"] = round(bench(dtype), 2)
        print(label, res[label + "_tflops"])

    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    res["tf32_fp32_matmul_tflops"] = round(bench(torch.float32), 2)
    print("tf32(fp32 matmul)", res["tf32_fp32_matmul_tflops"])

    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    try:
        torch.set_float32_matmul_precision("highest")
    except Exception:
        pass
    res["fp32_tf32_off_tflops"] = round(bench(torch.float32), 2)
    print("fp32(tf32 off)", res["fp32_tf32_off_tflops"])

    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
