#!/usr/bin/env python3
"""Benchmark script for pqblocks_crypto_deprecation"""

import json
import subprocess
import sys
import time
from pathlib import Path

from pqblocks_crypto_deprecation import check_algorithm


def _run_single_query() -> float:
    """Run a single check_algorithm call and return elapsed time in seconds."""
    start = time.time()
    check_algorithm("RSA-3072", "NIST", "2025-06-15")
    end = time.time()
    return end - start


def _benchmark_size(size: int) -> dict:
    """Benchmark `size` queries and return latency stats."""
    runs = 5  # repeat 5 times for a stable average
    times = []
    for _ in range(runs):
        start = time.time()
        for _ in range(size):
            _run_single_query()
        end = time.time()
        avg_per_query = (end - start) / size
        times.append(avg_per_query * 1000)  # convert to ms
    avg_ms = sum(times) / len(times)
    min_ms = min(times)
    max_ms = max(times)
    return {
        "size": size,
        "avg_ms": round(avg_ms, 2),
        "min_ms": round(min_ms, 2),
        "max_ms": round(max_ms, 2),
        "runs": runs,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Benchmark pqblocks_crypto_deprecation query latency"
    )
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[1, 10, 100, 1000],
        help="List of query sizes to benchmark (default: 1 10 100 1000)",
    )
    args = parser.parse_args()

    results = []
    for size in args.sizes:
        result = _benchmark_size(size)
        results.append(result)
        print(f"Size {size}: avg = {result['avg_ms']:.2f} ms (min={result['min_ms']:.2f}, max={result['max_ms']:.2f}), runs={result['runs']}")

    # Write BENCHMARK-SUMMARY.json
    summary_path = Path(__file__).parent / "BENCHMARK-SUMMARY.json"
    summary_data = {
        "sizes": [r["size"] for r in results],
        "queries": {r["size"]: r["avg_ms"] for r in results},
        "kill_metric_ms": 100,
        "all_pass": all(r["avg_ms"] < 100 for r in results),
    }
    summary_path.write_text(json.dumps(summary_data, indent=2))
    print(f"\nBenchmark summary written to {summary_path}")
    print(f"All sizes under kill metric (< 100 ms/query): {summary_data['all_pass']}")

    if not summary_data["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()