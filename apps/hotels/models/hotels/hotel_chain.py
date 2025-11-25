from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()


class HotelChain(models.Model):
    """Hotel chains like Parsian, Espinas, etc."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    logo = models.ImageField(upload_to='hotel_chains/', blank=True, null=True)
    website = models.URLField(blank=True)
    
    def __str__(self):
        return self.name
