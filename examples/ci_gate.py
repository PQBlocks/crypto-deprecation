#!/usr/bin/env python3
"""CI/CD gate example for pqblocks-crypto-deprecation.

Scans a list of algorithm usages and fails (exit code 1) if any usage is
deprecated or disallowed on the target date, so a pipeline blocks the deploy.
"""
import sys

from pqblocks_crypto_deprecation import check_algorithm

# (algorithm, jurisdiction, date, where it is used)
USAGES = [
    ("RSA-3072", "NIST", "2025-06-15", "tls/session-ticket.rs"),
    ("RSA-2048", "NIST", "2025-06-15", "auth/token-signing.go"),
    ("ECDSA-P256", "NIST", "2025-06-15", "ledger/entry-signature.py"),
    ("X25519", "NIST", "2025-06-15", "mesh/key-exchange.ts"),
]

BLOCKING = {"deprecated", "disallowed"}


def main() -> int:
    blocked = []
    for algorithm, jurisdiction, date, where in USAGES:
        result = check_algorithm(algorithm, jurisdiction, date)
        line = "%-12s %-4s %s -> %-11s %s" % (
            algorithm, jurisdiction, date, result.status, where,
        )
        print(line)
        if result.status in BLOCKING:
            blocked.append((algorithm, jurisdiction, date, result.status, where))

    if blocked:
        print("")
        print("DEPLOY BLOCKED - %d usage(s) past their deprecation date:" % len(blocked))
        for algorithm, jurisdiction, date, status, where in blocked:
            print("  %s (%s) %s is %s in %s" % (algorithm, jurisdiction, date, status, where))
        return 1

    print("")
    print("DEPLOY ALLOWED - all %d usages acceptable on this date" % len(USAGES))
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
