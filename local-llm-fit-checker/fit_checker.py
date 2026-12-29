#!/usr/bin/env python3
"""Estimate whether a quantized local LLM fits in available memory.

Honest estimator only: weights + a rough KV-cache/runtime allowance.
It does not predict speed (tokens/sec) — that depends on the CPU/GPU,
memory bandwidth, context length, and runtime settings.
"""
import argparse

# Approximate bytes per parameter for common GGUF quantizations,
# including quantization metadata overhead (rough, varies by model).
QUANT_BYTES = {
    "F16": 2.00, "Q8_0": 1.06, "Q6_K": 0.82, "Q5_K_M": 0.72,
    "Q4_K_M": 0.60, "Q4_0": 0.56, "Q3_K_M": 0.48, "Q2_K": 0.40,
}

def estimate(params_b: float, quant: str, context_k: int) -> dict:
    weights_gb = params_b * QUANT_BYTES[quant]  # 1B params * bytes ~= GB
    # Rough KV cache + runtime allowance, grows with context.
    kv_gb = 0.15 + 0.06 * context_k * (params_b / 10) ** 0.5
    total = weights_gb + kv_gb
    return {"weights_gb": weights_gb, "kv_runtime_gb": kv_gb, "total_gb": total}

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--params", type=float, required=True, help="model size in billions, e.g. 9")
    p.add_argument("--quant", default="Q4_K_M", choices=sorted(QUANT_BYTES))
    p.add_argument("--ram", type=float, required=True, help="available RAM/VRAM in GB")
    p.add_argument("--context", type=int, default=8, help="context length in thousands of tokens")
    a = p.parse_args()
    e = estimate(a.params, a.quant, a.context)
    print(f"Model: {a.params}B params, {a.quant}, context {a.context}k")
    print(f"  weights        ~ {e['weights_gb']:.1f} GB")
    print(f"  KV + runtime   ~ {e['kv_runtime_gb']:.1f} GB")
    print(f"  total needed   ~ {e['total_gb']:.1f} GB")
    print(f"  available        {a.ram:.1f} GB")
    headroom = a.ram - e["total_gb"]
    if headroom >= 2:
        print(f"Verdict: FITS with ~{headroom:.1f} GB headroom for OS/apps.")
    elif headroom >= 0:
        print(f"Verdict: TIGHT — fits on paper (~{headroom:.1f} GB spare) but expect swapping.")
    else:
        print(f"Verdict: DOES NOT FIT — short by ~{-headroom:.1f} GB. Try a smaller quant/model.")

if __name__ == "__main__":
    main()
