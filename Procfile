web: python manage.py migrate --noinput && python manage.py collectstatic --noinput && { python manage.py check_auth || true; } && gunicorn myjob_api.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120
worker: celery -A myjob_api.celery worker --loglevel=info --concurrency=2
beat: celery -A myjob_api.celery beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
