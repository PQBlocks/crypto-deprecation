# TESTING — pqblocks-crypto-deprecation

## Test Execution Summary

Full test suite verification executed cleanly via pytest with branch/statement coverage enabled:

```bash
PYTHONPATH=src pytest -v --cov=pqblocks_crypto_deprecation --cov-report=term-missing
```

**Observed Result**: **117 passed, 0 failed, 0 skipped** in **1.72s**.

## Coverage Breakdown

| Module | Statements | Missed | Coverage |
|---|---|---|---|
| `src/pqblocks_crypto_deprecation/__init__.py` | 4 | 0 | **100%** |
| `src/pqblocks_crypto_deprecation/core.py` | 97 | 1 | **99%** |
| `src/pqblocks_crypto_deprecation/cli.py` | 40 | 5 | **88%** |
| **Total** | **141** | **6** | **96%** |

## Test Inventory

- [`tests/test_core.py`](tests/test_core.py): Core API contracts (`check_algorithm`, `check_algorithms`, `list_algorithms`, `get_deprecation_timeline`) and exception classes.
- [`tests/test_golden_vectors.py`](tests/test_golden_vectors.py): 12 parametrized golden vectors loaded from [`tests/fixtures/golden_vectors.json`](tests/fixtures/golden_vectors.json) (9 NIST + 3 BSI).
- [`tests/test_edge_cases.py`](tests/test_edge_cases.py): Hypothesis property-based fuzz tests across valid mapped `(algorithm, jurisdiction)` pairs, plus deterministic regression checks for unmapped BSI rejection, `SP800-131A-Rev3` SHA-1 disallowance, post-2030 `RSA-2048` deprecation, date boundaries, and mixed batch error handling.
- [`tests/test_cli.py`](tests/test_cli.py): Subprocess CLI checks (`--help`, text output, `--json`, error exit codes) and direct CLI formatting unit tests.
- [`tests/test_supported_algorithm_set_deprecation_result_four_exceptions_static_nist_bsi_tables.py`](tests/test_supported_algorithm_set_deprecation_result_four_exceptions_static_nist_bsi_tables.py): Detailed field-by-field verification of status, citations, versions, boundaries (`2030-12-31` vs `2031-01-01`), and algorithm listings.
- [`tests/test_benchmark_s5.py`](tests/test_benchmark_s5.py): Automated latency target checks (< 100 ms/query across 1, 10, 100, and 1,000 query workloads) and CLI benchmark script verification.

## Standards Golden Vectors

Because this engine performs static standards lookups rather than cryptographic primitives, NIST ACVP / Wycheproof cryptographic KATs do not apply. Correctness is anchored to the 12 primary-source vectors in `tests/fixtures/golden_vectors.json`:

- **NIST SP 800-131A Rev 2 Table 2**: `RSA-3072`, `ECDSA-P256`, `SHA-1`
- **NIST IR 8547 & FIPS 203**: `ML-KEM-768`, `X25519`
- **BSI TR-02102-1 (2026-01)**: `RSA-2048`, `RSA-4096`, `ECDH-P256`
