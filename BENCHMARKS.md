# BENCHMARKS — pqblocks-crypto-deprecation

## Methodology

- **Tool**: [`bench/benchmark.py`](bench/benchmark.py)
- **Workload Sizes**: 1, 10, 100, and 1,000 sequential `check_algorithm("RSA-3072", "NIST", "2025-06-15")` queries, averaged across 5 runs per size.
- **Latency Budget Target**: `< 100 ms` per query across all tested workload sizes.

## Measured Results

Results captured directly from running `PYTHONPATH=src python3 bench/benchmark.py --sizes 1 10 100 1000` (see [`bench/BENCHMARK-SUMMARY.json`](bench/BENCHMARK-SUMMARY.json)):

| Size (queries) | Avg Latency / Query (ms) | Min (ms) | Max (ms) | Under 100 ms Target |
|---|---:|---:|---:|:---:|
| 1 | 0.02 | 0.00 | 0.09 | Yes |
| 10 | 0.00 | 0.00 | 0.01 | Yes |
| 100 | 0.01 | 0.01 | 0.01 | Yes |
| 1000 | 0.00 | 0.00 | 0.01 | Yes |

## Reproduction

```bash
PYTHONPATH=src python3 bench/benchmark.py --sizes 1 10 100 1000
```

## Interpretation & Caveats

- Because lookups operate over small static dictionaries (`< 15` entries per jurisdiction) using `date.fromisoformat`, per-query cost stays well under `0.1 ms` regardless of batch size.
- No cryptographic operations, disk I/O, or network lookups occur during queries.
