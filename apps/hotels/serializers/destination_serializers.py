from rest_framework import serializers
from django.db import transaction
from apps.hotels.models.hotels import (
    Hotel, HotelImage, HotelAmenity, HotelBooking, HotelGuest, Destination,
    HotelSearch, HotelChain, HotelAmenityRelation
)
from apps.hotels.models.hotels import (
    RoomType, RoomRate,
)

class DestinationSerializer(serializers.ModelSerializer):
    hotels_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Destination
        fields = [
            'id', 'name', 'name_fa', 'slug', 'country',
            'province', 'latitude', 'longitude', 'is_popular',
            'description', 'image', 'hotels_count'
        ]
