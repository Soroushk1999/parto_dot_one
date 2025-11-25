from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.flights.models.airport import Airport


User = get_user_model()


class Flight(models.Model):
    """Store flight information from API"""

    flight_number = models.CharField(max_length=10)
    airline = models.CharField(max_length=100)
    origin = models.ForeignKey(
        Airport, on_delete=models.CASCADE, related_name="flight_origins"
    )
    destination = models.ForeignKey(
        Airport, on_delete=models.CASCADE, related_name="flight_destinations"
    )
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    duration = models.DurationField()
    aircraft = models.CharField(max_length=50)
    available_seats = models.PositiveIntegerField()
    api_reference = models.CharField(max_length=255, unique=True)
    raw_data = JSONField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["flight_number", "departure_time"]),
            models.Index(fields=["api_reference"]),
        ]
