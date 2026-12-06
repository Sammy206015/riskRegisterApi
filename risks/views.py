from django.shortcuts import render

# Create your views here.

from django.db.models import Count
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Risk, UserProfile
from .serializers import (
    RiskListSerializer,
    RiskCreateSerializer,
)
from .filters import RiskFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter


class RiskListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    
    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
    ]

    filterset_class = RiskFilter
    search_fields = ["title"]

    def get_queryset(self):
        user = self.request.user

        try:
            tenant_id = user.profile.tenant_id
        except UserProfile.DoesNotExist:
            return Risk.objects.none()

        return (
            Risk.objects.filter(department__tenant_id=tenant_id)
            .select_related("owner", "department", "category")
            .prefetch_related("controls", "processes")
            .annotate(controls_count=Count("controls", distinct=True))
            .order_by("-created_at")
        )
    

    def get_serializer_class(self):
        if self.request.method == "POST":
            return RiskCreateSerializer

        return RiskListSerializer
