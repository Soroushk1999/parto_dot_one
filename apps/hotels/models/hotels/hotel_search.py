from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField, ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal

from apps.hotels.models.destination import Destination


User = get_user_model()


class HotelSearch(models.Model):
    """Track and cache hotel searches"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    rooms = models.PositiveIntegerField(default=1)
    adults = models.PositiveIntegerField(default=2)
    children = models.PositiveIntegerField(default=0)
    
    # Search Filters
    min_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    star_ratings = ArrayField(models.IntegerField(), blank=True, default=list)
    amenities = ArrayField(models.IntegerField(), blank=True, default=list)
    hotel_types = ArrayField(models.CharField(max_length=20), blank=True, default=list)
    
    # Cache
    search_params = JSONField(default=dict)
    response_cache = JSONField(null=True, blank=True)
    cache_expires_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['destination', 'check_in_date', 'check_out_date']),
        ]