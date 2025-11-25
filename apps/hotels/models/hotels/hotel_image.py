from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField, ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal

from apps.hotels.models.hotels.hotel import Hotel


User = get_user_model()


class HotelImage(models.Model):
    """Hotel images"""
    IMAGE_TYPES = [
        ('EXTERIOR', 'Exterior'),
        ('LOBBY', 'Lobby'),
        ('ROOM', 'Room'),
        ('BATHROOM', 'Bathroom'),
        ('RESTAURANT', 'Restaurant'),
        ('POOL', 'Pool'),
        ('GYM', 'Gym'),
        ('SPA', 'Spa'),
        ('CONFERENCE', 'Conference Room'),
        ('OTHER', 'Other'),
    ]
    
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='hotels/images/')
    image_type = models.CharField(max_length=20, choices=IMAGE_TYPES)
    caption = models.CharField(max_length=200, blank=True)
    caption_fa = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order', '-is_primary']