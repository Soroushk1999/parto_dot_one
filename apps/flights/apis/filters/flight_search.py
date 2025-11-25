import logging
from django_filters.rest_framework import FilterSet, CharFilter, NumberFilter

from apps.flights.models import FlightSearch


logger = logging.getLogger(__name__)


class FlightSearchFilter(FilterSet):
    origin = CharFilter(field_name='origin__iata_code', lookup_expr='iexact')
    destination = CharFilter(field_name='destination__iata_code', lookup_expr='iexact')
    min_price = NumberFilter(method='filter_min_price')
    max_price = NumberFilter(method='filter_max_price')

    class Meta:
        model = FlightSearch
        fields = ['origin', 'destination', 'adults', 'children', 'infants', 'cabin_class']

    def filter_min_price(self, queryset, name, value):
        return queryset.filter(price__total__gte=value)

    def filter_max_price(self, queryset, name, value):
        return queryset.filter(price__total__lte=value)
