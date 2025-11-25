from rest_framework import serializers
from apps.flights.models import Airport


class AirportSerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Airport
        fields = ['id', 'iata_code', 'name', 'city', 'country', 'display_name']
    
    def get_display_name(self, obj):
        return f"{obj.city} - {obj.name} ({obj.iata_code})"
    