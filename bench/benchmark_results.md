# Benchmark Results — Query Latency at 4 Sizes

**Latency Target**: < 100 ms per query

## Results

| Size (queries) | Avg latency/query (ms) | Min (ms) | Max (ms) |
|----------------|------------------------|----------|----------|
| 1              | 0.02                   | 0.00     | 0.09     |
| 10             | 0.00                   | 0.00     | 0.01     |
| 100            | 0.01                   | 0.01     | 0.01     |
| 1000           | 0.00                   | 0.00     | 0.01     |

## Summary

All benchmark sizes operate well below the 100 ms per-query threshold using pure-Python dictionary lookup and ISO date comparison (`date.fromisoformat`).

## Reproduction

```text
$ PYTHONPATH=src python3 bench/benchmark.py --sizes 1 10 100 1000
Size 1: avg = 0.02 ms (min=0.00, max=0.09), runs=5
Size 10: avg = 0.00 ms (min=0.00, max=0.01), runs=5
Size 100: avg = 0.01 ms (min=0.01, max=0.01), runs=5
Size 1000: avg = 0.00 ms (min=0.00, max=0.01), runs=5

All sizes under kill metric (< 100 ms/query): True
```
