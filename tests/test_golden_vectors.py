import json
from pathlib import Path
import pytest
from pqblocks_crypto_deprecation import check_algorithm

_FIXTURES_PATH = Path(__file__).resolve().parent / "fixtures" / "golden_vectors.json"
with _FIXTURES_PATH.open("r", encoding="utf-8") as f:
    golden_instances = json.load(f)


@pytest.mark.parametrize("instance", golden_instances)
def test_golden_vectors(instance):
    """Validate each standards-derived golden vector against the lookup engine."""
    result = check_algorithm(
        instance["algorithm"],
        instance["jurisdiction"],
        instance["date"],
        version=None,
    )
    expected = instance["expected_status"]
    assert result.status == expected, f"Expected {expected}, got {result.status}"
    assert result.algorithm == instance["algorithm"]
    assert result.jurisdiction == instance["jurisdiction"]
    assert result.date == instance["date"]
    assert result.confidence == "high"
