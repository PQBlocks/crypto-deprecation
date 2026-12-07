# Security Policy — pqblocks-crypto-deprecation

## Supported Versions

Security maintenance and vulnerability updates are provided for:

| Version | Supported | Notes |
|---|:---:|---|
| `0.1.x` | **Yes** | Stable active track. |

---

## Reporting a Vulnerability

If you identify an incorrect compliance mapping, input validation bug, or security issue in `pqblocks-crypto-deprecation`, please disclose it through:

### 1. GitHub Security Advisory (Preferred)
Open a private advisory report:
**[https://github.com/PQBlocks/crypto-deprecation/security/advisories/new](https://github.com/PQBlocks/crypto-deprecation/security/advisories/new)**

### 2. Direct Author Contact
- **Author:** Govind Dubey (`govinddubeycse+pqblocks@gmail.com`)
- **Issues:** [https://github.com/PQBlocks/crypto-deprecation/issues](https://github.com/PQBlocks/crypto-deprecation/issues)

---

## Scope

`pqblocks-crypto-deprecation` is a static-table compliance lookup engine with zero third-party runtime dependencies. It performs no cryptographic operations, stores no keys, and makes no network requests. Full architectural notes and input handling invariants are documented in [SECURITY_NOTES.md](SECURITY_NOTES.md).
