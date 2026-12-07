"""Test file for pqblocks_crypto_deprecation"""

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

def test_basic_check():
    """Test basic algorithm check"""
    result = check_algorithm("RSA-3072", "NIST", "2025-06-15")
    assert result.status == "acceptable"
    assert result.algorithm == "RSA-3072"
    assert result.jurisdiction == "NIST"
    assert result.date == "2025-06-15"
    assert result.source_citation == "NIST SP 800-131A Rev 2, Table 2"
    assert result.standard_version == "SP800-131A-Rev2"
    assert result.confidence == "high"

def test_invalid_algorithm():
    """Test that unknown algorithms raise an error"""
    with pytest.raises(UnknownAlgorithmError):
        check_algorithm("FOO", "NIST", "2025-06-15")

def test_invalid_jurisdiction():
    """Test that invalid jurisdictions raise an error"""
    with pytest.raises(InvalidJurisdictionError):
        check_algorithm("RSA-3072", "FR", "2025-06-15")


def test_algorithm_ANSSI_raises_invalid_jurisdiction():
    """ANSSI is de-scoped/unsupported; check_algorithm raises InvalidJurisdictionError."""
    with pytest.raises(InvalidJurisdictionError):
        check_algorithm("RSA-3072", "ANSSI", "2025-06-15")

def test_invalid_date():
    """Test that invalid dates raise an error"""
    with pytest.raises(InvalidDateError):
        check_algorithm("RSA-3072", "NIST", "not-a-date")

def test_invalid_version():
    """Test that invalid versions raise an error"""
    with pytest.raises(InvalidVersionError):
        check_algorithm("RSA-3072", "NIST", "2025-06-15", version="INVALID")

def test_check_algorithms():
    """Test batch processing of algorithms"""
    queries = [
        ("RSA-3072", "NIST", "2025-06-15"),
        ("ECDSA-P256", "NIST", "2025-06-15"),
        ("SHA-1", "NIST", "2031-01-15")
    ]
    
    results = check_algorithms(queries)
    assert len(results) == 3
    
    # Check that we got the expected number of results
    assert len(results) == 3
    
    # Check that the first result is acceptable
    assert results[0].status == "acceptable"

def test_list_algorithms_nist():
    """Test listing algorithms for NIST jurisdiction"""
    algorithms = list_algorithms("NIST")
    assert "RSA-2048" in algorithms
    assert "ECDSA-P256" in algorithms
    assert "X25519" in algorithms

def test_list_algorithms_bsi():
    """Test listing algorithms for BSI jurisdiction"""
    algorithms = list_algorithms("BSI")
    assert "RSA-2048" in algorithms
    assert "ECDH-P256" in algorithms
    assert "X25519" in algorithms

def test_get_deprecation_timeline():
    """Test getting deprecation timeline"""
    timeline = get_deprecation_timeline("RSA-3072", "NIST")
    # Should return a list of tuples
    assert isinstance(timeline, list)
    assert len(timeline) > 0

if __name__ == "__main__":
    pytest.main()