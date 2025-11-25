from rest_framework import serializers

from apps.hotels.models.hotels import HotelChain


class HotelChainSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelChain
        fields = ['id', 'name', 'code', 'logo', 'website']
