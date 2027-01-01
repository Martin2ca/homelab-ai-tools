# CPU Cache vs RAM — Access Pattern Demo

Same data, same operations, wildly different speed: sequential access lets cache lines and the prefetcher work for you; random access over data larger than cache forces constant RAM trips.

## Run
```bash
python3 cache_demo.py
```

## Example output (one run; yours will differ)
```
sequential sum                   47.6 ms
random-order sum               1432.8 ms
small list x80 (cached)          47.0 ms
Random access was ~30.1x slower than sequential here.
```

## Second machine (virtualized Linux, x86-64)

The guest reported an Intel Xeon Platinum 8573C and CPython 3.12.16.
`lscpu` was unavailable, so the cache sizes below come from `getconf`:
48 KiB L1 data, 32 KiB L1 instruction, 2 MiB L2 and 260 MiB L3.
The shared L3 figure doesn't tell us how much cache the process could use.

From this directory, run the unmodified demo in three fresh processes:

```bash
grep -m1 'model name' /proc/cpuinfo
getconf -a | grep CACHE_SIZE
python3 --version
for i in 1 2 3; do python3 cache_demo.py; done
```

| Run | Sequential (ms) | Random (ms) | Small list ×80 (ms) | Random / sequential |
| --- | ---: | ---: | ---: | ---: |
| 1 | 22.2 | 1372.4 | 20.6 | 61.8× |
| 2 | 25.0 | 1238.8 | 14.0 | 49.6× |
| 3 | 44.0 | 1318.4 | 16.7 | 30.0× |

Both full-list sums returned `7999998000000` on every run.
Run 3 came close to the 30.1× example above. In run 1, the sequential
time nearly halved compared with run 3 while the random time changed
by only about 4%. That explains most of the change in the ratio.

The random path also pays for Python indexing and a generator, whereas
the sequential path calls `sum(data)` directly. These timings alone
can't tell us how much of the gap comes from cache misses.

## Limits
Python overhead is large and results vary by CPU, cache size, and RAM. This demonstrates the pattern, it is not a benchmark score.

## License
MIT

*Drafted with AI assistance; reviewed and approved by me.*
