"""pqblocks_crypto_deprecation: Cryptographic Algorithm Deprecation Calendar Engine"""

from . import core

# Import all public objects from core module
from .core import (
    UnknownAlgorithmError,
    InvalidJurisdictionError,
    InvalidDateError,
    InvalidVersionError,
    DeprecationResult,
    check_algorithm,
    check_algorithms,
    list_algorithms,
    get_deprecation_timeline,
)

__all__ = [
    "UnknownAlgorithmError",
    "InvalidJurisdictionError",
    "InvalidDateError",
    "InvalidVersionError",
    "DeprecationResult",
    "check_algorithm",
    "check_algorithms",
    "list_algorithms",
    "get_deprecation_timeline",
]

# Version of the package
__version__ = "0.1.0"