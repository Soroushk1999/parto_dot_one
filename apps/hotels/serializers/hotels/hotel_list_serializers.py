from rest_framework import serializers

from apps.hotels.models.hotels import Hotel
from apps.hotels.serializers import DestinationSerializer
from apps.hotels.serializers.hotels.hotel_image_serializers import HotelImageSerializer


class HotelListSerializer(serializers.ModelSerializer):
    """Serializer for hotel list view"""
    destination = DestinationSerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    amenities_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = Hotel
        fields = [
            'id', 'name', 'name_fa', 'slug', 'hotel_type',
            'destination', 'star_rating', 'user_rating',
            'review_count', 'primary_image', 'min_price',
            'amenities_summary', 'address'
        ]
    
    def get_primary_image(self, obj):
        image = obj.images.filter(is_primary=True).first()
        if image:
            return HotelImageSerializer(image).data
        return None
    
    def get_amenities_summary(self, obj):
        # Return top 5 popular amenities
        amenities = obj.amenity_relations.filter(
            amenity__is_popular=True
        ).select_related('amenity')[:5]
        return [
            {
                'name': rel.amenity.name,
                'icon': rel.amenity.icon,
                'is_free': rel.is_free
            }
            for rel in amenities
        ]
