# CHANGELOG — pqblocks-crypto-deprecation

All notable changes to this project are documented in this file.

## [0.1.0] - 2026-11-28

### Added
- Static standards deprecation tables for NIST SP 800-131A Rev 2, NIST IR 8547, FIPS 203 (11 algorithms) and BSI TR-02102-1 (4 mapped algorithms).
- Version-aware override support for `SP800-131A-Rev3` disallowing `SHA-1` across all dates.
- Post-2030 deprecation rule for `RSA-2048` under NIST IR 8547.
- Strict rejection via `UnknownAlgorithmError` when querying algorithms without an entry under the target jurisdiction.
- Public Python API (`check_algorithm`, `check_algorithms`, `list_algorithms`, `get_deprecation_timeline`) and CLI tool (`pqblocks-deprecation`) with `--json` support.
- PEP 561 `py.typed` marker and Apache-2.0 licensing artifacts.
