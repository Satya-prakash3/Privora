import uuid
from django.db import models
from django.conf import settings

from consentmanagement.common.encryption import encrypt_value, decrypt_value


class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class EncryptedCharField(models.TextField):
    """
    Stores encrypted strings in a TextField.
    Decrypts automatically on load and encrypts on save.
    """

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value is None or value == "":
            return value

        # Check if already encrypted to avoid double-encryption
        if isinstance(value, str) and ":" in value:
            prefix = value.split(":", 1)[0]
            keyring = getattr(settings, "FIELD_ENCRYPTION_KEYS", {})
            if prefix in keyring:
                return value

        return encrypt_value(str(value))

    def from_db_value(self, value, expression, connection):
        if value is None or value == "":
            return value
        return decrypt_value(value)

    def to_python(self, value):
        if value is None or value == "" or not isinstance(value, str):
            return value

        # If it looks like an encrypted string, try to decrypt it for the Python object
        keyring = getattr(settings, "FIELD_ENCRYPTION_KEYS", {})
        if ":" in value and value.split(":", 1)[0] in keyring:
            return decrypt_value(value)

        return value
