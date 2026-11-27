from django.contrib.auth import get_user_model
from django.db import transaction

from rest_framework import serializers

from consentmanagement.apps.accounts.models import UserProfile
from .models import Tenant, TenantMembership

User = get_user_model()


class TenantRegistrationSerializer(serializers.Serializer):
    tenant_name = serializers.CharField(max_length=200)
    tenant_slug = serializers.SlugField(max_length=100)

    dpo_name = serializers.CharField(max_length=150)
    dpo_email = serializers.EmailField()
    dpo_contact = serializers.CharField(max_length=15)

    def validate_tenant_slug(self, value):
        if Tenant.objects.filter(slug__iexact=value).exists():
            raise serializers.ValidationError("Tenant with this slug already exists.")
        return value

    def validate_dpo_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("User with this email already exists.")

        return value

    @transaction.atomic
    def create(self, validated_data):

        full_name = validated_data["dpo_name"].strip()
        email = validated_data["dpo_email"]
        contact = validated_data["dpo_contact"]

        name_parts = full_name.split(maxsplit=1)

        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        tenant = Tenant.objects.create(
            name=validated_data["tenant_name"],
            slug=validated_data["tenant_slug"],
            status=Tenant.Status.ACTIVE,
        )

        user = User(
            email=email, first_name=first_name, last_name=last_name, is_active=False
        )

        user.set_unusable_password()
        user.save()

        # 3. Create DPO Profile
        profile = UserProfile.objects.create(
            user=user, display_name=full_name, contact=contact
        )

        # 4. Create Tenant Membership
        membership = TenantMembership.objects.create(
            tenant=tenant,
            user=user,
            role=TenantMembership.Role.OWNER,
            status=TenantMembership.Status.INVITED,
        )

        return {
            "tenant": tenant,
            "user": user,
            "profile": profile,
            "membership": membership,
        }
