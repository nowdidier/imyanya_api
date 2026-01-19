"""
Imyanya Recruitment System - Part of Imyanya Platform

Author: Bui Khanh Huy
Email: khuy220@gmail.com
Copyright (c) 2023 Bui Khanh Huy

License: MIT License
See the LICENSE file in the project root for full license information.
"""

import os

from celery import Celery

# CHANGE: Updated 'imyanya_api.settings' to 'imyanya_api.settings'
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "imyanya_api.settings")

# CHANGE: Updated Celery app name to 'imyanya_api'
app = Celery("imyanya_api")

app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')