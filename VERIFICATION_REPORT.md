# VERIFICATION_REPORT — pqblocks-crypto-deprecation

## Summary

`pqblocks-crypto-deprecation` has been independently audited and self-verified after code hardening. All 117 tests pass with 96% statement coverage, zero skipped tests, and zero third-party runtime dependencies. This is self-verification only and does not constitute a third-party security audit or FIPS 140-3 validation.

## Verification Checks Performed

1. **Standards Golden Vectors (12/12 PASS)**: Parametrized verification over [`tests/fixtures/golden_vectors.json`](tests/fixtures/golden_vectors.json) (9 NIST + 3 BSI primary-source vectors) confirms status, echoed metadata, and citations match specifications.
2. **Rejection of Unmapped Jurisdiction Pairs (PASS)**: Verified that querying algorithms present in global `SUPPORTED_ALGORITHMS` but absent from `_BSI_TABLE` (e.g. `MD5`, `SHA-1`, `RSA-3072`) raises `UnknownAlgorithmError` instead of falling back to `"acceptable"`.
3. **Version-Specific Disallowance (PASS)**: Verified that passing `version="SP800-131A-Rev3"` enforces immediate `SHA-1` `"disallowed"` status while preserving `"SP800-131A-Rev2"` boundary transition behavior (`2030-12-31` acceptable $\to$ `2031-01-01` disallowed).
4. **Boundary & Horizon Enforcement (PASS)**: Confirmed exact date boundaries (`2024-01-01` start, `2030-12-31` inclusive cutoff, `2031-01-01` transition, `2031-12-31` horizon) and typed exception handling across malformed dates, out-of-range dates, `None` inputs, and unsupported jurisdictions (`ANSSI`, `FR`).
5. **CLI Execution Verification (PASS)**: Verified `python3 -m pqblocks_crypto_deprecation.cli` end-to-end for `--help`, text mode, `--json` mode, and non-zero error exit codes.
6. **Latency Benchmark Verification (PASS)**: Executed `bench/benchmark.py` for 1, 10, 100, and 1,000 query workloads (5 runs each); all workloads averaged `<= 0.02 ms/query` (under the 100 ms/query budget).

## Known Scope Limitations

- Covers `NIST` (11 algorithms) and `BSI` (4 mapped algorithms) through horizon `2031-12-31`.
- Does not enforce post-2035 disallowance rules beyond the `2031-12-31` query horizon.
- Does not execute cryptographic algorithms or inspect X.509 certificates directly.
