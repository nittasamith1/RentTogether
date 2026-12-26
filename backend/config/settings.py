"""
Django settings for RentTogether project.
Phase 01: Project Foundation, Scaffolding & Database Setup
"""

import os
import sys
from pathlib import Path
from datetime import timedelta
import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from backend/.env or root .env
load_dotenv(BASE_DIR / '.env')
load_dotenv(BASE_DIR.parent / '.env')

# Add apps directory to sys.path
sys.path.insert(0, str(BASE_DIR / 'apps'))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-renttogether-phase01-dev-key-change-in-prod-2026'
)

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 't')

_IS_TEST_RUN = 'test' in sys.argv
_IS_COLLECTSTATIC = 'collectstatic' in sys.argv
if not DEBUG and not _IS_TEST_RUN and not _IS_COLLECTSTATIC and SECRET_KEY.startswith('django-insecure-'):
    raise ImproperlyConfigured(
        "Production deployment requires a non-default SECRET_KEY environment variable."
    )

_default_hosts = 'localhost,127.0.0.1,0.0.0.0,renttogether.onrender.com'
_env_hosts = [
    host.strip()
    for host in os.getenv('ALLOWED_HOSTS', _default_hosts).split(',')
    if host.strip()
]
if DEBUG or _IS_TEST_RUN:
    _env_hosts.extend(['testserver', 'localhost', '127.0.0.1'])
ALLOWED_HOSTS = list(dict.fromkeys(_env_hosts))


# Application definition

DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
]

LOCAL_APPS = [
    'apps.accounts',
    'apps.profiles',
    'apps.marketplace',
    'apps.listings',
    'apps.bookings',
    'apps.availability',
    'apps.notifications',
    'apps.recommendations',
    'apps.sustainability',
    'apps.fraud_management',
    'apps.administration',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'


# Database Configuration
# Supports Neon PostgreSQL with SSL mode, falls back to local SQLite when DATABASE_URL is not provided.
DATABASE_URL = os.getenv('DATABASE_URL', '').strip().strip('"\'')

if 'test' in sys.argv:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }
elif DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=True
        )
    }
    # Neon serverless pooling optimizations
    DATABASES['default']['DISABLE_SERVER_SIDE_CURSORS'] = True
    DATABASES['default']['CONN_HEALTH_CHECKS'] = True
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# High-Speed In-Memory Cache (reduces round-trip database queries)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'renttogether-fast-cache',
        'TIMEOUT': 180,  # 3 minutes default TTL
    }
}


# Custom User Model
# Mandatory configuration prior to first migrations
AUTH_USER_MODEL = 'accounts.User'


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True


# Static and Media Files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
if _IS_TEST_RUN:
    import atexit
    import shutil
    import tempfile

    _TEST_MEDIA_DIR = tempfile.mkdtemp(prefix='renttogether_test_media_')
    atexit.register(shutil.rmtree, _TEST_MEDIA_DIR, ignore_errors=True)
    MEDIA_ROOT = Path(_TEST_MEDIA_DIR)
else:
    MEDIA_ROOT = BASE_DIR / 'media'


# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Django REST Framework Settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 12,
    'EXCEPTION_HANDLER': 'config.exceptions.custom_exception_handler',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '120/minute',
        'user': '1200/minute',
        'auth_login': '15/minute',
        'auth_otp': '10/minute',
        'auth_register': '10/minute',
    },
}

if 'test' in sys.argv:
    REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = []


# SimpleJWT Configuration
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
}


# CORS Configuration (Vercel Frontend <-> Render Backend)
CORS_ALLOWED_ORIGINS = list(set(
    [
        origin.strip()
        for origin in os.getenv(
            'CORS_ALLOWED_ORIGINS',
            'https://renttogether.vercel.app,https://renttogether.onrender.com,https://renttogether-backend.onrender.com,http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173'
        ).split(',')
        if origin.strip()
    ]
    + [
        'https://renttogether.vercel.app',
        'https://renttogether.onrender.com',
        'https://renttogether-backend.onrender.com',
        'http://localhost:5173',
        'http://localhost:3000',
        'http://127.0.0.1:5173',
    ]
))
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^https:\/\/renttogether.*\.vercel\.app$",
    r"^https:\/\/renttogether.*\.onrender\.com$",
]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# CSRF Trusted Origins (Mandatory for HTTPS Cross-Origin POST/PUT from Vercel to Render)
CSRF_TRUSTED_ORIGINS = list(set(
    [
        origin.strip()
        for origin in os.getenv(
            'CSRF_TRUSTED_ORIGINS',
            'https://renttogether.vercel.app,https://renttogether.onrender.com,https://renttogether-backend.onrender.com,http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173'
        ).split(',')
        if origin.strip()
    ]
    + [
        'https://renttogether.vercel.app',
        'https://renttogether.onrender.com',
        'https://renttogether-backend.onrender.com',
        'http://localhost:5173',
        'http://localhost:3000',
        'http://127.0.0.1:5173',
    ]
))


# Email Configuration
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() in ('true', '1')
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'False').lower() in ('true', '1')
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '').strip()
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '').strip()
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'RentTogether <noreply@renttogether.edu>')

# Automatic backend selection:
# If EMAIL_HOST_USER & EMAIL_HOST_PASSWORD are provided, send live emails via SMTP.
# Otherwise, safely fallback to console.EmailBackend so testing is never blocked.
if EMAIL_HOST_USER and EMAIL_HOST_PASSWORD:
    EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')
else:
    EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')

# Cloudinary Configuration (Global Low-Latency CDN)
CLOUDINARY_URL = os.getenv('CLOUDINARY_URL', '').strip().strip('"\'')
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME', '').strip().strip('"\'')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY', '').strip().strip('"\'')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET', '').strip().strip('"\'')

if CLOUDINARY_URL:
    try:
        import cloudinary
        cloudinary.config(cloudinary_url=CLOUDINARY_URL, secure=True)
    except Exception as exc:
        import logging
        logging.getLogger('renttogether').warning(f"Cloudinary URL config failed: {exc}")
elif CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
    try:
        import cloudinary
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET,
            secure=True
        )
    except Exception as exc:
        import logging
        logging.getLogger('renttogether').warning(f"Cloudinary config failed: {exc}")

# Production Security Headers
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    USE_X_FORWARDED_HOST = True

# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '[%(asctime)s] %(levelname)s [%(name)s:%(lineno)s] %(message)s',
            'datefmt': '%d/%b/%Y %H:%M:%S'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO'),
            'propagate': True,
        },
        'renttogether': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

