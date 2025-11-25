from apps.hotels.models.rooms import RoomRate, RoomType
from rest_framework import serializers


class RoomTypeSerializer(serializers.ModelSerializer):
    current_price = serializers.SerializerMethodField()
    availability = serializers.SerializerMethodField()
    
    class Meta:
        model = RoomType
        fields = [
            'id', 'name', 'name_fa', 'description', 'max_occupancy',
            'max_adults', 'max_children', 'extra_bed_allowed',
            'room_size', 'bed_configuration', 'view_type',
            'has_breakfast', 'has_wifi', 'has_air_conditioning',
            'current_price', 'availability'
        ]
    
    def get_current_price(self, obj):
        # Get price based on search dates from context
        check_in = self.context.get('check_in')
        check_out = self.context.get('check_out')
        
        if check_in and check_out:
            rates = RoomRate.objects.filter(
                room_type=obj,
                date__gte=check_in,
                date__lt=check_out
            )
            if rates.exists():
                total_price = sum(rate.base_price for rate in rates)
                return {
                    'total': total_price,
                    'average': total_price / rates.count(),
                    'currency': rates.first().currency
                }
        return None
    
    def get_availability(self, obj):
        check_in = self.context.get('check_in')
        check_out = self.context.get('check_out')
        
        if check_in and check_out:
            rates = RoomRate.objects.filter(
                room_type=obj,
                date__gte=check_in,
                date__lt=check_out
            )
            if rates.exists():
                return min(rate.available_rooms for rate in rates)
        return obj.total_rooms