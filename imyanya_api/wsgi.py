"""
WSGI config for imyanya_api project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# CHANGE: Updated 'imyanya_api.settings' to 'imyanya_api.settings'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'imyanya_api.settings')

application = get_wsgi_application()

# This is often used for deployments on platforms like Vercel or Railway
app = application