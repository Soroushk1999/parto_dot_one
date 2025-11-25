from rest_framework import serializers

from apps.hotels.models.hotels.hotel_image import HotelImage


class HotelImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelImage
        fields = ['id', 'image', 'image_type', 'caption', 'caption_fa', 'is_primary']
