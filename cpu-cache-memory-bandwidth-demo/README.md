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

## Limits
Python overhead is large and results vary by CPU, cache size, and RAM. This demonstrates the pattern, it is not a benchmark score.

## License
MIT

*Drafted with AI assistance; reviewed and approved by me.*
