# Local LLM Fit Checker

Will a quantized local LLM fit in your home system's memory? Quick honest estimate before you download tens of gigabytes.

## Run
```bash
python3 fit_checker.py --params 9 --quant Q4_K_M --ram 24 --context 8
```

## Example output
```
Model: 9.0B params, Q4_K_M, context 8k
  weights        ~ 5.4 GB
  KV + runtime   ~ 0.6 GB
  total needed   ~ 6.0 GB
  available        24.0 GB
Verdict: FITS with ~18.0 GB headroom for OS/apps.
```
A 70B Q4_K_M model on the same 24 GB correctly reports DOES NOT FIT (~43.4 GB needed).

## Limits
Estimates weights + rough KV-cache/runtime only. It does **not** predict speed (tokens/sec) — that depends on memory bandwidth, CPU/GPU, context, and runtime. Shared iGPU memory counts against system RAM.

## License
MIT

*Drafted with AI assistance; reviewed and approved by me.*
