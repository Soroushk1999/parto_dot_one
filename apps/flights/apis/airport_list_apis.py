import logging
from django.db import models
from django_filters.rest_framework import DjangoFilterBackend, FilterSet, CharFilter, NumberFilter
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import OrderingFilter

from apps.flights.models import Airport, FlightSearch
from apps.flights.serializers import (
    AirportSerializer,
    FlightSearchSerializer,
    FlightResultSerializer,
)
from apps.integrations.partocrs.client import PartoCRSClient

logger = logging.getLogger(__name__)


class AirportListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        search = request.query_params.get("search")
        queryset = Airport.objects.all()

        if search:
            queryset = queryset.filter(
                models.Q(iata_code__icontains=search)
                | models.Q(name__icontains=search)
                | models.Q(city__icontains=search)
            )[:10]

        serializer = AirportSerializer(queryset, many=True)
        return Response(serializer.data)
