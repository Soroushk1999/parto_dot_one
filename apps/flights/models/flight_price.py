from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.flights.models.flight import Flight


User = get_user_model()


class FlightPrice(models.Model):
    """Track flight prices over time"""

    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="prices")
    cabin_class = models.CharField(max_length=20)
    adult_price = models.DecimalField(max_digits=10, decimal_places=2)
    child_price = models.DecimalField(max_digits=10, decimal_places=2)
    infant_price = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="IRR")
    rules = JSONField(default=dict)  # Cancellation, baggage rules
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["flight", "-created_at"]),
        ]
