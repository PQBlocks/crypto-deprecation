# EVIDENCE — pqblocks-crypto-deprecation

## Primary Standards Referenced

| Standard | Coverage | Version Identifier |
|---|---|---|
| NIST SP 800-131A Rev 2 | Deprecation rules for RSA, ECDSA, ECDH, and SHA-1 (`2030-12-31` cutoff) | `SP800-131A-Rev2` |
| NIST SP 800-131A Rev 3 (IPD) | Immediate disallowance rule for SHA-1 when explicitly requested | `SP800-131A-Rev3` |
| NIST IR 8547 (Oct 2026) | Post-quantum migration cutoff after `2030-12-31` (`RSA-2048`, `RSA-3072`, `X25519`) | `SP800-131A-Rev2` |
| FIPS 203 | ML-KEM (`ML-KEM-512`, `ML-KEM-768`, `ML-KEM-1024`) acceptable status | `SP800-131A-Rev2` |
| BSI TR-02102-1 (2026-01) | German BSI guidelines for `RSA-2048`, `RSA-4096`, `ECDH-P256`, `X25519` | `BSI-TR02102-1-2026` |

## Code Traceability Map

| Symbol | Source File | Purpose |
|---|---|---|
| `check_algorithm` | `src/pqblocks_crypto_deprecation/core.py` | Input validation, date parsing, and boundary resolution |
| `check_algorithms` | `src/pqblocks_crypto_deprecation/core.py` | Batch evaluation capturing per-query exceptions as `status="error"` |
| `list_algorithms` | `src/pqblocks_crypto_deprecation/core.py` | Sorted list of algorithms mapped for a jurisdiction |
| `get_deprecation_timeline` | `src/pqblocks_crypto_deprecation/core.py` | Ordered `(boundary_date, status)` pairs per version |
| `DeprecationResult` | `src/pqblocks_crypto_deprecation/core.py` | Immutable result dataclass carrying citations and metadata |
| `main` | `src/pqblocks_crypto_deprecation/cli.py` | `pqblocks-deprecation` console entry point |

## Golden Vectors

- `tests/fixtures/golden_vectors.json`: 12 standards-derived vectors (9 NIST + 3 BSI), validated by `tests/test_golden_vectors.py`.
