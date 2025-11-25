from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField


User = get_user_model()


class Booking(models.Model):
    PENDING = 'PENDING'
    CONFIRMED = 'CONFIRMED'
    CANCELLED = 'CANCELLED'
    REFUNDED = 'REFUNDED'
    
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (CONFIRMED, 'Confirmed'),
        (CANCELLED, 'Cancelled'),
        (REFUNDED, 'Refunded'),
    ]
    
    booking_reference = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='bookings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    booking_type = models.CharField(max_length=20, choices=[
        ('FLIGHT', 'Flight'),
        ('HOTEL', 'Hotel'),
        ('BUS', 'Bus'),
        ('TRAIN', 'Train'),
    ])
    
    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='IRR')
    
    # API references
    api_booking_reference = models.CharField(max_length=255)
    api_response = JSONField(default=dict)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['booking_reference']),
            models.Index(fields=['status', 'booking_type']),
        ]