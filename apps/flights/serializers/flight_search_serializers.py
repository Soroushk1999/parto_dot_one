from rest_framework import serializers


class FlightSearchSerializer(serializers.Serializer):
    origin = serializers.CharField(max_length=3)
    destination = serializers.CharField(max_length=3)
    departure_date = serializers.DateField()
    return_date = serializers.DateField(required=False, allow_null=True)
    adults = serializers.IntegerField(min_value=1, max_value=9, default=1)
    children = serializers.IntegerField(min_value=0, max_value=9, default=0)
    infants = serializers.IntegerField(min_value=0, max_value=9, default=0)
    cabin_class = serializers.ChoiceField(choices=['ECONOMY', 'PREMIUM_ECONOMY', 'BUSINESS', 'FIRST'], default='ECONOMY')
    
    def validate(self, attrs):
        # Validate total passengers
        total_passengers = attrs.get('adults', 1) + attrs.get('children', 0) + attrs.get('infants', 0)
        if total_passengers > 9:
            raise serializers.ValidationError("Maximum 9 passengers allowed")
        
        # Validate dates
        if attrs.get('return_date') and attrs['return_date'] <= attrs['departure_date']:
            raise serializers.ValidationError("Return date must be after departure date")
        
        return attrs