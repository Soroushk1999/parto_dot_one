import logging
from django.db import models
from django_filters.rest_framework import DjangoFilterBackend, FilterSet, CharFilter, NumberFilter
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import OrderingFilter

from apps.flights.apis.filters import FlightSearchFilter
from apps.flights.models import Airport, FlightSearch
from apps.flights.serializers import (
    AirportSerializer,
    FlightSearchSerializer,
    FlightResultSerializer,
)
from apps.integrations.partocrs.client import PartoCRSClient
from core.pagination import StandardResultsSetPagination


logger = logging.getLogger(__name__)


class FlightSearchAPIView(APIView):
    permission_classes = [AllowAny]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = FlightSearchFilter
    ordering_fields = ['price', 'duration', 'departure_time']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.partocrs_client = PartoCRSClient()

    def post(self, request):
        """Search flights using PartoCRS API"""
        serializer = FlightSearchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        search_params = serializer.validated_data

        # Save history for logged-in users
        if request.user.is_authenticated:
            self._save_search_history(request.user, search_params)

        try:
            # Call PartoCRS API
            results = self.partocrs_client.search_flights(
                origin=search_params['origin'],
                destination=search_params['destination'],
                departure_date=search_params['departure_date'],
                return_date=search_params.get('return_date'),
                adults=search_params['adults'],
                children=search_params['children'],
                infants=search_params['infants'],
                cabin_class=search_params['cabin_class']
            )

            formatted_results = self._format_flight_results(results)

            # Filtering with DjangoFilterBackend
            queryset = formatted_results  # list of dicts
            # Convert list to pseudo-queryset for filtering if needed
            # Or filter manually here based on min_price/max_price, airlines, stops

            # Ordering
            sort_by = request.query_params.get('ordering')
            sorted_results = self._apply_sorting(formatted_results, sort_by)

            # Pagination
            paginator = self.pagination_class()
            page = paginator.paginate_queryset(sorted_results, request)
            serializer = FlightResultSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)

        except Exception as e:
            logger.error(f"Flight search error: {str(e)}")
            return Response(
                {'error': 'Unable to search flights. Please try again.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

    def get(self, request):
        """Get popular routes or search history"""
        action = request.query_params.get('action')
        if action == 'popular':
            routes = FlightSearch.objects.values(
                'origin__city', 'destination__city'
            ).annotate(
                count=models.Count('id')
            ).order_by('-count')[:10]
            return Response(routes)

        elif action == 'history' and request.user.is_authenticated:
            searches = FlightSearch.objects.filter(
                user=request.user
            ).order_by('-created_at')[:20]
            serializer = FlightSearchSerializer(searches, many=True)
            return Response(serializer.data)

        return Response(
            {'error': 'Invalid action or unauthorized'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # ------------------------------
    # Helper methods
    # ------------------------------

    def _save_search_history(self, user, search_params):
        try:
            origin = Airport.objects.get(iata_code=search_params['origin'])
            destination = Airport.objects.get(iata_code=search_params['destination'])

            FlightSearch.objects.create(
                user=user,
                origin=origin,
                destination=destination,
                departure_date=search_params['departure_date'],
                return_date=search_params.get('return_date'),
                adults=search_params['adults'],
                children=search_params['children'],
                infants=search_params['infants'],
                cabin_class=search_params['cabin_class'],
                search_params=search_params
            )
        except Exception as e:
            logger.error(f"Error saving search history: {str(e)}")

    def _format_flight_results(self, raw_results):
        """Format raw PartoCRS results"""
        formatted = []
        # Convert PartoCRS API data into FlightResultSerializer format
        return formatted

    def _apply_sorting(self, results, sort_by):
        """Sort results based on query param"""
        if sort_by == 'price_asc':
            return sorted(results, key=lambda x: x['price']['total'])
        elif sort_by == 'price_desc':
            return sorted(results, key=lambda x: x['price']['total'], reverse=True)
        elif sort_by == 'duration':
            return sorted(results, key=lambda x: x['duration'])
        elif sort_by == 'departure':
            return sorted(results, key=lambda x: x['departure_time'])
        return results