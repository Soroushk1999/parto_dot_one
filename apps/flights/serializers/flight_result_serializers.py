from rest_framework import serializers
from apps.flights.serializers import AirportSerializer


class FlightResultSerializer(serializers.Serializer):
    """Serializer for flight search results"""
    flight_number = serializers.CharField()
    airline = serializers.CharField()
    origin = AirportSerializer()
    destination = AirportSerializer()
    departure_time = serializers.DateTimeField()
    arrival_time = serializers.DateTimeField()
    duration = serializers.CharField()
    stops = serializers.IntegerField()
    price = serializers.DictField()
    available_seats = serializers.IntegerField()