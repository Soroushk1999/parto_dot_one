from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.flights.models.airport import Airport


User = get_user_model()


class FlightSearch(models.Model):
    """Cache and track user searches"""

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    origin = models.ForeignKey(
        Airport, on_delete=models.CASCADE, related_name="departures"
    )
    destination = models.ForeignKey(
        Airport, on_delete=models.CASCADE, related_name="arrivals"
    )
    departure_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    infants = models.PositiveIntegerField(default=0)
    cabin_class = models.CharField(
        max_length=20,
        choices=[
            ("ECONOMY", "Economy"),
            ("PREMIUM_ECONOMY", "Premium Economy"),
            ("BUSINESS", "Business"),
            ("FIRST", "First Class"),
        ],
    )
    search_params = JSONField(default=dict)
    response_cache = JSONField(null=True, blank=True)
    cache_expires_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["origin", "destination", "departure_date"]),
            models.Index(fields=["user", "-created_at"]),
        ]
