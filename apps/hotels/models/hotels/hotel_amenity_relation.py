from django.db import models
from django.contrib.auth import get_user_model

from apps.hotels.models.hotels.hotel import Hotel
from apps.hotels.models.hotels.hotel_amenity import HotelAmenity


User = get_user_model()


class HotelAmenityRelation(models.Model):
    """Many-to-many relationship between hotels and amenities with additional info"""
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='amenity_relations')
    amenity = models.ForeignKey(HotelAmenity, on_delete=models.CASCADE)
    is_free = models.BooleanField(default=True)
    description = models.CharField(max_length=200, blank=True)
    
    class Meta:
        unique_together = ['hotel', 'amenity']
