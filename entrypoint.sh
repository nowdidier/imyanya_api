#!/bin/sh

# Decode Firebase credentials from base64 env var
if [ -n "$FIREBASE_CREDENTIALS_BASE64" ]; then
  mkdir -p tmp
  echo "$FIREBASE_CREDENTIALS_BASE64" | base64 -d > tmp/firebase-config.json
  echo "Firebase credentials decoded."
fi

echo "Waiting for database..."
if [ -n "$DB_HOST" ]; then
  while ! nc -z "$DB_HOST" "$DB_PORT"; do
    sleep 1
  done
fi
echo "Database is ready."

python manage.py migrate --noinput
python manage.py collectstatic --noinput

# FIX: superuser credentials are read from env vars, not hardcoded.
# Set DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD, DJANGO_SUPERUSER_FULLNAME
# in your Koyeb environment variables.
if [ -n "$DJANGO_SUPERUSER_EMAIL" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py shell -c "
import os
from authentication.models import User
email = os.environ.get('DJANGO_SUPERUSER_EMAIL')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
full_name = os.environ.get('DJANGO_SUPERUSER_FULLNAME', 'Admin')
if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(
        email=email,
        password=password,
        full_name=full_name
    )
    print('Superuser created successfully.')
else:
    print('Superuser already exists, skipping.')
"
else
  echo "Warning: DJANGO_SUPERUSER_EMAIL or DJANGO_SUPERUSER_PASSWORD not set, skipping superuser creation."
fi

exec gunicorn myjob_api.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 4 --timeout 120