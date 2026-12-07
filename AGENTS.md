# AGENTS — pqblocks-crypto-deprecation

## Scope Boundaries

- **No Cryptography**: Do not use `pqblocks-crypto-deprecation` for key generation, signing, verification, encryption, or X.509 certificate parsing. It is strictly a static standards-table lookup engine.
- **Zero Runtime Dependencies**: Keep `dependencies = []` in `pyproject.toml`. Use only the Python standard library in `src/pqblocks_crypto_deprecation/`.
- **Not Legal Counsel**: Status verdicts reflect mapped standards tables and do not constitute formal legal or regulatory opinions.

## Installation & Public Imports

```bash
pip install git+https://github.com/PQBlocks/crypto-deprecation
```

Import from the package root rather than private submodules:

```python
from pqblocks_crypto_deprecation import (
    check_algorithm,
    check_algorithms,
    list_algorithms,
    get_deprecation_timeline,
    DeprecationResult,
    UnknownAlgorithmError,
    InvalidJurisdictionError,
    InvalidDateError,
    InvalidVersionError,
)
```

## Runtime Invariants

- **Supported Jurisdictions**: `NIST` and `BSI`. Unrecognized jurisdictions (including `ANSSI`) raise `InvalidJurisdictionError`.
- **Unmapped Jurisdiction Pairs**: Querying an algorithm without a verified entry under that jurisdiction raises `UnknownAlgorithmError` rather than falling back to `"acceptable"`.
- **Version Handling**: `NIST` defaults to `"SP800-131A-Rev2"` and accepts `"SP800-131A-Rev3"` (which disallows `SHA-1` for all dates). `BSI` accepts `"BSI-TR02102-1-2026"`.
- **Result Shape**: `DeprecationResult` has fields `status` (`"acceptable" | "deprecated" | "disallowed" | "error"`), `algorithm`, `jurisdiction`, `date`, `source_citation`, `standard_version`, and `confidence` (`"high" | "medium" | "low"`).
- **Batch Error Capture**: `check_algorithms()` catches per-query lookup exceptions and returns `DeprecationResult` entries with `status="error"` and `confidence="low"`.
