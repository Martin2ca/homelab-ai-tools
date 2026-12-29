#!/usr/bin/env python3
"""Why cache matters: sequential vs random access over a large list.

Sequential access lets the CPU prefetcher and cache lines work for you;
random access over data bigger than cache forces frequent RAM trips.
Results vary a lot by CPU, RAM, and Python overhead — this shows the
pattern, not a benchmark score.
"""
import random, time

def timed(label, fn):
    t0 = time.perf_counter(); total = fn(); dt = time.perf_counter() - t0
    print(f"{label:<28} {dt * 1000:8.1f} ms   (checksum {total})")
    return dt

def main() -> None:
    n = 4_000_000  # ~32 MB of pointers; bigger than most L2, around L3 size
    data = list(range(n))
    idx = list(range(n)); random.Random(42).shuffle(idx)
    print(f"List size: {n:,} elements\n")
    seq = timed("sequential sum", lambda: sum(data))
    rnd = timed("random-order sum", lambda: sum(data[i] for i in idx))
    small = data[:50_000]  # fits in cache
    reps = n // len(small)
    cache = timed("small list x80 (cached)", lambda: sum(sum(small) for _ in range(reps)))
    print(f"\nRandom access was ~{rnd / seq:.1f}x slower than sequential here.")
    print("Same data, same operations — only the access pattern changed.")
    print("That gap is cache lines, prefetching, and RAM latency at work.")

if __name__ == "__main__":
    main()
