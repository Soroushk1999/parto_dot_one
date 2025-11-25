import os
from celery import Celery

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.base')

# Create Celery app
app = Celery('dot_one')

# Configure Celery using Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all installed apps
app.autodiscover_tasks()

# Optional: Configure task routing
app.conf.task_routes = {
    'app.tasks.heavy_task': {'queue': 'heavy'},
    'app.tasks.light_task': {'queue': 'light'},
}