import pytest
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

# Helper to compare DeprecationResult fields
def assert_deprecation_result_equal(actual, expected):
    assert actual.status == expected["status"]
    assert actual.algorithm == expected["algorithm"]
    assert actual.jurisdiction == expected["jurisdiction"]
    assert actual.date == expected["date"]
    assert actual.source_citation == expected["source_citation"]
    assert actual.standard_version == expected["standard_version"]
    assert actual.confidence == expected["confidence"]

# ----------------------------------------------------------------------
# Happy path tests (valid inputs)
# ----------------------------------------------------------------------
def test_rsa_3072_nist_acceptable():
    result = check_algorithm("RSA-3072", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "RSA-3072",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST SP 800-131A Rev 2, Table 2",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_rsa_3072_nist_deprecated():
    result = check_algorithm("RSA-3072", "NIST", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "deprecated",
            "algorithm": "RSA-3072",
            "jurisdiction": "NIST",
            "date": "2031-01-15",
            "source_citation": "NIST SP 800-131A Rev 2, Table 2; NIST IR 8547",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ecdsa_p256_nist_acceptable():
    result = check_algorithm("ECDSA-P256", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ECDSA-P256",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST SP 800-131A Rev 2, Table 2",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_sha1_nist_acceptable():
    result = check_algorithm("SHA-1", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "SHA-1",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST SP 800-131A Rev 2, Table 2",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_sha1_nist_disallowed():
    result = check_algorithm("SHA-1", "NIST", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "disallowed",
            "algorithm": "SHA-1",
            "jurisdiction": "NIST",
            "date": "2031-01-15",
            "source_citation": "NIST SP 800-131A Rev 2, Table 2",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ml_kem_768_nist_acceptable():
    result = check_algorithm("ML-KEM-768", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ML-KEM-768",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "FIPS 203; NIST IR 8547",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ml_kem_768_nist_acceptable_later():
    result = check_algorithm("ML-KEM-768", "NIST", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ML-KEM-768",
            "jurisdiction": "NIST",
            "date": "2031-01-15",
            "source_citation": "FIPS 203; NIST IR 8547",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_x25519_nist_acceptable():
    result = check_algorithm("X25519", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "X25519",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST SP 800-131A Rev 2; SP 800-57",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_x25519_nist_deprecated():
    result = check_algorithm("X25519", "NIST", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "deprecated",
            "algorithm": "X25519",
            "jurisdiction": "NIST",
            "date": "2031-01-15",
            "source_citation": "NIST IR 8547",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_rsa_2048_bsi_acceptable():
    result = check_algorithm("RSA-2048", "BSI", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "RSA-2048",
            "jurisdiction": "BSI",
            "date": "2025-06-15",
            "source_citation": "BSI TR-02102-1 (2026-01)",
            "standard_version": "BSI-TR02102-1-2026",
            "confidence": "high",
        },
    )

def test_rsa_4096_bsi_acceptable():
    result = check_algorithm("RSA-4096", "BSI", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "RSA-4096",
            "jurisdiction": "BSI",
            "date": "2031-01-15",
            "source_citation": "BSI TR-02102-1 (2026-01)",
            "standard_version": "BSI-TR02102-1-2026",
            "confidence": "high",
        },
    )

def test_ecdh_p256_bsi_deprecated():
    result = check_algorithm("ECDH-P256", "BSI", "2031-01-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "deprecated",
            "algorithm": "ECDH-P256",
            "jurisdiction": "BSI",
            "date": "2031-01-15",
            "source_citation": "BSI TR-02102-1 (2026-01)",
            "standard_version": "BSI-TR02102-1-2026",
            "confidence": "high",
        },
    )

# ----------------------------------------------------------------------
# Exception tests
# ----------------------------------------------------------------------
def test_unknown_algorithm():
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm("FOO", "NIST", "2025-06-15")

def test_invalid_jurisdiction():
    with pytest.raises(InvalidJurisdictionError):
        check_algorithm("RSA-3072", "FR", "2025-06-15")

def test_invalid_date():
    with pytest.raises(InvalidDateError):
        check_algorithm("RSA-3072", "NIST", "not-a-date")

def test_invalid_version():
    with pytest.raises(InvalidVersionError):
        check_algorithm("RSA-3072", "NIST", "2025-06-15", version="INVALID")

def test_none_algorithm_type_error():
    with pytest.raises(TypeError):
        check_algorithm(None, "NIST", "2025-06-15")

def test_empty_algorithm_string():
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm("", "NIST", "2025-06-15")

def test_malformed_date():
    with pytest.raises(ValueError):
        check_algorithm("RSA-3072", "NIST", "2025-06-15T12:00")

def test_incompatible_version():
    with pytest.raises(InvalidVersionError):
        check_algorithm("RSA-3072", "NIST", "2025-06-15", version="BSI-TR02102-1-2026")

def test_compatible_version():
    # Should work with compatible version
    result = check_algorithm("RSA-3072", "NIST", "2025-06-15", version="SP800-131A-Rev2")
    assert result.standard_version == "SP800-131A-Rev2"

def test_omitted_version_default():
    # Default version should be latest for NIST
    result = check_algorithm("RSA-3072", "NIST", "2025-06-15")
    # Default is SP800-131A-Rev2 (spec Section 2 parameter policy:
    # "default per jurisdiction: NIST -> SP800-131A-Rev2"; edge-case ledger
    # row "Omitted version default": standard_version == 'SP800-131A-Rev2')
    assert result.standard_version == "SP800-131A-Rev2"

def test_batch_processing():
    queries = [
        ("RSA-3072", "NIST", "2025-06-15"),
        ("ECDSA-P256", "NIST", "2025-06-15"),
        ("SHA-1", "NIST", "2031-01-15"),
    ]
    results = check_algorithms(queries)
    assert len(results) == 3
    assert results[0].status == "acceptable"
    assert results[1].status == "acceptable"
    assert results[2].status == "disallowed"

def test_batch_with_invalid_entry():
    queries = [
        ("RSA-3072", "NIST", "2025-06-15"),
        ("RSA-3072", "FR", "2025-06-15"),
    ]
    results = check_algorithms(queries)
    assert len(results) == 2
    assert results[0].status == "acceptable"
    assert results[1].status == "error"
    # The error status should have jurisdiction set to the invalid one
    assert results[1].jurisdiction == "FR"
    assert results[1].status == "error"

def test_list_algorithms_nist():
    algorithms = list_algorithms("NIST")
    # Should include the algorithms that have NIST mappings
    assert "RSA-2048" in algorithms
    assert "RSA-3072" in algorithms
    assert "RSA-4096" in algorithms
    assert "ECDSA-P256" in algorithms
    assert "ECDH-P256" in algorithms
    assert "X25519" in algorithms
    assert "ML-KEM-512" in algorithms
    assert "ML-KEM-768" in algorithms
    assert "ML-KEM-1024" in algorithms
    assert "SHA-1" in algorithms
    assert "MD5" in algorithms

def test_list_algorithms_bsi():
    algorithms = list_algorithms("BSI")
    assert "RSA-2048" in algorithms
    assert "RSA-4096" in algorithms
    assert "ECDH-P256" in algorithms
    # Ensure NIST algorithms are not listed for BSI
    assert "RSA-3072" not in algorithms

def test_get_deprecation_timeline():
    timeline = get_deprecation_timeline("RSA-3072", "NIST")
    assert isinstance(timeline, list)
    assert len(timeline) > 0

# ----------------------------------------------------------------------
# Edge case: boundaries and horizon
# ----------------------------------------------------------------------
def test_boundary_inclusive_2030_12_31():
    result = check_algorithm("RSA-3072", "NIST", "2030-12-31")
    assert result.status == "acceptable"

def test_boundary_2031_01_01():
    result = check_algorithm("RSA-3072", "NIST", "2031-01-01")
    assert result.status == "deprecated"

def test_date_before_earliest_boundary():
    with pytest.raises(InvalidDateError):
        check_algorithm("RSA-3072", "NIST", "2023-01-01")

def test_date_beyond_horizon():
    with pytest.raises(InvalidDateError):
        check_algorithm("RSA-3072", "NIST", "2032-01-01")

def test_malformed_date_format():
    with pytest.raises(ValueError):
        check_algorithm("RSA-3072", "NIST", "2025-13-45")

def test_algorithm_with_spaces():
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm(" RSA-3072 ", "NIST", "2025-06-15")

# ----------------------------------------------------------------------
# NIST algorithms with non-placeholder citations (updated from SUPERVISOR-NOTE)
# ----------------------------------------------------------------------
def test_md5_nist_disallowed():
    result = check_algorithm("MD5", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "disallowed",
            "algorithm": "MD5",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST standard for MD5",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ml_kem_512_nist_acceptable():
    result = check_algorithm("ML-KEM-512", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ML-KEM-512",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "FIPS 203",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ml_kem_1024_nist_acceptable():
    result = check_algorithm("ML-KEM-1024", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ML-KEM-1024",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "FIPS 203",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_rsa_2048_nist_acceptable():
    result = check_algorithm("RSA-2048", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "RSA-2048",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST standard for RSA-2048",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_rsa_4096_nist_acceptable():
    result = check_algorithm("RSA-4096", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "RSA-4096",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST standard for RSA-4096",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )

def test_ecdh_p256_nist_acceptable():
    result = check_algorithm("ECDH-P256", "NIST", "2025-06-15")
    assert_deprecation_result_equal(
        result,
        {
            "status": "acceptable",
            "algorithm": "ECDH-P256",
            "jurisdiction": "NIST",
            "date": "2025-06-15",
            "source_citation": "NIST standard for ECDH-P256",
            "standard_version": "SP800-131A-Rev2",
            "confidence": "high",
        },
    )