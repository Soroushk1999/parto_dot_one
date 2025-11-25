from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField, ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal


User = get_user_model()


class HotelAmenity(models.Model):
    """Hotel amenities and facilities"""
    CATEGORIES = [
        ('GENERAL', 'General'),
        ('ROOM', 'Room Facilities'),
        ('BATHROOM', 'Bathroom'),
        ('KITCHEN', 'Kitchen'),
        ('ENTERTAINMENT', 'Entertainment'),
        ('BUSINESS', 'Business'),
        ('CONNECTIVITY', 'Connectivity'),
        ('TRANSPORTATION', 'Transportation'),
        ('WELLNESS', 'Wellness & Spa'),
        ('DINING', 'Dining'),
        ('SAFETY', 'Safety & Security'),
        ('ACCESSIBILITY', 'Accessibility'),
    ]
    
    name = models.CharField(max_length=100)
    name_fa = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    icon = models.CharField(max_length=50, blank=True)  # Font Awesome icon class
    is_popular = models.BooleanField(default=False)
    
    class Meta:
        verbose_name_plural = 'Hotel amenities'
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.category})"
