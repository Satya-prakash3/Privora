import uuid
from django.db import models
from django.db.models.functions import Lower
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from consentmanagement.apps.accounts.managers import CustomUserManager
from consentmanagement.common.models import BaseModel


class Role(BaseModel):
    """
    Role management model for defining system-wide user roles,
    permissions, and access control groupings.
    """

    name = models.CharField(max_length=100, unique=True)
    code = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Unique machine-readable identifier (e.g., admin, dpo, analyst)",
    )
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(
        default=False,
        help_text="Designates if this is a built-in protected system role.",
    )

    class Meta:
        db_table = "accounts_role"
        ordering = ["name"]

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    email = models.EmailField(unique=True)

    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)

    # Foreign key relationship for Role management
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
        help_text="Assigned role for system-wide permission and group scoping.",
    )

    email_verified_at = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = CustomUserManager()

    username = None

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = []

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="unique_lowercase_email")
        ]
        db_table = "accounts_user"

    def __str__(self):
        return self.email
