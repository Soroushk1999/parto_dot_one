from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.postgres.fields import JSONField

from apps.bookings.models.booking import Booking


User = get_user_model()


class Passenger(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passengers')
    title = models.CharField(max_length=10)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    national_id = models.CharField(max_length=20)
    passport_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField()
    nationality = models.CharField(max_length=2)
    passenger_type = models.CharField(max_length=10, choices=[
        ('ADULT', 'Adult'),
        ('CHILD', 'Child'),
        ('INFANT', 'Infant'),
    ])
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)