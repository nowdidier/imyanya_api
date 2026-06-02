#!/bin/sh

# Decode Firebase credentials from base64 env var
if [ -n "$FIREBASE_CREDENTIALS_BASE64" ]; then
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

# Create superuser if it doesn't exist yet
python manage.py shell -c "
from authentication.models import User
if not User.objects.filter(email='nowdidier@gmail.com').exists():
    User.objects.create_superuser(
        email='nowdidier@gmail.com',
        password='BlessMe@2026',
        full_name='admin'
    )
    print('Superuser created successfully.')
else:
    print('Superuser already exists, skipping.')
"

exec gunicorn myjob_api.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 4 --timeout 120
