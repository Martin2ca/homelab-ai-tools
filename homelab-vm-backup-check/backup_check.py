#!/usr/bin/env python3
"""Dry-run health check for a VM backup folder. Read-only: deletes nothing.

Reports, per backup file pattern: newest backup age, count, total size,
and files older than the retention window (candidates you *could* prune).
"""
import argparse, os, time
from pathlib import Path

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", help="backup folder to inspect")
    p.add_argument("--pattern", default="*.vma*", help="glob pattern, e.g. '*.vma.zst' (Proxmox) or '*.qcow2'")
    p.add_argument("--max-age-hours", type=float, default=26, help="warn if newest backup is older than this")
    p.add_argument("--retention-days", type=float, default=14, help="report files older than this as prune candidates")
    a = p.parse_args()
    folder = Path(a.folder)
    if not folder.is_dir():
        raise SystemExit(f"Not a directory: {folder}")
    now = time.time()
    files = sorted((f for f in folder.glob(a.pattern) if f.is_file()),
                   key=lambda f: f.stat().st_mtime, reverse=True)
    if not files:
        print(f"No files matching {a.pattern!r} in {folder} — NO BACKUPS FOUND.")
        return
    total_gb = sum(f.stat().st_size for f in files) / 1e9
    newest_age_h = (now - files[0].stat().st_mtime) / 3600
    old = [f for f in files if (now - f.stat().st_mtime) / 86400 > a.retention_days]
    print(f"Folder: {folder}  pattern: {a.pattern}")
    print(f"  backups found : {len(files)}  ({total_gb:.1f} GB total)")
    print(f"  newest        : {files[0].name}  ({newest_age_h:.1f} h old)")
    print(f"  oldest        : {files[-1].name}  ({(now - files[-1].stat().st_mtime) / 86400:.1f} days old)")
    print(f"  prune candidates (>{a.retention_days} days): {len(old)} file(s) — dry run, nothing deleted")
    if newest_age_h > a.max_age_hours:
        print(f"WARNING: newest backup is {newest_age_h:.1f} h old (limit {a.max_age_hours} h). Check your backup job!")
    else:
        print("OK: backup freshness within limit.")

if __name__ == "__main__":
    main()
