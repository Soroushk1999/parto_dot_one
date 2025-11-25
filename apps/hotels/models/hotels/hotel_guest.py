from django.db import models
from django.contrib.auth import get_user_model


from apps.hotels.models.hotels.hotel_booking import HotelBooking


User = get_user_model()


class HotelGuest(models.Model):
    """Guest information for hotel bookings"""
    booking = models.ForeignKey(HotelBooking, on_delete=models.CASCADE, related_name='guests')
    room_number = models.PositiveIntegerField(default=1)
    
    # Personal Information
    title = models.CharField(max_length=10, choices=[
        ('MR', 'Mr.'),
        ('MRS', 'Mrs.'),
        ('MS', 'Ms.'),
        ('MISS', 'Miss'),
    ])
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    first_name_fa = models.CharField(max_length=100)  # Persian name
    last_name_fa = models.CharField(max_length=100)
    
    # Documentation
    national_id = models.CharField(max_length=20, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    nationality = models.CharField(max_length=2)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Contact
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Guest Type
    is_primary = models.BooleanField(default=False)
    guest_type = models.CharField(max_length=10, choices=[
        ('ADULT', 'Adult'),
        ('CHILD', 'Child'),
    ])
    
    class Meta:
        ordering = ['-is_primary', 'room_number']
        