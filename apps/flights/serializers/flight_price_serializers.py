from rest_framework import serializers
from apps.flights.models import FlightPrice


class FlightPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightPrice
        fields = ['cabin_class', 'adult_price', 'child_price', 'infant_price', 
                 'tax', 'currency', 'rules', 'created_at']
        