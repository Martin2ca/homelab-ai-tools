# Homelab VM Backup Check

Read-only health check for a VM backup folder (Proxmox `*.vma*`, qcow2, etc.): newest backup age, count, size, and retention candidates. **Dry run only — deletes nothing.**

## Run
```bash
python3 backup_check.py /path/to/backups --pattern '*.vma*' --max-age-hours 26 --retention-days 14
```

## Example output
```
backups found : 2  (0.0 GB total)
newest        : vzdump-qemu-100.vma.zst  (2.0 h old)
prune candidates (>14 days): 1 file(s) — dry run, nothing deleted
OK: backup freshness within limit.
```

## Limits
Checks file timestamps only; it does not verify backup integrity. Always test restores — an untested backup is a hope, not a backup.

## License
MIT

*Drafted with AI assistance; reviewed and approved by me.*
