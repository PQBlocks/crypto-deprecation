#!/usr/bin/env python3
"""Basic deprecation-status query example for pqblocks-crypto-deprecation.

Runs three queries against the static standards tables and prints each result.
"""
from pqblocks_crypto_deprecation import check_algorithm


def main() -> None:
    # RSA-3072 is acceptable today under NIST SP 800-131A Rev 2
    r = check_algorithm("RSA-3072", "NIST", "2025-06-15")
    assert r.status == "acceptable", r
    assert r.standard_version == "SP800-131A-Rev2", r
    print("RSA-3072 @ 2025-06-15 (NIST):", r.status, "-", r.source_citation)

    # After 2030-12-31 RSA-3072 becomes deprecated
    r = check_algorithm("RSA-3072", "NIST", "2031-01-15")
    assert r.status == "deprecated", r
    print("RSA-3072 @ 2031-01-15 (NIST):", r.status, "-", r.source_citation)

    # BSI jurisdiction has its own table
    r = check_algorithm("RSA-2048", "BSI", "2025-01-01")
    assert r.status == "acceptable", r
    print("RSA-2048 @ 2025-01-01 (BSI):", r.status, "-", r.source_citation)

    print("OK")


if __name__ == "__main__":
    main()
