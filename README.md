# Homelab AI Tools

Small, practical tools and learning demos by Martin (Toronto) — local AI on home systems, server virtualization, data centers, and processors.

Each tool is a single Python file with **no dependencies** (Python 3.10+). Honest limits are documented in each README; estimates are labelled as estimates.

## Tools

| Tool | What it does | Run |
|---|---|---|
| **[Local LLM Fit Checker](local-llm-fit-checker/)** | Estimate whether a quantized LLM fits in your RAM/VRAM before you download it | `python3 local-llm-fit-checker/fit_checker.py --help` |
| **[Homelab VM Backup Check](homelab-vm-backup-check/)** | Read-only health check for a VM backup folder: freshness, count, size, retention candidates | `python3 homelab-vm-backup-check/backup_check.py --help` |
| **[Data Center Rack Power Calculator](datacenter-rack-power-calculator/)** | Rack load to amps, breaker headroom, heat (BTU/hr), cooling tons, and PUE | `python3 datacenter-rack-power-calculator/rack_power.py --help` |
| **[CPU Cache vs RAM Demo](cpu-cache-memory-bandwidth-demo/)** | Why memory access patterns matter: sequential vs random access beyond cache size | `python3 cpu-cache-memory-bandwidth-demo/cache_demo.py --help` |

> Check each folder's README for exact usage and examples — script names and flags are documented there.

## Roadmap

Planned improvements are tracked as GitHub issues and on the project board, including GGUF file-size input, JSON output for the backup check, a three-phase option for the rack calculator, and cache-demo results from a second machine.

## License

MIT. See [LICENSE](LICENSE).

*Drafted with AI assistance; reviewed and approved by me.*
