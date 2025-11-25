import logging

from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from celery import shared_task

from apps.flights.models import FlightPrice, Flight, FlightSearch
from apps.integrations.partocrs.client import PartoCRSClient


logger = logging.getLogger(__name__)

@shared_task
def update_flight_prices():
    """Periodically update flight prices"""
    client = PartoCRSClient()
    
    # Get flights that need price updates
    flights = Flight.objects.filter(
        departure_time__gt=timezone.now()
    )
    
    for flight in flights:
        try:
            # Fetch latest price from API
            latest_data = client.get_flight_details(flight.api_reference)
            
            # Update or create price record
            FlightPrice.objects.create(
                flight=flight,
                cabin_class=latest_data['cabin_class'],
                adult_price=latest_data['prices']['adult'],
                child_price=latest_data['prices']['child'],
                infant_price=latest_data['prices']['infant'],
                tax=latest_data['prices']['tax'],
                rules=latest_data['rules']
            )
        except Exception as e:
            logger.error(f"Error updating flight {flight.id} price: {str(e)}")

@shared_task
def send_booking_confirmation(booking_id):
    """Send booking confirmation email"""
    from apps.bookings.models import Booking
    
    try:
        booking = Booking.objects.get(id=booking_id)
        
        # Send email
        send_mail(
            subject=f'Booking Confirmation - {booking.booking_reference}',
            message='Your booking has been confirmed.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[booking.user.email],
            html_message=render_to_string('emails/booking_confirmation.html', {
                'booking': booking
            })
        )
        
        # Send SMS if configured
        # if settings.SMS_ENABLED:
        #     send_sms_notification(booking.user.phone, f'Booking {booking.booking_reference} confirmed!')
            
    except Booking.DoesNotExist:
        logger.error(f"Booking {booking_id} not found")

@shared_task
def check_price_alerts():
    """Check price alerts and notify users"""
    from apps.notifications.models import PriceAlert
    
    active_alerts = PriceAlert.objects.filter(
        is_active=True,
        expires_at__gt=timezone.now()
    )
    
    for alert in active_alerts:
        # Check current price
        # Send notification if price dropped
        pass

@shared_task
def cleanup_expired_searches():
    """Clean up expired search cache"""
    FlightSearch.objects.filter(
        cache_expires_at__lt=timezone.now()
    ).update(
        response_cache=None,
        cache_expires_at=None
    )
    