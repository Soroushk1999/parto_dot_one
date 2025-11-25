from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from django.db import models
from apps.flights.models import Airport, FlightSearch
from apps.flights.serializers import (
    AirportSerializer,
    FlightSearchSerializer,
    FlightResultSerializer,
)

from apps.integrations.partocrs.client import PartoCRSClient
from core.pagination import StandardResultsSetPagination
import logging

logger = logging.getLogger(__name__)

class AirportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Airport.objects.all()
    serializer_class = AirportSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search')
        
        if search:
            queryset = queryset.filter(
                models.Q(iata_code__icontains=search) |
                models.Q(name__icontains=search) |
                models.Q(city__icontains=search)
            )[:10]
        
        return queryset

class FlightSearchViewSet(viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    serializer_class = FlightSearchSerializer
    pagination_class = StandardResultsSetPagination
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.partocrs_client = PartoCRSClient()
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """Search for flights"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        search_params = serializer.validated_data
        
        # Save search history for logged-in users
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
            
            # Process and format results
            formatted_results = self._format_flight_results(results)
            
            # Apply filters
            filtered_results = self._apply_filters(formatted_results, request.query_params)
            
            # Apply sorting
            sorted_results = self._apply_sorting(filtered_results, request.query_params.get('sort'))
            
            # Paginate results
            page = self.paginate_queryset(sorted_results)
            if page is not None:
                serializer = FlightResultSerializer(page, many=True)
                return self.get_paginated_response(serializer.data)
            
            serializer = FlightResultSerializer(sorted_results, many=True)
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(f"Flight search error: {str(e)}")
            return Response(
                {'error': 'Unable to search flights. Please try again.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
    
    @action(detail=False, methods=['get'])
    def popular_routes(self, request):
        """Get popular flight routes"""
        routes = FlightSearch.objects.values(
            'origin__city', 'destination__city'
        ).annotate(
            count=models.Count('id')
        ).order_by('-count')[:10]
        
        return Response(routes)
    
    @action(detail=False, methods=['get'])
    @permission_classes([IsAuthenticated])
    def search_history(self, request):
        """Get user's search history"""
        searches = FlightSearch.objects.filter(
            user=request.user
        ).order_by('-created_at')[:20]
        
        # Serialize and return
        return Response([])
    
    def _save_search_history(self, user, search_params):
        """Save search to history"""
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
        """Format raw API results"""
        formatted = []
        # Implementation depends on PartoCRS response format
        return formatted
    
    def _apply_filters(self, results, filters):
        """Apply filters to results"""
        # Filter by price range
        min_price = filters.get('min_price')
        max_price = filters.get('max_price')
        
        # Filter by airlines
        airlines = filters.getlist('airlines[]')
        
        # Filter by stops
        stops = filters.get('stops')
        
        # Filter by departure time
        departure_time = filters.get('departure_time')
        
        # Implementation here
        return results
    
    def _apply_sorting(self, results, sort_by):
        """Sort results"""
        if sort_by == 'price_asc':
            return sorted(results, key=lambda x: x['price']['total'])
        elif sort_by == 'price_desc':
            return sorted(results, key=lambda x: x['price']['total'], reverse=True)
        elif sort_by == 'duration':
            return sorted(results, key=lambda x: x['duration'])
        elif sort_by == 'departure':
            return sorted(results, key=lambda x: x['departure_time'])
        
        return results