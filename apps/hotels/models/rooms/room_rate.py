from django.db import models

from apps.hotels.models.rooms.room_type import RoomType


class RoomRate(models.Model):
    """Room pricing and availability"""
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name='rates')
    date = models.DateField(db_index=True)
    
    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    extra_adult_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_child_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='IRR')
    
    # Availability
    available_rooms = models.PositiveIntegerField()
    minimum_stay = models.PositiveIntegerField(default=1)
    maximum_stay = models.PositiveIntegerField(null=True, blank=True)
    
    # Policies
    is_refundable = models.BooleanField(default=True)
    cancellation_deadline = models.PositiveIntegerField(default=24, help_text="Hours before check-in")
    cancellation_penalty = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        help_text="Percentage of total price"
    )
    
    # Meal Plans
    meal_plan = models.CharField(max_length=20, choices=[
        ('RO', 'Room Only'),
        ('BB', 'Bed & Breakfast'),
        ('HB', 'Half Board'),
        ('FB', 'Full Board'),
        ('AI', 'All Inclusive'),
    ], default='RO')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['room_type', 'date']
        indexes = [
            models.Index(fields=['date', 'available_rooms']),
            models.Index(fields=['room_type', 'date']),
        ]
        