from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator

from apps.hotels.models.destination import Destination
from apps.hotels.models.hotels.hotel_chain import HotelChain


User = get_user_model()


class Hotel(models.Model):
    """Hotel information"""
    HOTEL_TYPES = [
        ('HOTEL', 'Hotel'),
        ('APARTMENT', 'Apartment Hotel'),
        ('RESORT', 'Resort'),
        ('MOTEL', 'Motel'),
        ('BOUTIQUE', 'Boutique Hotel'),
        ('HOSTEL', 'Hostel'),
        ('GUESTHOUSE', 'Guest House'),
    ]
    
    # Basic Information
    api_reference = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    name_fa = models.CharField(max_length=200)  # Persian name
    slug = models.SlugField(max_length=250, unique=True)
    hotel_type = models.CharField(max_length=20, choices=HOTEL_TYPES, default='HOTEL')
    chain = models.ForeignKey(HotelChain, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Location
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name='hotels')
    address = models.TextField()
    address_fa = models.TextField()  # Persian address
    postal_code = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    district = models.CharField(max_length=100, blank=True)  # e.g., "Tajrish", "Enghelab"
    
    # Contact
    phone = models.CharField(max_length=20)
    fax = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    # Ratings and Stars
    star_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True, blank=True
    )
    user_rating = models.DecimalField(
        max_digits=2, decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        null=True, blank=True
    )
    review_count = models.PositiveIntegerField(default=0)
    
    # Property Details
    total_rooms = models.PositiveIntegerField()
    floors = models.PositiveIntegerField(null=True, blank=True)
    built_year = models.PositiveIntegerField(null=True, blank=True)
    renovation_year = models.PositiveIntegerField(null=True, blank=True)
    check_in_time = models.TimeField(default='14:00')
    check_out_time = models.TimeField(default='12:00')
    
    # Policies
    is_active = models.BooleanField(default=True)
    accepts_iranian_guests = models.BooleanField(default=True)
    accepts_foreign_guests = models.BooleanField(default=True)
    
    # SEO and Content
    description = models.TextField()
    description_fa = models.TextField()
    meta_keywords = ArrayField(models.CharField(max_length=50), blank=True, default=list)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_sync_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['destination', 'star_rating']),
            models.Index(fields=['slug']),
            models.Index(fields=['api_reference']),
            models.Index(fields=['-user_rating', '-review_count']),
        ]
        ordering = ['-star_rating', '-user_rating']
    
    def __str__(self):
        return f"{self.name} ({self.star_rating}*)"