"""Property-based and edge-case tests for pqblocks_crypto_deprecation."""

import pytest
from hypothesis import given, strategies as st

from pqblocks_crypto_deprecation import (
    check_algorithm,
    check_algorithms,
    list_algorithms,
    get_deprecation_timeline,
    UnknownAlgorithmError,
    InvalidJurisdictionError,
    InvalidDateError,
    InvalidVersionError,
    DeprecationResult,
)

NIST_ALGORITHMS = [
    "RSA-2048", "RSA-3072", "RSA-4096",
    "ECDSA-P256", "ECDH-P256", "X25519",
    "ML-KEM-512", "ML-KEM-768", "ML-KEM-1024",
    "SHA-1", "MD5",
]

BSI_ALGORITHMS = [
    "RSA-2048", "RSA-4096", "ECDH-P256", "X25519",
]

VALID_PAIRS = [(a, "NIST") for a in NIST_ALGORITHMS] + [(a, "BSI") for a in BSI_ALGORITHMS]

VALID_DATES = [
    "2024-01-01", "2025-01-01", "2025-06-15",
    "2030-12-31", "2031-01-01", "2031-12-31",
]

ALLOWED_STATUS = {"acceptable", "deprecated", "disallowed"}

_nist_alg = st.sampled_from(NIST_ALGORITHMS)
_pair = st.sampled_from(VALID_PAIRS)
_jur = st.sampled_from(["NIST", "BSI"])
_date = st.sampled_from(VALID_DATES)


@given(pair=_pair, date=_date)
def test_valid_pair_returns_result(pair, date):
    """Any mapped (algorithm, jurisdiction) pair on a valid date returns a DeprecationResult."""
    algorithm, jurisdiction = pair
    result = check_algorithm(algorithm, jurisdiction, date)
    assert isinstance(result, DeprecationResult)
    assert result.status in ALLOWED_STATUS


@given(algorithm=_nist_alg, date=_date)
def test_anssi_always_raises(algorithm, date):
    """ANSSI is unsupported; every query raises InvalidJurisdictionError."""
    with pytest.raises(InvalidJurisdictionError):
        check_algorithm(algorithm, "ANSSI", date)


@given(algorithm=_nist_alg, date=_date)
def test_unknown_algorithm_raises(algorithm, date):
    """An algorithm outside the supported set raises UnknownAlgorithmError."""
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm("FOO", "NIST", date)


@given(jurisdiction=_jur, date=_date)
def test_none_algorithm_raises_typeerror(jurisdiction, date):
    """None algorithm raises TypeError before value validation."""
    with pytest.raises(TypeError):
        check_algorithm(None, jurisdiction, date)


@given(pair=_pair)
def test_malformed_dates_raise_valueerror(pair):
    """Malformed / impossible dates raise ValueError (parent of InvalidDateError)."""
    algorithm, jurisdiction = pair
    for bad in ("not-a-date", "2025-13-45", "2025-02-30", "2025-06-15T12:00"):
        with pytest.raises(ValueError):
            check_algorithm(algorithm, jurisdiction, bad)


@given(pair=_pair)
def test_before_calendar_start_raises(pair):
    """Dates before 2024-01-01 raise InvalidDateError."""
    algorithm, jurisdiction = pair
    with pytest.raises(InvalidDateError):
        check_algorithm(algorithm, jurisdiction, "2023-01-01")


@given(pair=_pair)
def test_beyond_horizon_raises(pair):
    """Dates after 2031-12-31 raise InvalidDateError."""
    algorithm, jurisdiction = pair
    with pytest.raises(InvalidDateError):
        check_algorithm(algorithm, jurisdiction, "2032-01-01")


def test_boundary_2030_12_31_inclusive():
    """RSA-3072 on 2030-12-31 is acceptable (boundary is inclusive)."""
    result = check_algorithm("RSA-3072", "NIST", "2030-12-31")
    assert result.status == "acceptable"


@given(pair=_pair, date=_date)
def test_default_version_per_jurisdiction(pair, date):
    """Omitted version defaults to the jurisdiction default."""
    algorithm, jurisdiction = pair
    res = check_algorithm(algorithm, jurisdiction, date)
    expected_ver = "SP800-131A-Rev2" if jurisdiction == "NIST" else "BSI-TR02102-1-2026"
    assert res.standard_version == expected_ver


@given(algorithm=_nist_alg, date=_date)
def test_compatible_version_preserved(algorithm, date):
    """A valid explicit version is echoed back in the result."""
    r2 = check_algorithm(algorithm, "NIST", date, version="SP800-131A-Rev2")
    assert r2.standard_version == "SP800-131A-Rev2"
    r3 = check_algorithm(algorithm, "NIST", date, version="SP800-131A-Rev3")
    assert r3.standard_version == "SP800-131A-Rev3"


@given(pair=_pair, date=_date)
def test_incompatible_version_raises(pair, date):
    """A version from another jurisdiction raises InvalidVersionError."""
    algorithm, jurisdiction = pair
    wrong_ver = "BSI-TR02102-1-2026" if jurisdiction == "NIST" else "SP800-131A-Rev2"
    with pytest.raises(InvalidVersionError):
        check_algorithm(algorithm, jurisdiction, date, version=wrong_ver)


@given(pair=_pair, date=_date)
def test_result_echoes_inputs(pair, date):
    """Result algorithm/jurisdiction/date echo the query inputs."""
    algorithm, jurisdiction = pair
    result = check_algorithm(algorithm, jurisdiction, date)
    assert result.algorithm == algorithm
    assert result.jurisdiction == jurisdiction
    assert result.date == date


@given(pair=_pair, date=_date)
def test_confidence_high_for_valid(pair, date):
    """A successful lookup carries high confidence."""
    algorithm, jurisdiction = pair
    result = check_algorithm(algorithm, jurisdiction, date)
    assert result.confidence == "high"


@given(pair=_pair, date=_date)
def test_status_in_allowed_set(pair, date):
    """Status is always one of the three defined literal values."""
    algorithm, jurisdiction = pair
    result = check_algorithm(algorithm, jurisdiction, date)
    assert result.status in ALLOWED_STATUS


# ----------------------------------------------------------------------
# Deterministic edge cases and security regression guards
# ----------------------------------------------------------------------


@pytest.mark.parametrize("algorithm", ["MD5", "SHA-1", "RSA-3072", "ECDSA-P256", "ML-KEM-768"])
def test_unmapped_bsi_algorithms_raise_unknown_algorithm_error(algorithm):
    """Algorithms without a BSI table entry must raise UnknownAlgorithmError, never return acceptable."""
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm(algorithm, "BSI", "2025-06-15")


def test_sha1_nist_rev3_disallowed():
    """NIST SP 800-131A Rev 3 disallows SHA-1 across all query dates."""
    r = check_algorithm("SHA-1", "NIST", "2025-06-15", version="SP800-131A-Rev3")
    assert r.status == "disallowed"
    assert r.standard_version == "SP800-131A-Rev3"
    timeline = get_deprecation_timeline("SHA-1", "NIST", version="SP800-131A-Rev3")
    assert timeline == [("2031-12-31", "disallowed")]


def test_rsa_2048_nist_deprecation_post_2030():
    """RSA-2048 under NIST is acceptable through 2030-12-31 and deprecated from 2031-01-01."""
    assert check_algorithm("RSA-2048", "NIST", "2030-12-31").status == "acceptable"
    assert check_algorithm("RSA-2048", "NIST", "2031-01-15").status == "deprecated"


def test_algorithm_ANSSI_raises_invalid_jurisdiction():
    """ANSSI is unsupported; check_algorithm raises InvalidJurisdictionError."""
    with pytest.raises(InvalidJurisdictionError):
        check_algorithm("RSA-3072", "ANSSI", "2025-06-15")


def test_empty_algorithm_string():
    """Empty algorithm string raises UnknownAlgorithmError."""
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm("", "NIST", "2025-06-15")


def test_algorithm_with_spaces():
    """Algorithm with leading/trailing spaces raises UnknownAlgorithmError."""
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm(" RSA-3072 ", "NIST", "2025-06-15")


def test_batch_with_invalid_and_unmapped_entries():
    """Batch captures InvalidJurisdictionError and unmapped UnknownAlgorithmError as status='error'."""
    queries = [
        ("RSA-3072", "NIST", "2025-06-15"),
        ("RSA-3072", "FR", "2025-06-15"),
        ("MD5", "BSI", "2025-06-15"),
    ]
    results = check_algorithms(queries)
    assert len(results) == 3
    assert results[0].status == "acceptable"
    assert results[1].status == "error"
    assert results[1].jurisdiction == "FR"
    assert results[2].status == "error"
    assert results[2].confidence == "low"


def test_list_algorithms_nist():
    """NIST lists all algorithms with NIST mappings."""
    algorithms = list_algorithms("NIST")
    for algo in NIST_ALGORITHMS:
        assert algo in algorithms


def test_list_algorithms_bsi_excludes_nist_only():
    """BSI lists only BSI-mapped algorithms and excludes NIST-only entries."""
    algorithms = list_algorithms("BSI")
    assert algorithms == sorted(BSI_ALGORITHMS)
    assert "RSA-3072" not in algorithms


def test_get_deprecation_timeline():
    """Timeline for RSA-3072/NIST is a non-empty list of (date, status)."""
    timeline = get_deprecation_timeline("RSA-3072", "NIST")
    assert isinstance(timeline, list)
    assert len(timeline) == 2


def test_non_string_date_raises():
    """Non-string date raises InvalidDateError."""
    with pytest.raises(InvalidDateError):
        check_algorithm("RSA-3072", "NIST", 12345)  # type: ignore[arg-type]


def test_list_algorithms_unsupported_jurisdiction():
    """Unsupported jurisdiction raises InvalidJurisdictionError."""
    with pytest.raises(InvalidJurisdictionError):
        list_algorithms("FR")


def test_check_algorithms_bad_tuple():
    """Bad tuple format in check_algorithms raises TypeError."""
    with pytest.raises(TypeError):
        check_algorithms(["not", "a", "3tuple"])  # type: ignore[list-item]


def test_get_timeline_unknown_algorithm():
    """Unknown algorithm raises UnknownAlgorithmError."""
    with pytest.raises(UnknownAlgorithmError):
        get_deprecation_timeline("FOO", "NIST")


def test_get_timeline_invalid_version():
    """Invalid version raises InvalidVersionError."""
    with pytest.raises(InvalidVersionError):
        get_deprecation_timeline("RSA-3072", "NIST", version="INVALID")  # type: ignore[arg-type]


def test_get_timeline_valid_version():
    """Valid explicit version works for get_deprecation_timeline."""
    timeline = get_deprecation_timeline("RSA-3072", "NIST", version="SP800-131A-Rev2")
    assert isinstance(timeline, list)
    assert len(timeline) == 2


def test_date_between_calendar_start_and_first_boundary_returns_first_status():
    """Dates between CALENDAR_START (2024-01-01) and first boundary return the first status."""
    result = check_algorithm("RSA-3072", "NIST", "2024-06-01")
    assert result.status == "acceptable"
    assert result.confidence == "high"
    result2 = check_algorithm("RSA-3072", "NIST", "2024-01-01")
    assert result2.status == "acceptable"
