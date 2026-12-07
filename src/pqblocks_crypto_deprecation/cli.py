import argparse
import json
import sys
from pqblocks_crypto_deprecation.core import check_algorithm, UnknownAlgorithmError, InvalidJurisdictionError, InvalidDateError, InvalidVersionError, DeprecationResult

def format_result(result: DeprecationResult, json_output: bool):
    data = {
        "status": result.status,
        "algorithm": result.algorithm,
        "jurisdiction": result.jurisdiction,
        "date": result.date,
        "source_citation": result.source_citation,
        "standard_version": result.standard_version,
        "confidence": result.confidence,
    }
    if json_output:
        print(json.dumps(data))
    else:
        print(f"Algorithm: {result.algorithm} ({result.jurisdiction})")
        print(f"Date: {result.date} -> Status: {result.status.upper()}")
        print(f"Citation: {result.source_citation}")
        print(f"Version: {result.standard_version} (Confidence: {result.confidence})")


def main():
    parser = argparse.ArgumentParser(
        description="Cryptographic Algorithm Deprecation Calendar Lookup.",
        epilog="Example: pqblocks-deprecation RSA-3072 NIST 2025-06-15 --json"
    )
    parser.add_argument("algorithm", help="The algorithm identifier (e.g., RSA-3072)")
    parser.add_argument("jurisdiction", help="The jurisdiction standard (e.g., NIST, BSI)")
    parser.add_argument("date", help="The date to check (YYYY-MM-DD)")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")

    args = parser.parse_args()

    try:
        # Check algorithm, jurisdiction, date, and optional version (defaulted in core)
        result = check_algorithm(args.algorithm, args.jurisdiction, args.date, version=None)
        
        format_result(result, args.json)
        sys.exit(0)

    except UnknownAlgorithmError:
        print(f"Error: Algorithm '{args.algorithm}' is not recognized.", file=sys.stderr)
        sys.exit(1)
    except InvalidJurisdictionError:
        print(f"Error: Jurisdiction '{args.jurisdiction}' is not supported.", file=sys.stderr)
        sys.exit(1)
    except InvalidDateError:
        print(f"Error: Date '{args.date}' is outside the defined calendar bounds.", file=sys.stderr)
        sys.exit(1)
    except InvalidVersionError:
        print(f"Error: Version provided is incompatible with the standard.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()