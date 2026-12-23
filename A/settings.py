

from decouple import config, Csv
import os
import sys
from pathlib import Path


# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

SECRET_KEY = config("SECRET_KEY", default="django-insecure-change-this-key")
DEBUG = config("DEBUG", default=True, cast=bool)


# ========================================================
# GeoDjango / GDAL Windows Configuration
# ========================================================
if os.name == 'nt':
    VENV_DIR = Path(sys.prefix)
    OSGEO_DIR = VENV_DIR / 'Lib' / 'site-packages' / 'osgeo'

    if OSGEO_DIR.exists():
        osgeo_path = str(OSGEO_DIR)
        
        os.environ['PATH'] = osgeo_path + ';' + os.environ.get('PATH', '')
        if hasattr(os, 'add_dll_directory'):
            os.add_dll_directory(osgeo_path)

        # ۱. تنظیم GDAL (پیدا کردن فایل gdal*.dll)
        gdal_candidates = list(OSGEO_DIR.glob('gdal*.dll'))
        if gdal_candidates:
            # در اولویت قرار دادن gdal.dll یا اولین فایل منطبق
            gdal_file = str(next((f for f in gdal_candidates if f.name == 'gdal.dll'), gdal_candidates[0]))
            GDAL_LIBRARY_PATH = gdal_file
            os.environ['GDAL_LIBRARY_PATH'] = gdal_file

        # ۲. تنظیم GEOS (حتما باید geos_c*.dll باشد نه geos.dll)
        # توابع C مانند GEOS_init_r فقط داخل geos_c هستند
        geos_candidates = list(OSGEO_DIR.glob('geos_c*.dll'))
        if geos_candidates:
            geos_file = str(geos_candidates[0])
            GEOS_LIBRARY_PATH = geos_file
            os.environ['GEOS_LIBRARY_PATH'] = geos_file

        # ۳. تنظیم دایرکتوری‌های دیتا (PROJ و GDAL)
        proj_dir = OSGEO_DIR / 'data' / 'proj'
        gdal_data_dir = OSGEO_DIR / 'data' / 'gdal'
        if proj_dir.exists():
            os.environ['PROJ_LIB'] = str(proj_dir)
        if gdal_data_dir.exists():
            os.environ['GDAL_DATA'] = str(gdal_data_dir)
# ========================================================

# ========================================================

# ------------------------------------------------




ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1",
    cast=Csv(),
)

DATA_UPLOAD_MAX_MEMORY_SIZE = 4 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 4 * 1024 * 1024
# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.gis",
    "django.contrib.sites",
    "django.contrib.sitemaps",
    #Lockal App
    "chbackend",
    "chfrontend",


 
    # Third-party
    "rest_framework",
    "rest_framework_gis",
    "django_filters",
    'django_cleanup.apps.CleanupConfig',
    "corsheaders",
    "rest_framework_simplejwt.token_blacklist",
    'storages',
    'ckeditor',
    'leaflet',
  
]


# ---------------------------------------------------------------------
# SWAGGER
# ---------------------------------------------------------------------
SHOW_SWAGGER = config(
    "SHOW_SWAGGER",
    default=True,
    cast=bool,
)


if SHOW_SWAGGER:
    INSTALLED_APPS.append("drf_spectacular")


SPECTACULAR_SETTINGS = {
    'TITLE': 'Your Project API',
    'DESCRIPTION': 'Your project description',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    # OTHER SETTINGS
}   
# ---------------------------------------------------------------------

# ---------------------------------------------------------------------
SITE_ID = config("SITE_ID", default=1, cast=int)

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    
]
# ---------------------------------------------------------------------
# PROFILER CONFIG (debug_toolbar or silk)
# ---------------------------------------------------------------------
if DEBUG:
    PROFILER_TOOL = config("PROFILER_TOOL", default="silk")  # گزینه‌ها: 'silk', 'toolbar', 'none'

    INTERNAL_IPS = [
        "127.0.0.1",
        "localhost",
        "::1",
    ]

    if PROFILER_TOOL == "toolbar":
        INSTALLED_APPS.append("debug_toolbar")
        MIDDLEWARE.insert(1, "debug_toolbar.middleware.DebugToolbarMiddleware")

    elif PROFILER_TOOL == "silk":
        INSTALLED_APPS.append("silk")
        MIDDLEWARE.insert(1, "silk.middleware.SilkyMiddleware")
        # تنظیم اختیاری: ثبت پارامترهای بادی ریکوئست‌ها
        SILKY_PYTHON_PROFILER = True
        SILKY_AUTHORIZATION = True
        SILKY_AUTHENTICATION = True 
        SILKY_MAX_REQUEST_SIZE = 4024   # بیشترین حجم پارام


ROOT_URLCONF = "A.urls"

# ---------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "A.wsgi.application"


# ---------------------------------------------------------------------
# Database - PostgreSQL
# ---------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": config(
            "PSGIS_ENGINE",
            default="django.db.backends.postgresql",
        ),
        "NAME": config("PGDB_NAME", default="gdal"),
        "USER": config("PGDB_USER", default="postgres"),
        "PASSWORD": config("PGDB_PASS", default="123"),
        "HOST": config("PGDB_HOST", default="127.0.0.1"),
        "PORT": config("PGDB_PORT", default=5432, cast=int),
        "CONN_MAX_AGE": config("PGDB_CONN_MAX_AGE", default=60, cast=int),
    }
}
    

# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# ---------------------------------------------------------------------
# CACHES
# ---------------------------------------------------------------------
REDIS=config(
    "REDIS",
    default=True,
    cast=bool,
)
if REDIS:
    CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379'
    }
}
    SESSION_ENGINE = 'django.contrib.sessions.backends.cached_db'
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "unique-snowflake",
        }
    }
    SESSION_ENGINE = "django.contrib.sessions.backends.db"
# ---------------------------------------------------------------------
# CACHES
# ---------------------------------------------------------------------

# ---------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------

LANGUAGE_CODE = config("LANGUAGE_CODE", default="en-us")
TIME_ZONE = config("TIME_ZONE", default="UTC")

USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------
# Static and media files
# ---------------------------------------------------------------------

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Add the project-level static directory only when it exists.
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").is_dir() else []

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# ---------------------------------------------------------------------
# Default primary key
# ---------------------------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ---------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------

# Console backend is convenient for local development.
# Set EMAIL_BACKEND to django.core.mail.backends.smtp.EmailBackend in .env
# when you want to use a real SMTP server.
EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)
EMAIL_HOST = config("EMAIL_HOST", default="localhost")
EMAIL_PORT = config("EMAIL_PORT", default=1025, cast=int)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_SSL = config("EMAIL_USE_SSL", default=False, cast=bool)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=False, cast=bool)
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="webmaster@localhost")


# ---------------------------------------------------------------------
# Django REST Framework
# ---------------------------------------------------------------------

REST_FRAMEWORK = {
        "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.DjangoModelPermissionsOrAnonReadOnly"
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,

    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
    ],
    "DEFAULT_THROTTING_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",],
    "DEFAULT_THROTTLE_RATE":{
        "anon": "1000/day",
         "user": "1000/day",}



}


# ---------------------------------------------------------------------
# CORS / CSRF
# ---------------------------------------------------------------------

CORS_ALLOW_CREDENTIALS = config(
    "CORS_ALLOW_CREDENTIALS",
    default=True,
    cast=bool,
)

CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173",
    cast=Csv(),
)

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="",
    cast=Csv(),
)

# ARVAN CLOUD OBJECT STORAGES
USE_ARVAN_STORAGE = config("ARVAN", default=False, cast=bool)

if USE_ARVAN_STORAGE:
    AWS_SERVICE_NAME =config("AWS_SERVICE_NAME")
    AWS_ACCESS_KEY_ID =config("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY =config("AWS_SECRET_ACCESS_KEY")
    AWS_S3_ENDPOINT_URL =config("AWS_S3_ENDPOINT_URL")
    AWS_BUCKET_NAME =config("AWS_BUCKET_NAME")
    AWS_LOCAL_STORAGE = f"{BASE_DIR}/aws/"

    STORAGES = {
        "default":{
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "access_key": AWS_ACCESS_KEY_ID,
                "secret_key": AWS_SECRET_ACCESS_KEY,
                "endpoint_url": AWS_S3_ENDPOINT_URL,
                "bucket_name": AWS_BUCKET_NAME,
                "file_overwrite": False,
            }
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
else:
    # فال‌بک به ذخیره‌سازی محلی جنگو برای محیط Local / Development
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }


# CKEDITOR
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar':'full'
    }
}

# LOGGING
LOG_DIR = Path(BASE_DIR) / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format":"{name} {levelname} {asctime} {module} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{"
        }
    },
    "handlers": {
        "file": {
            "class": "logging.FileHandler",
            "filename": "logs/general.log",
            "level": "DEBUG",
            "formatter": "verbose",
        },
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
        "file_rotate": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/app.log",
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 30,
        },
    },
    "loggers": {
        "": {
            "level": "DEBUG",
            "handlers": ["file"],
        },
        "accounts": {
            "level": "INFO",
            "handlers": ["file"],
            "propagate": False,
        },
    }
}

# ---------------------------------------------------------------------
# Security
# ---------------------------------------------------------------------

if not DEBUG:
    SESSION_COOKIE_SECURE = config(
        "SESSION_COOKIE_SECURE", default=True, cast=bool
    )
    CSRF_COOKIE_SECURE = config(
        "CSRF_COOKIE_SECURE", default=True, cast=bool
    )
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "no-referrer-when-downgrade"

    SECURE_SSL_REDIRECT = config(
        "SECURE_SSL_REDIRECT", default=False, cast=bool
    )

    SECURE_HSTS_SECONDS = config(
        "SECURE_HSTS_SECONDS", default=0, cast=int
    )
    SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
        "SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False, cast=bool
    )
    SECURE_HSTS_PRELOAD = config(
        "SECURE_HSTS_PRELOAD", default=False, cast=bool
    )
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')


# Authentication
# AUTH_USER_MODEL = "accounts.User"
# LOGIN_REDIRECT_URL = "accounts:login"
# LOGOUT_REDIRECT_URL = "home"
# LOGIN_URL = "accounts:login"
LEAFLET_CONFIG = {
    'DEFAULT_CENTER': (34.2022718, 51.623985),
    'DEFAULT_ZOOM': 4,
    'MIN_ZOOM': 3,
    'MAX_ZOOM': 18,
}