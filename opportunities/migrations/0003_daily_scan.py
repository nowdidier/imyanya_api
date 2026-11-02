from django.db import migrations


SCAN_TASK = "opportunities.tasks.scan_all_sources"
CANONICAL_NAME = "Scan opportunity sources (daily)"
SEED_SLUGS = (
    "job-in-rwanda",
    "mifotra",
    "un-rwanda",
    "reliefweb-jobs",
    "reliefweb-training",
)
DAILY_MINUTES = 1440
HOURLY_MINUTES = 60


def switch_to_daily(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    IntervalSchedule = apps.get_model("django_celery_beat", "IntervalSchedule")
    PeriodicTask = apps.get_model("django_celery_beat", "PeriodicTask")

    OpportunitySource.objects.filter(slug__in=SEED_SLUGS).update(
        scan_interval_minutes=DAILY_MINUTES
    )

    interval, _ = IntervalSchedule.objects.get_or_create(
        every=DAILY_MINUTES,
        period="minutes",
    )

    # Consolidate: drop rows that were seeded by older migrations or synced
    # from CELERY_BEAT_SCHEDULE so the scan runs on exactly one periodic task.
    PeriodicTask.objects.filter(task=SCAN_TASK).exclude(name=CANONICAL_NAME).delete()
    PeriodicTask.objects.update_or_create(
        name=CANONICAL_NAME,
        defaults={
            "task": SCAN_TASK,
            "interval": interval,
            "enabled": True,
        },
    )


def switch_back_to_hourly(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    IntervalSchedule = apps.get_model("django_celery_beat", "IntervalSchedule")
    PeriodicTask = apps.get_model("django_celery_beat", "PeriodicTask")

    OpportunitySource.objects.filter(slug__in=SEED_SLUGS).update(
        scan_interval_minutes=HOURLY_MINUTES
    )

    interval, _ = IntervalSchedule.objects.get_or_create(
        every=HOURLY_MINUTES,
        period="minutes",
    )
    PeriodicTask.objects.filter(task=SCAN_TASK).delete()
    PeriodicTask.objects.create(
        name="Scan opportunity sources (hourly)",
        task=SCAN_TASK,
        interval=interval,
        enabled=True,
    )


class Migration(migrations.Migration):
    dependencies = [
        ("opportunities", "0002_seed_sources"),
    ]

    operations = [
        migrations.RunPython(switch_to_daily, switch_back_to_hourly),
    ]
