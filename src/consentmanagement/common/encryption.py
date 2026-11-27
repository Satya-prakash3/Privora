import base64
import hashlib
import hmac
import json
from typing import Any
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from cryptography.fernet import Fernet, InvalidToken
from django.contrib.auth.hashers import check_password, make_password

from consentmanagement.common.exceptions import EncryptionError, HashingError
from consentmanagement.common.logging import get_logger

logger = get_logger("encryption")


def _get_keyring() -> dict[str, bytes]:
    """
    Expected in Django settings:
    FIELD_ENCRYPTION_KEYS = {
        "v1": "<base64-url-safe-32-byte-fernet-key>",
        "v2": "<new-base64-url-safe-32-byte-fernet-key>",
    }
    FIELD_ENCRYPTION_ACTIVE_KEY_ID = "v1"
    """
    keyring = getattr(settings, "FIELD_ENCRYPTION_KEYS", None)
    if not isinstance(keyring, dict) or not keyring:
        logger.error("FIELD_ENCRYPTION_KEYS not configured correctly.")
        raise ImproperlyConfigured("FIELD_ENCRYPTION_KEYS must be a non-empty dict.")
    return {
        kid: key.encode("utf-8") if isinstance(key, str) else key
        for kid, key in keyring.items()
    }


def _get_active_key_id(keyring: dict[str, bytes]) -> str:
    active_kid = getattr(settings, "FIELD_ENCRYPTION_ACTIVE_KEY_ID", None)
    if not active_kid or active_kid not in keyring:
        logger.error("FIELD_ENCRYPTION_ACTIVE_KEY_ID not configured correctly.")
        raise ImproperlyConfigured(
            "FIELD_ENCRYPTION_ACTIVE_KEY_ID must match a key in FIELD_ENCRYPTION_KEYS."
        )
    return active_kid


def encrypt_value(plaintext: str | None) -> str | None:
    """
    Encrypts a string using the active key ID.
    Stored format: "<key_id>:<fernet_token>"
    """
    if plaintext is None or plaintext == "":
        return plaintext

    keyring = _get_keyring()
    active_kid = _get_active_key_id(keyring)
    fernet = Fernet(keyring[active_kid])
    token = fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")
    return f"{active_kid}:{token}"


def decrypt_value(ciphertext: str | None) -> str | None:
    """
    Decrypts a "<key_id>:<fernet_token>" string using the matching key version.
    """
    if ciphertext is None or ciphertext == "":
        return ciphertext

    if ":" not in ciphertext:
        logger.error("Malformed encrypted payload: missing key version.")
        raise EncryptionError("Malformed encrypted payload: missing key version.")

    kid, token = ciphertext.split(":", 1)
    keyring = _get_keyring()
    key = keyring.get(kid)
    if not key:
        logger.error(f"Unknown encryption key version: {kid}")
        raise EncryptionError(f"Unknown encryption key version: {kid}")

    try:
        plain_bytes = Fernet(key).decrypt(token.encode("utf-8"))
        return plain_bytes.decode("utf-8")
    except InvalidToken as exc:
        logger.error("Failed to decrypt field value.")
        raise EncryptionError("Failed to decrypt field value.") from exc


def compute_blind_index(value: str | None, *, purpose: str = "lookup") -> str | None:
    """
    Produces a keyed HMAC-SHA256 hex digest for exact-match lookups.
    """
    if not value:
        return None

    hmac_key = getattr(settings, "FIELD_HMAC_KEY", None)
    if not hmac_key:
        logger.error("FIELD_HMAC_KEY must be configured.")
        raise ImproperlyConfigured("FIELD_HMAC_KEY must be configured.")

    key_bytes = hmac_key.encode("utf-8") if isinstance(hmac_key, str) else hmac_key
    normalized = value.strip().lower().encode("utf-8")
    msg = f"{purpose}:".encode("utf-8") + normalized
    return hmac.new(key_bytes, msg, hashlib.sha256).hexdigest()


def compute_sha256_hash(
    value: str | bytes,
    *,
    lowercase: bool = False,
    strip: bool = False,
) -> str:
    """
    Computes a standard SHA-256 hex digest for integrity checks.
    """
    if isinstance(value, str):
        result = value.strip() if strip else value
        prepared = result.lower() if lowercase else result
        data = prepared.encode("utf-8")
    elif isinstance(value, (bytes, bytearray, memoryview)):
        data = bytes(value)
    else:
        raise HashingError("Expected str or bytes for SHA-256 hashing.")

    return hashlib.sha256(data).hexdigest()


def canonical_json_hash(payload: Any) -> str:
    """
    Serializes a JSON-compatible object deterministically and returns its SHA-256 hash.
    """
    try:
        canonical = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        logger.error("Payload is not canonically JSON-serializable.")
        raise HashingError("Payload is not canonically JSON-serializable.") from exc

    return hashlib.sha256(canonical).hexdigest()


def compute_hmac_hash(
    value: str,
    *,
    purpose: str = "blind_index",
    secret_key: str | bytes | None = None,
    lowercase: bool = True,
    strip: bool = True,
) -> str:
    """
    Computes a keyed HMAC-SHA256 hex digest.
    """
    if not isinstance(value, str):
        raise HashingError("Expected string value for HMAC hashing.")
    if not purpose:
        raise HashingError("A non-empty purpose namespace is required.")

    raw_key = (
        secret_key
        if secret_key is not None
        else getattr(settings, "FIELD_HMAC_KEY", None)
    )
    if not raw_key:
        raise ImproperlyConfigured(
            "FIELD_HMAC_KEY must be configured for HMAC hashing."
        )

    key_bytes = raw_key.encode("utf-8") if isinstance(raw_key, str) else bytes(raw_key)

    result = value.strip() if strip else value
    normalized = result.lower() if lowercase else result

    message = f"{purpose}:{normalized}".encode("utf-8")
    return hmac.new(key_bytes, message, hashlib.sha256).hexdigest()


def verify_hmac_hash(
    value: str,
    expected_hex_digest: str,
    *,
    purpose: str = "blind_index",
    secret_key: str | bytes | None = None,
    lowercase: bool = True,
    strip: bool = True,
) -> bool:
    """Constant-time verification for HMAC digests."""
    if not expected_hex_digest:
        return False
    actual = compute_hmac_hash(
        value,
        purpose=purpose,
        secret_key=secret_key,
        lowercase=lowercase,
        strip=strip,
    )
    return hmac.compare_digest(actual, expected_hex_digest)


def hash_secret(secret: str) -> str:
    """
    Hashes passwords or secret material using Django's configured password hashers.
    """
    if not secret:
        raise HashingError("Secret value must not be empty.")
    return make_password(secret)


def verify_secret(secret: str, encoded_hash: str) -> bool:
    """Constant-time verification against a hashed password or secret."""
    if not secret or not encoded_hash:
        return False
    return check_password(secret, encoded_hash)


if __name__ == "__main__":
    encrypt_value("satya")
