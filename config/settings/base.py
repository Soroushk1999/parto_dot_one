import os
from pathlib import Path
from dotenv import load_dotenv

from .auth_password_validators import *
from .databases.postgres import *
from .installed_apps import *
from .middleware import *
from .templates import *
from .utilities.log import *
from .drf.rest_framework import *
from .drf.simple_jwt import *
from .utilities.smtp import *
from .databases.caches import *
from .celery import *


BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")  # بارگذاری فایل .env

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = ["*"]

ROOT_URLCONF = 'config.urls'

WSGI_APPLICATION = 'config.wsgi.application'

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

OTP_TTL = 120  # 2 minutes

OTP_MAX_REQUESTS = 5
OTP_REQUEST_WINDOW = 3600  # seconds (1 hour)

CELERY_BROKER_URL = "redis://redis:6379/0"
CELERY_RESULT_BACKEND = "redis://redis:6379/0"


AUTH_USER_MODEL = "account.CustomUser"

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = True
