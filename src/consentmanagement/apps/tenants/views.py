from django.shortcuts import render

# Create your views here.
from django.db import IntegrityError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from .serializers import TenantRegistrationSerializer


class TenantRegistrationAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = TenantRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "message": "Validation failed",
                    "errors": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = serializer.save()

            tenant = result["tenant"]
            user = result["user"]
            profile = result["profile"]
            membership = result["membership"]

            return Response(
                {
                    "success": True,
                    "message": "Tenant registered successfully",
                    "data": {
                        "tenant": {
                            "id": str(tenant.id),
                            "name": tenant.name,
                            "slug": tenant.slug,
                            "status": tenant.status,
                        },
                        "dpo": {
                            "id": str(user.id),
                            "name": profile.display_name,
                            "email": user.email,
                            "contact": profile.contact,
                        },
                        "membership": {
                            "id": str(membership.id),
                            "role": membership.role,
                            "status": membership.status,
                        },
                    },
                },
                status=status.HTTP_201_CREATED,
            )

        except IntegrityError:
            return Response(
                {"success": False, "message": "Tenant or DPO already exists."},
                status=status.HTTP_409_CONFLICT,
            )
