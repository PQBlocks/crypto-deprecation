# USE_CASES — pqblocks-crypto-deprecation

## Scenario 1: CI/CD Gate for Cryptographic Deprecation

**Context**: A release pipeline needs to block deployments using `RSA-3072` after the post-2030 NIST transition boundary (`2030-12-31`).

```python
from pqblocks_crypto_deprecation import check_algorithm

r = check_algorithm("RSA-3072", "NIST", "2031-01-15")
assert r.status == "deprecated"
assert r.source_citation == "NIST SP 800-131A Rev 2, Table 2; NIST IR 8547"
```

---

## Scenario 2: Multi-Jurisdiction Policy Timeline Inspection

**Context**: Compliance tooling inspects transition boundaries for `ECDH-P256` under German BSI TR-02102-1 guidelines.

```python
from pqblocks_crypto_deprecation import get_deprecation_timeline

timeline = get_deprecation_timeline("ECDH-P256", "BSI")
assert timeline == [("2030-12-31", "acceptable"), ("2031-01-01", "deprecated")]
```

---

## Scenario 3: PQC Migration Planning (`RSA-2048` vs `ML-KEM-768`)

**Context**: Planning migration from classical `RSA-2048` key establishment to `ML-KEM-768` ahead of the 2031 transition window.

```python
from pqblocks_crypto_deprecation import check_algorithm

pre = check_algorithm("RSA-2048", "NIST", "2030-12-31")
post = check_algorithm("RSA-2048", "NIST", "2031-01-15")
pqc = check_algorithm("ML-KEM-768", "NIST", "2031-01-15")

assert pre.status == "acceptable"
assert post.status == "deprecated"
assert pqc.status == "acceptable"
```

---

## Scenario 4: Audit Evidence Generation in JSON

**Context**: An audit exporter evaluates a batch of algorithm records and serializes structured citations with `dataclasses.asdict`.

```python
import dataclasses
import json
from pqblocks_crypto_deprecation import check_algorithms

results = check_algorithms([
    ("SHA-1", "NIST", "2025-06-15"),
    ("MD5", "NIST", "2025-06-15"),
    ("RSA-3072", "ANSSI", "2025-06-15"),  # Unsupported jurisdiction -> status="error"
])

payload = [dataclasses.asdict(r) for r in results]
assert payload[0]["status"] == "acceptable"
assert payload[1]["status"] == "disallowed"
assert payload[2]["status"] == "error"
print(json.dumps(payload, indent=2))
```
