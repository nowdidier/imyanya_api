import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myjob_api.settings")

app = Celery("myjob_api")
app.config_from_object("django.conf:settings", namespace="CELERY")
# console is a plain namespace package (not an installed app), so
# autodiscover cannot find its task modules on its own. List them
# explicitly so the worker registers every task.
app.autodiscover_tasks([
    "console.jobs.queue_mail",
    "console.jobs.queue_auth",
    "console.jobs.queue_job",
    "console.jobs.queue_notification",
    "console.jobs.queue_setup",
    "opportunities",
])


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
