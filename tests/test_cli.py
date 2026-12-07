"""Tests for the pqblocks-deprecation CLI (slice S3: algorithm jurisdiction date, --json)."""
import json
import subprocess
import sys


def _run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "pqblocks_crypto_deprecation.cli", *args],
        capture_output=True,
        text=True,
    )


def test_cli_help():
    result = _run_cli("--help")
    assert result.returncode == 0
    assert "usage" in result.stdout.lower() or "pqblocks" in result.stdout.lower()


def test_cli_valid_query():
    result = _run_cli("RSA-3072", "NIST", "2025-06-15")
    assert result.returncode == 0
    assert "acceptable" in result.stdout.lower()


def test_cli_valid_query_json():
    result = _run_cli("RSA-3072", "NIST", "2025-06-15", "--json")
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["status"] == "acceptable"
    assert data["algorithm"] == "RSA-3072"
    assert data["jurisdiction"] == "NIST"
    assert data["date"] == "2025-06-15"


def test_cli_invalid_jurisdiction():
    result = _run_cli("RSA-3072", "FR", "2025-06-15")
    assert result.returncode != 0
    assert "FR" in result.stderr or "jurisdiction" in result.stderr.lower()


def test_cli_unknown_algorithm():
    """Test that unknown algorithms trigger UnknownAlgorithmError handler."""
    result = _run_cli("FOO", "NIST", "2025-06-15")
    assert result.returncode != 0
    assert "not recognized" in result.stderr.lower() or "FOO" in result.stderr


def test_cli_invalid_date_malformed():
    """Test that malformed dates trigger InvalidDateError handler."""
    result = _run_cli("RSA-3072", "NIST", "not-a-date")
    assert result.returncode != 0
    assert "Date" in result.stderr or "outside" in result.stderr.lower() or "invalid" in result.stderr.lower()


def test_cli_invalid_date_before_horizon():
    """Test that dates beyond horizon trigger InvalidDateError handler."""
    result = _run_cli("RSA-3072", "NIST", "2032-01-01")
    assert result.returncode != 0
    assert "Date" in result.stderr or "outside" in result.stderr.lower() or "horizon" in result.stderr.lower()


def test_cli_valid_date_boundary():
    """Test boundary date 2030-12-31 returns acceptable (inclusive)."""
    result = _run_cli("RSA-3072", "NIST", "2030-12-31")
    assert result.returncode == 0
    assert "acceptable" in result.stdout.lower()


# --- Direct function tests for cli.py coverage ---
import json
import sys
from io import StringIO

import pytest

from pqblocks_crypto_deprecation.cli import format_result, main
from pqblocks_crypto_deprecation.core import DeprecationResult


def _make_result():
    return DeprecationResult(
        status="acceptable",
        algorithm="RSA-3072",
        jurisdiction="NIST",
        date="2025-06-15",
        source_citation="NIST SP 800-131A Rev 2, Table 2",
        standard_version="SP800-131A-Rev2",
        confidence="high",
    )


def test_format_result_text():
    result = _make_result()
    out = StringIO()
    old_stdout = sys.stdout
    sys.stdout = out
    try:
        format_result(result, json_output=False)
    finally:
        sys.stdout = old_stdout
    text = out.getvalue()
    assert "RSA-3072" in text
    assert "acceptable" in text.lower()  # Status is printed in UPPERCASE
    assert "NIST" in text
    assert "2025-06-15" in text


def test_format_result_json():
    result = _make_result()
    out = StringIO()
    old_stdout = sys.stdout
    sys.stdout = out
    try:
        format_result(result, json_output=True)
    finally:
        sys.stdout = old_stdout
    data = json.loads(out.getvalue())
    assert data["status"] == "acceptable"
    assert data["algorithm"] == "RSA-3072"
    assert data["jurisdiction"] == "NIST"


def _set_argv(args):
    old = sys.argv
    sys.argv = ["pqblocks-deprecation"] + args
    return old


def test_main_success_exits_zero():
    old = _set_argv(["RSA-3072", "NIST", "2025-06-15"])
    try:
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 0
    finally:
        sys.argv = old


def test_main_json_exits_zero():
    old = _set_argv(["RSA-3072", "NIST", "2025-06-15", "--json"])
    try:
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 0
    finally:
        sys.argv = old


def test_main_unknown_algorithm_exits_one():
    old = _set_argv(["FOO", "NIST", "2025-06-15"])
    try:
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1
    finally:
        sys.argv = old


def test_main_invalid_jurisdiction_exits_one():
    old = _set_argv(["RSA-3072", "FR", "2025-06-15"])
    try:
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1
    finally:
        sys.argv = old


def test_main_invalid_date_exits_one():
    old = _set_argv(["RSA-3072", "NIST", "not-a-date"])
    try:
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1
    finally:
        sys.argv = old
