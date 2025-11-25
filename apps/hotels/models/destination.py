from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()


class Destination(models.Model):
    """Cities and regions for hotels"""
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100)  # Persian name
    slug = models.SlugField(unique=True)
    country = models.CharField(max_length=2, default='IR')
    province = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    timezone = models.CharField(max_length=50, default='Asia/Tehran')
    is_popular = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='destinations/', blank=True, null=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['country', 'province']),
        ]
        ordering = ['-is_popular', 'name']
