import re
from dataclasses import dataclass
from datetime import date
from typing import Iterable, Literal, Optional

# --- Exceptions ---


class UnknownAlgorithmError(ValueError):
    """Raised when the algorithm is not in the supported set or lacks a mapping in the jurisdiction."""


class InvalidJurisdictionError(ValueError):
    """Raised when the jurisdiction is unsupported or has no verified mappings."""


class InvalidDateError(ValueError):
    """Raised when the date is invalid (malformed, before calendar start, or beyond horizon)."""


class InvalidVersionError(ValueError):
    """Raised when the version is incompatible with the jurisdiction."""


# --- Data model ---
DeprecationStatus = Literal["acceptable", "deprecated", "disallowed", "error"]
StandardVersion = Literal[
    "SP800-131A-Rev2",
    "SP800-131A-Rev3",
    "FIPS140-2",
    "FIPS140-3",
    "BSI-TR02102-1-2026",
]


@dataclass(frozen=True)
class DeprecationResult:
    """Structured result for a cryptographic algorithm deprecation status lookup."""

    status: DeprecationStatus
    algorithm: str
    jurisdiction: str
    date: str
    source_citation: str
    standard_version: StandardVersion
    confidence: Literal["high", "medium", "low"]


# --- Constants ---
HORIZON = date(2031, 12, 31)
CALENDAR_START = date(2024, 1, 1)

SUPPORTED_ALGORITHMS = frozenset({
    "RSA-2048", "RSA-3072", "RSA-4096",
    "ECDSA-P256", "ECDH-P256", "X25519",
    "ML-KEM-512", "ML-KEM-768", "ML-KEM-1024",
    "SHA-1", "MD5",
})

SUPPORTED_JURISDICTIONS = frozenset({"NIST", "BSI"})

_DEFAULT_VERSIONS = {
    "NIST": "SP800-131A-Rev2",
    "BSI": "BSI-TR02102-1-2026",
}

_VALID_VERSIONS = {
    "NIST": frozenset({"SP800-131A-Rev2", "SP800-131A-Rev3"}),
    "BSI": frozenset({"BSI-TR02102-1-2026"}),
}

# --- Static standards tables ---
# Each entry: (boundary_date_str, status, source_citation) sorted ascending by date.
_NIST_TABLE: dict[str, list[tuple[str, DeprecationStatus, str]]] = {
    "RSA-3072": [
        ("2030-12-31", "acceptable", "NIST SP 800-131A Rev 2, Table 2"),
        ("2031-01-01", "deprecated", "NIST SP 800-131A Rev 2, Table 2; NIST IR 8547"),
    ],
    "ECDSA-P256": [
        ("2031-12-31", "acceptable", "NIST SP 800-131A Rev 2, Table 2"),
    ],
    "SHA-1": [
        ("2030-12-31", "acceptable", "NIST SP 800-131A Rev 2, Table 2"),
        ("2031-01-01", "disallowed", "NIST SP 800-131A Rev 2, Table 2"),
    ],
    "ML-KEM-768": [
        ("2031-12-31", "acceptable", "FIPS 203; NIST IR 8547"),
    ],
    "X25519": [
        ("2030-12-31", "acceptable", "NIST SP 800-131A Rev 2; SP 800-57"),
        ("2031-01-01", "deprecated", "NIST IR 8547"),
    ],
    "MD5": [
        ("2031-12-31", "disallowed", "NIST standard for MD5"),
    ],
    "ML-KEM-512": [
        ("2031-12-31", "acceptable", "FIPS 203"),
    ],
    "ML-KEM-1024": [
        ("2031-12-31", "acceptable", "FIPS 203"),
    ],
    "RSA-2048": [
        ("2030-12-31", "acceptable", "NIST standard for RSA-2048"),
        ("2031-01-01", "deprecated", "NIST SP 800-131A Rev 2; NIST IR 8547"),
    ],
    "RSA-4096": [
        ("2031-12-31", "acceptable", "NIST standard for RSA-4096"),
    ],
    "ECDH-P256": [
        ("2031-12-31", "acceptable", "NIST standard for ECDH-P256"),
    ],
}

_NIST_REV3_OVERRIDES: dict[str, list[tuple[str, DeprecationStatus, str]]] = {
    "SHA-1": [
        ("2031-12-31", "disallowed", "NIST SP 800-131A Rev 3 (IPD)"),
    ],
}

_BSI_TABLE: dict[str, list[tuple[str, DeprecationStatus, str]]] = {
    "RSA-2048": [
        ("2031-12-31", "acceptable", "BSI TR-02102-1 (2026-01)"),
    ],
    "RSA-4096": [
        ("2031-12-31", "acceptable", "BSI TR-02102-1 (2026-01)"),
    ],
    "ECDH-P256": [
        ("2030-12-31", "acceptable", "BSI TR-02102-1 (2026-01)"),
        ("2031-01-01", "deprecated", "BSI TR-02102-1 (2026-01)"),
    ],
    "X25519": [
        ("2031-12-31", "acceptable", "BSI TR-02102-1 (2026-01)"),
    ],
}

_TABLES = {
    "NIST": _NIST_TABLE,
    "BSI": _BSI_TABLE,
}


# --- Core logic ---


def _resolve_entries(
    algorithm: str,
    jurisdiction: str,
    version: str,
) -> list[tuple[str, DeprecationStatus, str]]:
    """Return boundary rows for `(algorithm, jurisdiction, version)`."""
    if jurisdiction == "NIST" and version == "SP800-131A-Rev3":
        if algorithm in _NIST_REV3_OVERRIDES:
            return _NIST_REV3_OVERRIDES[algorithm]
    return _TABLES[jurisdiction].get(algorithm, [])


def _parse_date(date_str: str) -> date:
    """Parse a YYYY-MM-DD date string. Raises InvalidDateError or ValueError."""
    if not isinstance(date_str, str):
        raise InvalidDateError(f"Date must be a string, got {type(date_str).__name__}")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
        # Distinguish syntactically malformed YYYY-MM-DD timestamps (e.g. ISO datetimes) vs non-dates
        if re.match(r"^\d{4}-\d{2}-\d{2}", date_str):
            raise ValueError(f"Malformed date: {date_str!r}")
        raise InvalidDateError(f"Invalid date: {date_str!r}")

    try:
        return date.fromisoformat(date_str)
    except ValueError as exc:
        raise ValueError(f"Malformed date: {date_str!r}") from exc


def _lookup(
    algorithm: str,
    jurisdiction: str,
    query_date: date,
    version: str,
) -> DeprecationResult:
    """Look up deprecation status from static tables of date boundaries."""
    entries = _resolve_entries(algorithm, jurisdiction, version)
    if not entries:
        raise UnknownAlgorithmError(
            f"Algorithm {algorithm!r} has no deprecation mapping under jurisdiction {jurisdiction!r}"
        )

    matched = None
    matched_date = None
    for boundary, status, citation in entries:
        boundary_date = date.fromisoformat(boundary)
        if boundary_date <= query_date:
            if matched_date is None or boundary_date > matched_date:
                matched = (boundary, status, citation)
                matched_date = boundary_date

    if matched is None:
        if query_date > HORIZON:
            raise InvalidDateError(
                f"Date {query_date.isoformat()} is beyond the query horizon of 2031-12-31"
            )
        _, status, citation = entries[0]
    else:
        _, status, citation = matched

    return DeprecationResult(
        status=status,
        algorithm=algorithm,
        jurisdiction=jurisdiction,
        date=query_date.isoformat(),
        source_citation=citation,
        standard_version=version,  # type: ignore[arg-type]
        confidence="high",
    )


def _validate_jurisdiction_version(jurisdiction: str, version: Optional[StandardVersion]) -> str:
    """Validate jurisdiction and return resolved standard version."""
    if jurisdiction not in SUPPORTED_JURISDICTIONS:
        raise InvalidJurisdictionError(f"Unsupported jurisdiction: {jurisdiction!r}")

    if version is None:
        return _DEFAULT_VERSIONS[jurisdiction]
    if version not in _VALID_VERSIONS[jurisdiction]:
        raise InvalidVersionError(
            f"Version {version!r} is not valid for jurisdiction {jurisdiction!r}"
        )
    return version


def check_algorithm(
    algorithm: str,
    jurisdiction: str,
    date: str,
    version: Optional[StandardVersion] = None,
) -> DeprecationResult:
    """Check the deprecation status of a cryptographic algorithm."""
    if algorithm is None:
        raise TypeError("algorithm must be a string, not None")

    if not isinstance(algorithm, str) or algorithm not in SUPPORTED_ALGORITHMS:
        raise UnknownAlgorithmError(f"Unknown algorithm: {algorithm!r}")

    resolved_version = _validate_jurisdiction_version(jurisdiction, version)
    query_date = _parse_date(date)

    if query_date > HORIZON:
        raise InvalidDateError(
            f"Date {query_date.isoformat()} is beyond the query horizon of 2031-12-31"
        )
    if query_date < CALENDAR_START:
        raise InvalidDateError(
            f"Date {query_date.isoformat()} is before the valid calendar start date of 2024-01-01"
        )

    return _lookup(algorithm, jurisdiction, query_date, resolved_version)


def check_algorithms(
    queries: Iterable[tuple[str, str, str]],
    version: Optional[StandardVersion] = None,
) -> list[DeprecationResult]:
    """Check multiple algorithms. Captures per-query lookup errors as status='error'."""
    results = []
    for query in queries:
        if not isinstance(query, tuple) or len(query) != 3:
            raise TypeError(f"Each query must be a 3-tuple, got {type(query).__name__}")
        algorithm, jurisdiction, date_str = query
        try:
            results.append(check_algorithm(algorithm, jurisdiction, date_str, version))
        except Exception as exc:
            results.append(DeprecationResult(
                status="error",
                algorithm=str(algorithm) if algorithm is not None else "",
                jurisdiction=str(jurisdiction) if jurisdiction is not None else "",
                date=str(date_str) if date_str is not None else "",
                source_citation=str(exc),
                standard_version=version if version else "",  # type: ignore[arg-type]
                confidence="low",
            ))
    return results


def list_algorithms(jurisdiction: str) -> list[str]:
    """List all algorithms with entries for the given jurisdiction."""
    if jurisdiction not in SUPPORTED_JURISDICTIONS:
        raise InvalidJurisdictionError(f"Unsupported jurisdiction: {jurisdiction!r}")
    return sorted(_TABLES[jurisdiction].keys())


def get_deprecation_timeline(
    algorithm: str,
    jurisdiction: str,
    version: Optional[StandardVersion] = None,
) -> list[tuple[str, DeprecationStatus]]:
    """Get the deprecation timeline for an algorithm under a jurisdiction."""
    if algorithm not in SUPPORTED_ALGORITHMS:
        raise UnknownAlgorithmError(f"Unknown algorithm: {algorithm!r}")
    resolved_version = _validate_jurisdiction_version(jurisdiction, version)
    entries = _resolve_entries(algorithm, jurisdiction, resolved_version)
    return [(boundary, status) for boundary, status, _ in entries]
