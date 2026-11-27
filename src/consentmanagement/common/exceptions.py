"""
Exceptions for the common package.
"""


class CommonError(Exception):
    """Base exception for the common package."""


class EncryptionError(CommonError):
    """Raised when encryption or decryption fails."""


class HashingError(CommonError):
    """Raised when hashing configuration or input is invalid."""
