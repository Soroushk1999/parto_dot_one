from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField


User = get_user_model()


class Airport(models.Model):
    iata_code = models.CharField(max_length=3, unique=True, db_index=True)
    icao_code = models.CharField(max_length=4, blank=True)
    name = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    country = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=10, decimal_places=6)
    longitude = models.DecimalField(max_digits=10, decimal_places=6)
    timezone = models.CharField(max_length=50)
    
    class Meta:
        indexes = [
            models.Index(fields=['city', 'country']),
        ]