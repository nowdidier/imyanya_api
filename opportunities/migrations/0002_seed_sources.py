from django.db import migrations


SOURCES = [
    {
        "name": "Job in Rwanda",
        "slug": "job-in-rwanda",
        "source_type": "job_in_rwanda",
        "base_url": "https://www.jobinrwanda.com",
        "config": {
            "listing_urls": [
                "https://www.jobinrwanda.com/jobs/all",
                "https://www.jobinrwanda.com/jobs/internships",
                "https://www.jobinrwanda.com/jobs/tender",
                "https://www.jobinrwanda.com/jobs/consultancy",
                "https://www.jobinrwanda.com/jobs/others",
            ],
            "fetch_details": True,
            "max_items_per_scan": 20,
        },
        "is_enabled": True,
    },
    {
        "name": "MIFOTRA e-Recruitment",
        "slug": "mifotra",
        "source_type": "mifotra",
        "base_url": "https://recruitment.mifotra.gov.rw",
        "config": {
            "api_url": (
                "https://recruitment.mifotra.gov.rw/api/recruitment/"
                "open-advertisements"
            ),
            "portal_url": (
                "https://recruitment.mifotra.gov.rw/applicant/advertisements"
            ),
            "fetch_requirements": True,
            "max_items_per_scan": 25,
        },
        "is_enabled": True,
    },
    {
        "name": "United Nations Rwanda",
        "slug": "un-rwanda",
        "source_type": "un_rwanda",
        "base_url": "https://rwanda.un.org",
        "config": {
            "listing_url": "https://rwanda.un.org/en/jobs",
            "max_items_per_scan": 20,
        },
        "is_enabled": True,
    },
    {
        "name": "ReliefWeb jobs",
        "slug": "reliefweb-jobs",
        "source_type": "reliefweb",
        "base_url": "https://reliefweb.int",
        "config": {
            "endpoint": "jobs",
            "kind": "job",
            "appname": "",
            "max_items_per_scan": 20,
        },
        "is_enabled": False,
    },
    {
        "name": "ReliefWeb training",
        "slug": "reliefweb-training",
        "source_type": "reliefweb",
        "base_url": "https://reliefweb.int",
        "config": {
            "endpoint": "training",
            "kind": "training",
            "appname": "",
            "max_items_per_scan": 20,
        },
        "is_enabled": False,
    },
]


def seed_sources(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    for source in SOURCES:
        OpportunitySource.objects.update_or_create(
            slug=source["slug"],
            defaults={
                "name": source["name"],
                "source_type": source["source_type"],
                "base_url": source["base_url"],
                "config": source["config"],
                "is_enabled": source["is_enabled"],
                "scan_interval_minutes": 60,
            },
        )

    IntervalSchedule = apps.get_model("django_celery_beat", "IntervalSchedule")
    PeriodicTask = apps.get_model("django_celery_beat", "PeriodicTask")

    interval, _ = IntervalSchedule.objects.get_or_create(
        every=60,
        period="minutes",
    )
    PeriodicTask.objects.update_or_create(
        name="Scan opportunity sources (hourly)",
        defaults={
            "task": "opportunities.tasks.scan_all_sources",
            "interval": interval,
            "enabled": True,
        },
    )


def unseed_sources(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    PeriodicTask = apps.get_model("django_celery_beat", "PeriodicTask")

    PeriodicTask.objects.filter(
        name="Scan opportunity sources (hourly)"
    ).delete()
    OpportunitySource.objects.filter(
        slug__in=[source["slug"] for source in SOURCES]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("opportunities", "0001_initial"),
        ("django_celery_beat", "0018_improve_crontab_helptext"),
    ]

    operations = [
        migrations.RunPython(seed_sources, unseed_sources),
    ]
