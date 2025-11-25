from rest_framework import serializers

from apps.hotels.models.hotels.hotel_amenity import HotelAmenity


class HotelAmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelAmenity
        fields = ['id', 'name', 'name_fa', 'category', 'icon', 'is_popular']
