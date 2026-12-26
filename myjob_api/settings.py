import os
import ssl
import ssl
import json
import base64
import platform
from datetime import datetime
from pathlib import Path
from decouple import config
import cloudinary
import firebase_admin
from firebase_admin import credentials
import pymysql
import ssl

pymysql.install_as_MySQLdb()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-m)n0iq(0d55p5$xc7t)wmn5$9-dv8zw1a3k9nwnf#v86&mu=gt')

APP_ENVIRONMENT = config('APP_ENV')

COMPANY_NAME = "Imyanya"

WEB_JOB_SEEKER_CLIENT_URL = config("WEB_JOB_SEEKER_CLIENT_URL")
WEB_EMPLOYER_CLIENT_URL = config("WEB_EMPLOYER_CLIENT_URL")

DOMAIN_CLIENT = {
    "job_seeker": WEB_JOB_SEEKER_CLIENT_URL if WEB_JOB_SEEKER_CLIENT_URL else "http://127.0.0.1:3000/",
    "employer": WEB_EMPLOYER_CLIENT_URL if WEB_EMPLOYER_CLIENT_URL else "http://localhost:3000/",
}

DEBUG = config('DEBUG', default=False, cast=bool)
APPEND_SLASH = config('APPEND_SLASH', default=True, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=lambda v: [s.strip() for s in v.split(',')])
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', cast=lambda v: [s.strip() for s in v.split(',')])

CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', cast=lambda v: [s.strip() for s in v.split(',')])
CORS_ALLOW_CREDENTIALS = True
INTERNAL_IPS = ('127.0.0.1')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'cloudinary',
    'django_admin_listfilter_dropdown',
    'ckeditor',
    'django_otp',
    'rest_framework',
    'django_filters',
    'django_extensions',
    'drf_yasg',
    'oauth2_provider',
    'social_django',
    'drf_social_oauth2',
    'celery',
    'django_celery_beat',
    'import_export',
    'common',
    'authentication',
    'info',
    'job',
    'myjob',
    'chatbot',
    'opportunities',
    'corsheaders',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django_otp.middleware.OTPMiddleware',
]

ROOT_URLCONF = 'myjob_api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'myjob_api/templates',
            BASE_DIR / 'myjob_api/templates/emails/',
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'social_django.context_processors.backends',
                'social_django.context_processors.login_redirect',
                'myjob.context_processors.get_current_user',
            ],
        },
    },
]

WSGI_APPLICATION = 'myjob_api.wsgi.application'

CKEDITOR_CONFIGS = {
    'default': {
        'toolbar_Basic': [
            ['Source', '-', 'Bold', 'Italic']
        ],
        'toolbar_YourCustomToolbarConfig': [
            {'name': 'basicstyles',
             'items': ['Bold', 'Italic', 'Underline', 'Strike', 'Subscript', 'Superscript']},
            {'name': 'paragraph',
             'items': ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent', '-',
                       'JustifyLeft', 'JustifyCenter', 'JustifyRight', 'JustifyBlock']},
            {'name': 'insert',
             'items': ['Table', 'HorizontalRule']},
            '/',
        ],
        'toolbar': 'YourCustomToolbarConfig',
        'height': 280,
        'width': '100%',
        'filebrowserUploadUrl': '/ckeditor/upload/',
        'tabSpaces': 4,
    }
}

# ── Database ──────────────────────────────────────────────────────────────────
if platform.system() == 'Windows':
    ssl_config = {'ssl': {'check_hostname': False, 'verify_mode': False}}
else:
    ssl_config = {'ssl': {'ca': config('TIDB_CA_PATH', default='/etc/ssl/certs/ca-certificates.crt')}}

DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE', default='django.db.backends.mysql'),
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT', cast=int),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            **ssl_config,
        },
    }
}

# ── Security (production) ─────────────────────────────────────────────────────
# FIX: Koyeb terminates TLS at the proxy — this header tells Django the
#      original request was HTTPS, so request.is_secure() works correctly
#      and OAuth redirect URI validation passes.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
# SameSite=None required when frontend and backend are on different domains
SESSION_COOKIE_SAMESITE = 'None'
CSRF_COOKIE_SAMESITE = 'None'

# ── Auth ──────────────────────────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

AUTH_USER_MODEL = 'authentication.User'

REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'configs.paginations.CustomPagination',
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'oauth2_provider.contrib.rest_framework.OAuth2Authentication',
        'drf_social_oauth2.authentication.SocialAuthentication',
    ),
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
}

OAUTH2_PROVIDER = {
    'SCOPES': {
        'read': 'Read scope',
        'write': 'Write scope',
    },
    'CLIENT_ID_GENERATOR_CLASS': 'oauth2_provider.generators.ClientIdGenerator',
    'ACCESS_TOKEN_EXPIRE_SECONDS': 100000,
    'PKCE_REQUIRED': False,
}

AUTHENTICATION_BACKENDS = (
    'social_core.backends.facebook.FacebookAppOAuth2',
    'social_core.backends.facebook.FacebookOAuth2',
    'social_core.backends.google.GoogleOAuth2',
    'drf_social_oauth2.backends.DjangoOAuth2',
    'django.contrib.auth.backends.ModelBackend',
)

# ── i18n ──────────────────────────────────────────────────────────────────────
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Kigali'
USE_I18N = True
USE_TZ = True

# ── Static files ──────────────────────────────────────────────────────────────
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, "myjob_api", "static")]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
CKEDITOR_UPLOAD_PATH = "uploads/"
DATA_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_REDIRECT_URL = '/'

# ── Redis ─────────────────────────────────────────────────────────────────────
SERVICE_REDIS_HOST = config('SERVICE_REDIS_HOST')
SERVICE_REDIS_PORT = config('SERVICE_REDIS_PORT', cast=int)
SERVICE_REDIS_USERNAME = config('SERVICE_REDIS_USERNAME')
SERVICE_REDIS_PASSWORD = config('SERVICE_REDIS_PASSWORD')
SERVICE_REDIS_DB = config('SERVICE_REDIS_DB', cast=int)

# ── Celery ────────────────────────────────────────────────────────────────────
# ── Celery ────────────────────────────────────────────────────────────────────
CELERY_BROKER_URL = f"rediss://{SERVICE_REDIS_USERNAME}:{SERVICE_REDIS_PASSWORD}@{SERVICE_REDIS_HOST}:{SERVICE_REDIS_PORT}/{SERVICE_REDIS_DB}"
CELERY_RESULT_BACKEND = f"rediss://{SERVICE_REDIS_USERNAME}:{SERVICE_REDIS_PASSWORD}@{SERVICE_REDIS_HOST}:{SERVICE_REDIS_PORT}/{SERVICE_REDIS_DB}"
CELERY_BROKER_USE_SSL = {'ssl_cert_reqs': ssl.CERT_REQUIRED}
CELERY_REDIS_BACKEND_USE_SSL = {'ssl_cert_reqs': ssl.CERT_REQUIRED}
CELERY_ACCEPT_CONTENT = ['application/json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TIMEZONE = 'Africa/Kigali'
DJANGO_CELERY_BEAT_TZ_AWARE = True
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'
CELERY_TASK_ALWAYS_EAGER = config('CELERY_TASK_ALWAYS_EAGER', default=False, cast=bool)

# Opportunity scanning is scheduled in the database (CELERY_BEAT_SCHEDULER
# uses the django_celery_beat DatabaseScheduler, seeded by migration
# opportunities/migrations/0003_daily_scan.py). Keep this empty so
# DatabaseScheduler.setup_schedule() doesn't duplicate DB-managed schedules.
CELERY_BEAT_SCHEDULE = {}

# ── Social auth ───────────────────────────────────────────────────────────────
SOCIAL_AUTH_FACEBOOK_DIALOG_URL = 'https://www.facebook.com/v15.0/dialog/oauth/'
SOCIAL_AUTH_FACEBOOK_OAUTH2_REVOKE_TOKEN_URL = 'https://graph.facebook.com/v15.0/me/permissions'
SOCIAL_AUTH_FACEBOOK_KEY = config('SOCIAL_AUTH_FACEBOOK_KEY')
SOCIAL_AUTH_FACEBOOK_SECRET = config('SOCIAL_AUTH_FACEBOOK_SECRET')
SOCIAL_AUTH_FACEBOOK_SCOPE = ['email']
SOCIAL_AUTH_FACEBOOK_PROFILE_EXTRA_PARAMS = {
    'fields': 'id,name,email,first_name,last_name'
}

SOCIAL_AUTH_GOOGLE_OAUTH2_REDIRECT_URI = DOMAIN_CLIENT['job_seeker'].rstrip('/')
SOCIAL_AUTH_GOOGLE_OAUTH2_TOKEN_URL = 'https://oauth2.googleapis.com/token'
SOCIAL_AUTH_GOOGLE_OAUTH2_URL = 'https://accounts.google.com/o/oauth2/auth'
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = config('SOCIAL_AUTH_GOOGLE_OAUTH2_KEY')
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = config('SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET')
GOOGLE_ALLOWED_AUDIENCES = [v.strip() for v in config(
    'GOOGLE_ALLOWED_AUDIENCES', default=SOCIAL_AUTH_GOOGLE_OAUTH2_KEY).split(',')]
SOCIAL_AUTH_GOOGLE_OAUTH2_SCOPE = [
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
]

SOCIAL_AUTH_PIPELINE = (
    'social_core.pipeline.social_auth.social_details',
    'social_core.pipeline.social_auth.social_uid',
    'social_core.pipeline.social_auth.auth_allowed',
    'authentication.pipeline.custom_social_user',
    'authentication.pipeline.custom_create_user',
    'info.pipeline.save_profile',
    'social_core.pipeline.social_auth.associate_user',
    'social_core.pipeline.social_auth.load_extra_data',
    'social_core.pipeline.user.user_details',
)

# ── Email ─────────────────────────────────────────────────────────────────────
EMAIL_HOST = config('EMAIL_HOST')
EMAIL_PORT = config('EMAIL_PORT', cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD')
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ── Cloudinary ────────────────────────────────────────────────────────────────
CLOUDINARY_CLOUD_NAME = config('CLOUDINARY_CLOUD_NAME')
CLOUDINARY_BUCKET_NAME = 'myjob-bucket'

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=config('CLOUDINARY_API_KEY'),
    api_secret=config('CLOUDINARY_API_SECRET'),
)

CLOUDINARY_PATH = "https://res.cloudinary.com/" + CLOUDINARY_CLOUD_NAME + "/image/upload/v{0}/"

CLOUDINARY_DIRECTORY = {
    "avatar": f"{CLOUDINARY_BUCKET_NAME}/avatar/",
    "cv": f"{CLOUDINARY_BUCKET_NAME}/cv/",
    "logo": f"{CLOUDINARY_BUCKET_NAME}/logo/",
    "cover_image": f"{CLOUDINARY_BUCKET_NAME}/cover_image/",
    "company_image": f"{CLOUDINARY_BUCKET_NAME}/company_image/",
    "career_image": f"{CLOUDINARY_BUCKET_NAME}/career_image/",
    "web_banner": f"{CLOUDINARY_BUCKET_NAME}/banners/web_banners/",
    "mobile_banner": f"{CLOUDINARY_BUCKET_NAME}/banners/mobile_banners/",
    "system": f"{CLOUDINARY_BUCKET_NAME}/system/",
    "icons": f"{CLOUDINARY_BUCKET_NAME}/icons/",
    "about_us": f"{CLOUDINARY_BUCKET_NAME}/about_us/",
}

# ── Firebase ──────────────────────────────────────────────────────────────────
FIREBASE_CONFIG = {
    "apiKey": config('FIREBASE_API_KEY', default=''),
    "authDomain": config('FIREBASE_AUTH_DOMAIN', default=''),
    "projectId": config('FIREBASE_PROJECT_ID', default=''),
    "storageBucket": config('FIREBASE_STORAGE_BUCKET', default=''),
    "messagingSenderId": config('FIREBASE_MESSAGING_SENDER_ID', default=''),
    "appId": config('FIREBASE_APP_ID', default=''),
    "databaseURL": config('FIREBASE_DATABASE_URL', default=''),
}

FIREBASE_SERVER_CONFIG = {}
FIREBASE_CREDENTIALS_BASE64 = config('FIREBASE_CREDENTIALS_BASE64', default='')
FIREBASE_CREDENTIALS_PATH = config('FIREBASE_CREDENTIALS_PATH', default='')

if FIREBASE_CREDENTIALS_BASE64:
    try:
        decoded = base64.b64decode(FIREBASE_CREDENTIALS_BASE64).decode('utf-8')
        data = json.loads(decoded)
        if data.get('type') == 'service_account':
            FIREBASE_SERVER_CONFIG = data
    except Exception as e:
        print(f"Warning: Failed to load Firebase credentials from base64: {e}")

elif FIREBASE_CREDENTIALS_PATH and os.path.exists(FIREBASE_CREDENTIALS_PATH):
    try:
        with open(FIREBASE_CREDENTIALS_PATH, "r") as f:
            data = json.load(f)
        if data.get('type') == 'service_account':
            FIREBASE_SERVER_CONFIG = data
    except Exception as e:
        print(f"Warning: Failed to load Firebase credentials from file: {e}")

if FIREBASE_SERVER_CONFIG:
    cred = credentials.Certificate(FIREBASE_SERVER_CONFIG)
    firebase_admin.initialize_app(cred, {
        'databaseURL': config('FIREBASE_DATABASE_URL', default='')
    })

# ── Opportunity automation ────────────────────────────────────────────────────
OPPORTUNITY_AUTO_PUBLISH = config('OPPORTUNITY_AUTO_PUBLISH', default=True, cast=bool)
OPPORTUNITY_DAILY_PUBLISH_TARGET = config(
    'OPPORTUNITY_DAILY_PUBLISH_TARGET', default=10, cast=int
)
OPPORTUNITY_AUTOMATION_TOKEN = config('OPPORTUNITY_AUTOMATION_TOKEN', default='')
OPPORTUNITY_SCAN_LOCK_MINUTES = config('OPPORTUNITY_SCAN_LOCK_MINUTES', default=180, cast=int)
OPPORTUNITY_USER_AGENT = config(
    'OPPORTUNITY_USER_AGENT',
    default='ImyanyaOpportunityBot/1.0 (+https://imyanya.rw; opportunities@imyanya.rw)'
)
OPPORTUNITY_REQUEST_TIMEOUT = config('OPPORTUNITY_REQUEST_TIMEOUT', default=25, cast=int)
OPPORTUNITY_RATE_LIMIT_SECONDS = config('OPPORTUNITY_RATE_LIMIT_SECONDS', default=1.0, cast=float)
OPPORTUNITY_MAX_DESCRIPTION_CHARS = config('OPPORTUNITY_MAX_DESCRIPTION_CHARS', default=2500, cast=int)
OPPORTUNITY_LINK_VALIDATION = config('OPPORTUNITY_LINK_VALIDATION', default=True, cast=bool)
OPPORTUNITY_AI_PROVIDER = config('OPPORTUNITY_AI_PROVIDER', default='none')
OPPORTUNITY_AI_MODEL = config('OPPORTUNITY_AI_MODEL', default='')
OPPORTUNITY_CRON_TOKEN = config('OPPORTUNITY_CRON_TOKEN', default='')
RELIEFWEB_APPNAME = config('RELIEFWEB_APPNAME', default='')
OPENAI_API_KEY = config('OPENAI_API_KEY', default='')
OPENAI_BASE_URL = config('OPENAI_BASE_URL', default='https://api.openai.com/v1')
OLLAMA_BASE_URL = config('OLLAMA_BASE_URL', default='http://localhost:11434')

# ── Misc ──────────────────────────────────────────────────────────────────────
REDIRECT_LOGIN_CLIENT = "dang-nhap"

MYJOB_AUTH = {
    "VERIFY_EMAIL_LINK_EXPIRE_SECONDS": 7200,
    "RESET_PASSWORD_EXPIRE_SECONDS": 7200,
    "TIME_REQUIRED_FORGOT_PASSWORD": 120,
}

AUTH_EMAIL_SEND_ASYNC = config('AUTH_EMAIL_SEND_ASYNC', default=False, cast=bool)

REDIS_JOB_TITLE_EXPIRE_SECONDS = 14400

SMS_BASE_URL = "https://qy1kdr.api.infobip.com"
SMS_API_KEY = config('SMS_API_KEY')

JSON_PATH = os.path.join(BASE_DIR, 'myjob_api')
