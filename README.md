# pqblocks-crypto-deprecation

[![Status: Stable](https://img.shields.io/badge/status-Stable-059669.svg)](https://pqblocks.github.io)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python: >=3.10](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/PQBlocks/crypto-deprecation)
[![CI](https://github.com/PQBlocks/crypto-deprecation/actions/workflows/ci.yml/badge.svg)](https://github.com/PQBlocks/crypto-deprecation/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pqblocks-crypto-deprecation.svg)](https://pypi.org/project/pqblocks-crypto-deprecation/)
[![Docs](https://img.shields.io/badge/docs-pqblocks.github.io-0f172a.svg)](https://pqblocks.github.io/packages/crypto-deprecation/)

A deterministic, zero-dependency cryptographic algorithm deprecation calendar engine. Given an `(algorithm, jurisdiction, date)` tuple, `pqblocks-crypto-deprecation` returns the compliance status (`acceptable`, `deprecated`, or `disallowed`) under published **NIST** and **BSI** standards along with exact primary-source citations.

Part of the **PQBlocks** post-quantum readiness suite. Maintained by **Govind Dubey** ([@MrGovindDubey](https://github.com/MrGovindDubey)) and The PQBlocks Authors under the Apache-2.0 license.

> **Scope Note**: This library performs static standards lookups only—it performs no cryptographic operations (no key generation, signing, encapsulation, or TLS parsing) and is not a FIPS 140-3 / CMVP validated cryptographic module.

---

## Quickstart

```python
from pqblocks_crypto_deprecation import check_algorithm

# Evaluate RSA-3072 before and after the NIST SP 800-131A / NIST IR 8547 transition boundary
current = check_algorithm("RSA-3072", "NIST", "2025-06-15")
future = check_algorithm("RSA-3072", "NIST", "2031-01-15")

print(f"{current.algorithm} @ {current.date}: {current.status} ({current.source_citation})")
print(f"{future.algorithm} @ {future.date}: {future.status} ({future.source_citation})")
```

---

## Architecture & Lookup Pipeline

```mermaid
flowchart TD
    subgraph Input["Caller Inputs"]
        Q["Query Tuple: algorithm, jurisdiction, date, version"]
    end

    subgraph Guard["Validation & Boundary Layer"]
        V1["Algorithm Check (SUPPORTED_ALGORITHMS)"]
        V2["Jurisdiction Check (NIST / BSI)"]
        V3["Version Check (SP800-131A-Rev2/3, BSI-TR02102-1-2026)"]
        V4["Date Range Guard (2024-01-01 to 2031-12-31)"]
    end

    subgraph Engine["Standards Table Resolver"]
        T1["NIST Table (11 Algorithms + Rev 3 Overrides)"]
        T2["BSI TR-02102-1 Table (4 Mapped Algorithms)"]
        Match["Latest Boundary <= Query Date"]
    end

    subgraph Output["Structured Result & Exceptions"]
        Res["DeprecationResult (status, citation, version, confidence)"]
        Err["Typed Errors (UnknownAlgorithm, InvalidJurisdiction, InvalidDate, InvalidVersion)"]
    end

    Q --> Guard
    V1 & V2 & V3 & V4 -->|"Invalid"| Err
    Guard -->|"Valid"| Engine
    T1 & T2 --> Match
    Match -->|"No Mapping in Jurisdiction"| Err
    Match -->|"Matched Row"| Res
```

### CI/CD Compliance Gate Interaction

```mermaid
sequenceDiagram
    autonumber
    participant CI as CI/CD Pipeline
    participant Engine as pqblocks-crypto-deprecation
    participant Tables as Standards Tables (NIST / BSI)

    CI->>Engine: check_algorithms(discovered_usages)
    loop Each Algorithm Usage
        Engine->>Tables: Resolve (algorithm, jurisdiction, target_date)
        alt Acceptable Before Boundary
            Tables-->>Engine: status="acceptable"
        else Past Transition Boundary
            Tables-->>Engine: status="deprecated" / "disallowed"
        else Unmapped / Invalid Query
            Engine-->>Engine: Capture as status="error"
        end
    end
    Engine-->>CI: list[DeprecationResult] with citations
    Note over CI: Block deploy if any usage is deprecated or disallowed
```

---

## Key Features

- **Authoritative Primary Citations**: Every lookup carries exact source references to NIST SP 800-131A Rev 2, NIST SP 800-131A Rev 3 (IPD), NIST IR 8547, FIPS 203, and BSI TR-02102-1 (2026-01).
- **Strict Failure Semantics**: Unmapped algorithm/jurisdiction combinations (e.g. `MD5` under `BSI`), unsupported jurisdictions (e.g. `ANSSI`), and out-of-horizon dates raise explicit typed exceptions—never silent false `"acceptable"` results.
- **Version-Pinned Lookup**: Defaults to `SP800-131A-Rev2` for NIST and `BSI-TR02102-1-2026` for BSI, with explicit opt-in for `SP800-131A-Rev3` (disallowing `SHA-1` across all dates).
- **Zero Runtime Dependencies**: Pure Python standard library (`dataclasses`, `datetime`, `re`, `typing`); thread-safe and deterministic with sub-millisecond query latency.

---

## Installation

**PyPI:** [https://pypi.org/project/pqblocks-crypto-deprecation/](https://pypi.org/project/pqblocks-crypto-deprecation/) · **Docs:** [https://pqblocks.github.io/packages/crypto-deprecation/](https://pqblocks.github.io/packages/crypto-deprecation/)

Install from source (Python 3.10+):

```bash
git clone https://github.com/PQBlocks/crypto-deprecation.git
cd crypto-deprecation
pip install .
```

Or install directly via pip from GitHub:

```bash
pip install git+https://github.com/PQBlocks/crypto-deprecation
```

---

## Command-Line Interface (`pqblocks-deprecation`)

The console script `pqblocks-deprecation` provides both human-readable text output and structured JSON output for shell scripts and CI jobs:

```bash
# Human-readable output
pqblocks-deprecation RSA-3072 NIST 2031-06-15

# Structured JSON output
pqblocks-deprecation RSA-3072 NIST 2025-06-15 --json
```

Example JSON output:

```json
{
  "status": "acceptable",
  "algorithm": "RSA-3072",
  "jurisdiction": "NIST",
  "date": "2025-06-15",
  "source_citation": "NIST SP 800-131A Rev 2, Table 2",
  "standard_version": "SP800-131A-Rev2",
  "confidence": "high"
}
```

---

## API Reference

| Function | Signature | Returns | Raises |
|---|---|---|---|
| `check_algorithm` | `(algorithm: str, jurisdiction: str, date: str, version: StandardVersion \| None = None)` | `DeprecationResult` | `UnknownAlgorithmError`, `InvalidJurisdictionError`, `InvalidDateError`, `InvalidVersionError`, `TypeError` (`None` algorithm), `ValueError` (malformed date) |
| `check_algorithms` | `(queries: Iterable[tuple[str, str, str]], version=None)` | `list[DeprecationResult]` (bad entries record `status="error"`) | `TypeError` on non-3-tuple input |
| `list_algorithms` | `(jurisdiction: str)` | Sorted `list[str]` of mapped algorithms | `InvalidJurisdictionError` |
| `get_deprecation_timeline` | `(algorithm: str, jurisdiction: str, version=None)` | `list[tuple[str, DeprecationStatus]]` | `UnknownAlgorithmError`, `InvalidJurisdictionError`, `InvalidVersionError` |

### Supported Coverage

* **NIST Algorithms (11)**: `RSA-2048`, `RSA-3072`, `RSA-4096`, `ECDSA-P256`, `ECDH-P256`, `X25519`, `ML-KEM-512`, `ML-KEM-768`, `ML-KEM-1024`, `SHA-1`, `MD5`
* **BSI Algorithms (4)**: `RSA-2048`, `RSA-4096`, `ECDH-P256`, `X25519`
* **Query Window**: `2024-01-01` through `2031-12-31` inclusive

---

## Limitations

- Jurisdictions outside `NIST` and `BSI` (such as `ANSSI`) are explicitly unsupported and raise `InvalidJurisdictionError`.
- Querying algorithms that do not have an entry under a given jurisdiction (for example `MD5` under `BSI`) raises `UnknownAlgorithmError`.
- Dates earlier than `2024-01-01` or later than `2031-12-31` raise `InvalidDateError`.
- This tool provides status metadata from standards tables; it does not parse X.509 certificates, validate keys, or constitute a legal compliance opinion.

---

## Security Notes & Verification

- Full verification evidence: **[VERIFICATION_REPORT.md](VERIFICATION_REPORT.md)** and **[TESTING.md](TESTING.md)** (117 pytest tests passing, 96% coverage).
- Performance metrics: **[BENCHMARKS.md](BENCHMARKS.md)** (~0.01 ms per query across 1–1,000 query workloads).
- Threat model & boundary invariants: **[SECURITY_NOTES.md](SECURITY_NOTES.md)** and **[SECURITY.md](SECURITY.md)**.

---

## Author & Maintainers

- **Govind Dubey** ([govinddubeycse+pqblocks@gmail.com](mailto:govinddubeycse+pqblocks@gmail.com)) — [@MrGovindDubey](https://github.com/MrGovindDubey)
- **The PQBlocks Authors** ([https://github.com/PQBlocks](https://github.com/PQBlocks))

---

## License

Licensed under the Apache License, Version 2.0. See **[LICENSE](LICENSE)** and **[NOTICE](NOTICE)**.
