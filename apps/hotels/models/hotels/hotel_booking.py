from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.hotels.models.hotels.hotel import Hotel
from apps.hotels.models.rooms.room_type import RoomType


User = get_user_model()


class HotelBooking(models.Model):
    """Hotel bookings"""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
        ('NO_SHOW', 'No Show'),
    ]
    
    # Reference
    booking_reference = models.CharField(max_length=20, unique=True, db_index=True)
    api_booking_reference = models.CharField(max_length=100, unique=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='hotel_bookings')
    
    # Hotel and Room
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT)
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT)
    
    # Dates
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    nights = models.PositiveIntegerField()
    
    # Guests
    rooms = models.PositiveIntegerField(default=1)
    adults = models.PositiveIntegerField()
    children = models.PositiveIntegerField(default=0)
    
    # Pricing
    room_rate = models.DecimalField(max_digits=10, decimal_places=2)
    taxes = models.DecimalField(max_digits=10, decimal_places=2)
    fees = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='IRR')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    meal_plan = models.CharField(max_length=20)
    special_requests = models.TextField(blank=True)
    
    # Cancellation
    is_refundable = models.BooleanField(default=True)
    cancellation_deadline = models.DateTimeField(null=True, blank=True)
    cancellation_policy = models.TextField()
    
    # API Data
    api_response = JSONField(default=dict)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['booking_reference']),
            models.Index(fields=['status', 'check_in_date']),
        ]