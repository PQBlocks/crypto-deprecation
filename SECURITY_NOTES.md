# SECURITY_NOTES — pqblocks-crypto-deprecation

## Security Posture

`pqblocks-crypto-deprecation` provides deterministic date-boundary compliance lookups for cryptographic algorithms against static NIST and BSI reference tables. It helps CI/CD gates and migration planners catch deprecated or disallowed primitives before deployment deadlines.

### Explicit Non-Goals
- Does not store, process, or protect cryptographic keys.
- Does not perform encryption, signatures, hashing, or TLS handshakes.
- Does not parse ASN.1 structures, X.509 certificates, or network streams.
- Is not a FIPS 140-3 or CMVP validated module.

## Input Validation & Failure Handling

| Input Class | Validation Check | Behavior on Invalid Input |
|---|---|---|
| `None` algorithm | Explicit type check first | Raises `TypeError` |
| Unknown algorithm | Not in `SUPPORTED_ALGORITHMS` | Raises `UnknownAlgorithmError` |
| Unmapped `(algorithm, jurisdiction)` | Missing row in jurisdiction table | Raises `UnknownAlgorithmError` |
| Unsupported jurisdiction | Not in `{"NIST", "BSI"}` | Raises `InvalidJurisdictionError` |
| Malformed date string | `YYYY-MM-DD` regex & ISO calendar parsing | Raises `ValueError` or `InvalidDateError` |
| Out-of-bounds date | Before `2024-01-01` or after `2031-12-31` | Raises `InvalidDateError` |
| Incompatible version | Version invalid for selected jurisdiction | Raises `InvalidVersionError` |

All validation exceptions are strongly typed subclasses of `ValueError` (except `None` algorithm raising `TypeError`), preventing uncaught crashes or silent fallback to `"acceptable"`.

## Supply Chain & Dependency Surface

| Scope | Dependencies | Notes |
|---|---|---|
| Runtime | **None** | Pure Python stdlib (`re`, `dataclasses`, `datetime`, `typing`, `argparse`, `json`) |
| Test / Dev | `pytest`, `hypothesis`, `pytest-cov` | Dev-only; not shipped in runtime distributions |

## Timing, State & Resource Limits

- **Determinism & Thread Safety**: Lookup tables are immutable module-level dicts and tuples; `DeprecationResult` is `@dataclass(frozen=True)`. Concurrent lookups share no mutable state.
- **No Secret Handling**: No secret data enters the API; zeroization and CSPRNG guarantees do not apply.
- **Constant-Time Note**: Date parsing via `date.fromisoformat` and table iteration are not constant-time, as all inputs (`algorithm`, `jurisdiction`, `date`) are public configuration metadata.
- **Memory & I/O**: Static tables occupy under 4 KB in memory; zero disk writes, subprocess calls, or network sockets exist in library code.
