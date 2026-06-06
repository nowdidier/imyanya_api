import os
import json
import base64
from pathlib import Path
from urllib.parse import urlparse, unquote, parse_qsl
from decouple import config
import cloudinary
import firebase_admin
from firebase_admin import credentials

# ==============================
# BASE
# ==============================

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-m)n0iq(0d55p5$xc7t)wmn5$9-dv8zw1a3k9nwnf#v86&mu=gt')

APP_ENVIRONMENT = config('APP_ENV', default='development')

COMPANY_NAME = "Imyanya"

WEB_JOB_SEEKER_CLIENT_URL = config("WEB_JOB_SEEKER_CLIENT_URL", default="http://localhost:3000/")
WEB_EMPLOYER_CLIENT_URL = config("WEB_EMPLOYER_CLIENT_URL", default="http://localhost:3001/")

DOMAIN_CLIENT = {
    "job_seeker": WEB_JOB_SEEKER_CLIENT_URL,
    "employer": WEB_EMPLOYER_CLIENT_URL,
}

DEBUG = config('DEBUG', default=False, cast=bool)
APPEND_SLASH = config('APPEND_SLASH', default=True, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=lambda v: [s.strip() for s in v.split(',')])
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', cast=lambda v: [s.strip() for s in v.split(',')])

CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', cast=lambda v: [s.strip() for s in v.split(',')])
CORS_ALLOW_CREDENTIALS = True
INTERNAL_IPS = ('127.0.0.1',)

# ==============================
# INSTALLED APPS
# ==============================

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
    'corsheaders',
    # internal apps
    'common',
    'authentication',
    'info',
    'job',
    'myjob',
    'chatbot',
]

# ==============================
# MIDDLEWARE
# ==============================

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
        }
    },
]

WSGI_APPLICATION = 'myjob_api.wsgi.application'

# ==============================
# CKEDITOR
# ==============================

CKEDITOR_CONFIGS = {
    'default': {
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
        'tabSpaces': 4,
    }
}

# ==============================
# DATABASE
# ==============================

def database_config_from_url(database_url):
    parsed = urlparse(database_url)
    scheme = parsed.scheme.split('+', 1)[0]
    engine_by_scheme = {
        'postgres': 'django.db.backends.postgresql',
        'postgresql': 'django.db.backends.postgresql',
        'mysql': 'django.db.backends.mysql',
    }
    engine = engine_by_scheme.get(scheme)
    if engine is None:
        raise Exception(f"Unsupported DATABASE_URL scheme: {parsed.scheme}")

    db_config = {
        'ENGINE': engine,
        'NAME': unquote(parsed.path.lstrip('/')),
    }
    if parsed.username:
        db_config['USER'] = unquote(parsed.username)
    if parsed.password:
        db_config['PASSWORD'] = unquote(parsed.password)
    if parsed.hostname:
        db_config['HOST'] = parsed.hostname
    if parsed.port:
        db_config['PORT'] = parsed.port

    query_params = dict(parse_qsl(parsed.query))
    if engine == 'django.db.backends.postgresql' and query_params.get('sslmode'):
        db_config['OPTIONS'] = {'sslmode': query_params['sslmode']}
    elif engine == 'django.db.backends.mysql' and (query_params.get('ssl_mode') or query_params.get('ssl-mode')):
        db_config['OPTIONS'] = {'ssl_mode': query_params.get('ssl_mode') or query_params.get('ssl-mode')}

    return db_config


DATABASE_URL = config('DATABASE_URL', default='').strip()

if DATABASE_URL:
    default_database = database_config_from_url(DATABASE_URL)
else:
    default_database = {
        'ENGINE': config('DB_ENGINE', default='django.db.backends.mysql'),
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT', cast=int),
        'OPTIONS': {
            'ssl_mode': 'VERIFY_IDENTITY',
            'ssl': {
                'ca': '/etc/ssl/certs/ca-certificates.crt',
            },
        },
    }

DB_CA_CERT = config('DB_CA_CERT', default='').strip()
if DB_CA_CERT:
    db_ca_cert_path = Path(DB_CA_CERT)
    if not db_ca_cert_path.is_absolute():
        db_ca_cert_path = BASE_DIR / db_ca_cert_path
    database_options = default_database.setdefault('OPTIONS', {})
    if default_database['ENGINE'] == 'django.db.backends.postgresql':
        database_options['sslrootcert'] = str(db_ca_cert_path)
    else:
        database_options.setdefault('ssl', {})['ca'] = str(db_ca_cert_path)

DATABASES = {'default': default_database}

# ==============================
# AUTH & PASSWORD
# ==============================

AUTH_USER_MODEL = 'authentication.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==============================
# REST FRAMEWORK
# ==============================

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
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend'
    ],
}

# ==============================
# OAUTH2
# ==============================

OAUTH2_PROVIDER = {
    'SCOPES': {
        'read': 'Read scope',
        'write': 'Write scope',
    },
    'CLIENT_ID_GENERATOR_CLASS': 'oauth2_provider.generators.ClientIdGenerator',
    'ACCESS_TOKEN_EXPIRE_SECONDS': 100000,
    'PKCE_REQUIRED': False,
    'CLIENT_SECRET_HASHER': 'plain',
}

AUTHENTICATION_BACKENDS = (
    'social_core.backends.facebook.FacebookAppOAuth2',
    'social_core.backends.facebook.FacebookOAuth2',
    'social_core.backends.google.GoogleOAuth2',
    'drf_social_oauth2.backends.DjangoOAuth2',
    'django.contrib.auth.backends.ModelBackend',
)

# ==============================
# SOCIAL AUTH
# ==============================

SOCIAL_AUTH_FACEBOOK_DIALOG_URL = 'https://www.facebook.com/v15.0/dialog/oauth/'
SOCIAL_AUTH_FACEBOOK_OAUTH2_REVOKE_TOKEN_URL = 'https://graph.facebook.com/v15.0/me/permissions'
SOCIAL_AUTH_FACEBOOK_KEY = config('SOCIAL_AUTH_FACEBOOK_KEY')
SOCIAL_AUTH_FACEBOOK_SECRET = config('SOCIAL_AUTH_FACEBOOK_SECRET')
SOCIAL_AUTH_FACEBOOK_SCOPE = ['email']
SOCIAL_AUTH_FACEBOOK_PROFILE_EXTRA_PARAMS = {
    'fields': 'id,name,email,first_name,last_name'
}

SOCIAL_AUTH_GOOGLE_OAUTH2_REDIRECT_URI = DOMAIN_CLIENT['job_seeker'].rstrip('/')
SOCIAL_AUTH_GOOGLE_OAUTH2_TOKEN_URL = 'https://accounts.google.com/o/oauth2/token'
SOCIAL_AUTH_GOOGLE_OAUTH2_URL = 'https://accounts.google.com/o/oauth2/auth'
SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = config('SOCIAL_AUTH_GOOGLE_OAUTH2_KEY')
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = config('SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET')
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

# ==============================
# INTERNATIONALIZATION
# ==============================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Kigali'
USE_I18N = True
USE_TZ = True

# ==============================
# STATIC FILES
# ==============================

STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'myjob_api', 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
CKEDITOR_UPLOAD_PATH = 'uploads/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_REDIRECT_URL = '/'

# ==============================
# REDIS
# ==============================

SERVICE_REDIS_HOST = config('SERVICE_REDIS_HOST')
SERVICE_REDIS_PORT = config('SERVICE_REDIS_PORT', cast=int)
SERVICE_REDIS_USERNAME = config('SERVICE_REDIS_USERNAME')
SERVICE_REDIS_PASSWORD = config('SERVICE_REDIS_PASSWORD')
SERVICE_REDIS_DB = config('SERVICE_REDIS_DB', cast=int)

# ==============================
# CELERY
# ==============================

CELERY_BROKER_URL = f"rediss://{SERVICE_REDIS_USERNAME}:{SERVICE_REDIS_PASSWORD}@{SERVICE_REDIS_HOST}:{SERVICE_REDIS_PORT}/{SERVICE_REDIS_DB}"
CELERY_RESULT_BACKEND = f"rediss://{SERVICE_REDIS_USERNAME}:{SERVICE_REDIS_PASSWORD}@{SERVICE_REDIS_HOST}:{SERVICE_REDIS_PORT}/{SERVICE_REDIS_DB}"
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TIMEZONE = 'Africa/Kigali'
DJANGO_CELERY_BEAT_TZ_AWARE = True
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'
CELERY_TASK_ALWAYS_EAGER = config('CELERY_TASK_ALWAYS_EAGER', default=False, cast=bool)

# ==============================
# EMAIL
# ==============================

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST')
EMAIL_PORT = config('EMAIL_PORT', cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD')
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_USE_SSL = config('EMAIL_USE_SSL', default=False, cast=bool)
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ==============================
# CLOUDINARY
# ==============================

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

# ==============================
# MYJOB / IMYANYA CONFIG
# ==============================

REDIRECT_LOGIN_CLIENT = "dang-nhap"

MYJOB_AUTH = {
    "VERIFY_EMAIL_LINK_EXPIRE_SECONDS": 7200,
    "RESET_PASSWORD_EXPIRE_SECONDS": 7200,
    "TIME_REQUIRED_FORGOT_PASSWORD": 120,
}

REDIS_JOB_TITLE_EXPIRE_SECONDS = 14400

SMS_BASE_URL = "https://qy1kdr.api.infobip.com"
SMS_API_KEY = config('SMS_API_KEY')

# ==============================
# FIREBASE
# ==============================

FIREBASE_CONFIG = {
    "apiKey": config('FIREBASE_API_KEY', default=''),
    "authDomain": config('FIREBASE_AUTH_DOMAIN', default=''),
    "projectId": config('FIREBASE_PROJECT_ID', default=''),
    "storageBucket": config('FIREBASE_STORAGE_BUCKET', default=''),
    "messagingSenderId": config('FIREBASE_MESSAGING_SENDER_ID', default=''),
    "appId": config('FIREBASE_APP_ID', default=''),
    "measurementId": config('FIREBASE_MEASUREMENT_ID', default=''),
    "databaseURL": config('FIREBASE_DATABASE_URL', default=''),
}

FIREBASE_CREDENTIALS_BASE64 = config('FIREBASE_CREDENTIALS_BASE64', default='').strip()
FIREBASE_CREDENTIALS_PATH = config('FIREBASE_CREDENTIALS_PATH', default='').strip()

if FIREBASE_CREDENTIALS_BASE64:
    FIREBASE_SERVER_CONFIG = json.loads(
        base64.b64decode(FIREBASE_CREDENTIALS_BASE64).decode('utf-8')
    )
elif FIREBASE_CREDENTIALS_PATH and os.path.exists(FIREBASE_CREDENTIALS_PATH):
    with open(FIREBASE_CREDENTIALS_PATH, 'r') as f:
        FIREBASE_SERVER_CONFIG = json.load(f)
else:
    FIREBASE_SERVER_CONFIG = {}

if FIREBASE_SERVER_CONFIG.get('type') == 'service_account':
    if not firebase_admin._apps:
        cred = credentials.Certificate(FIREBASE_SERVER_CONFIG)
        firebase_admin.initialize_app(cred)