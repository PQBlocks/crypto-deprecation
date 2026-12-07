"""Benchmark workload test: 1 / 10 / 100 / 1000 queries (latency target < 100 ms/query)."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from pqblocks_crypto_deprecation import check_algorithm


REPO_ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_SCRIPT = REPO_ROOT / "bench" / "benchmark.py"
SUMMARY_PATH = REPO_ROOT / "bench" / "BENCHMARK-SUMMARY.json"


def _run_benchmark(size: int) -> float:
    """Run `size` queries and return average latency per query in milliseconds."""
    start = time.perf_counter()
    for _ in range(size):
        check_algorithm("RSA-3072", "NIST", "2025-06-15")
    elapsed = time.perf_counter() - start
    return (elapsed / size) * 1000.0


class TestBenchmarkLatencyTarget:
    """Per-query latency must stay under 100 ms at every workload size."""

    @pytest.mark.parametrize("size", [1, 10, 100, 1000])
    def test_benchmark_latency_target(self, size: int) -> None:
        avg_ms = _run_benchmark(size)
        assert avg_ms < 100, (
            f"Query latency {avg_ms:.4f} ms exceeds target of 100 ms at size {size}"
        )

    def test_benchmark_output_file(self) -> None:
        """The benchmark script exits 0 and writes a valid BENCHMARK-SUMMARY.json."""
        env = os.environ.copy()
        src_path = str(REPO_ROOT / "src")
        existing = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = f"{src_path}{os.pathsep}{existing}" if existing else src_path

        result = subprocess.run(
            [sys.executable, str(BENCHMARK_SCRIPT), "--sizes", "1", "10", "100", "1000"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            env=env,
        )
        assert result.returncode == 0, f"Benchmark failed: {result.stderr}"
        assert SUMMARY_PATH.exists(), f"Missing summary artifact: {SUMMARY_PATH}"
        with SUMMARY_PATH.open(encoding="utf-8") as handle:
            data = json.load(handle)
        assert data["sizes"] == [1, 10, 100, 1000]
        assert data["kill_metric_ms"] == 100
        assert data["all_pass"] is True
        for size in data["sizes"]:
            assert data["queries"][str(size)] < 100, (
                f"size {size} latency {data['queries'][str(size)]} ms exceeds target"
            )

    def test_benchmark_results_markdown_exists(self) -> None:
        """bench/benchmark_results.md must exist and report all four sizes."""
        results = REPO_ROOT / "bench" / "benchmark_results.md"
        assert results.exists(), f"Missing benchmark report: {results}"
        text = results.read_text(encoding="utf-8")
        for size in ("1", "10", "100", "1000"):
            assert size in text, f"benchmark_results.md does not mention size {size}"
