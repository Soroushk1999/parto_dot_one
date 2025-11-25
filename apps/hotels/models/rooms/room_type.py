from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.hotels.models.hotels.hotel import Hotel


User = get_user_model()


class RoomType(models.Model):
    """Types of rooms available in hotels"""
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='room_types')
    api_reference = models.CharField(max_length=100, db_index=True)
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100)
    description = models.TextField()
    max_occupancy = models.PositiveIntegerField()
    max_adults = models.PositiveIntegerField()
    max_children = models.PositiveIntegerField(default=0)
    extra_bed_allowed = models.BooleanField(default=False)
    
    # Room Details
    room_size = models.PositiveIntegerField(null=True, blank=True, help_text="Square meters")
    bed_configuration = JSONField(default=dict)  # e.g., {"single": 2, "double": 1}
    view_type = models.CharField(max_length=50, blank=True)  # City view, Sea view, etc.
    
    # Base Amenities
    has_breakfast = models.BooleanField(default=False)
    has_wifi = models.BooleanField(default=True)
    has_air_conditioning = models.BooleanField(default=True)
    has_minibar = models.BooleanField(default=False)
    has_safe = models.BooleanField(default=False)
    has_tv = models.BooleanField(default=True)
    
    # Availability
    total_rooms = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['hotel', 'api_reference']
    
    def __str__(self):
        return f"{self.hotel.name} - {self.name}"
