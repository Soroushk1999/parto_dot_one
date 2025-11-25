from celery.schedules import crontab


CELERY_BEAT_SCHEDULE = {
    'update-flight-prices': {
        'task': 'apps.flights.tasks.update_flight_prices',
        'schedule': crontab(minute='*/10'),  # Every 10 minutes
    },
    'check-price-alerts': {
        'task': 'apps.flights.tasks.check_price_alerts',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'cleanup-expired-searches': {
        'task': 'apps.flights.tasks.cleanup_expired_searches',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
}
