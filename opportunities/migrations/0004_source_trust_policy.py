from django.db import migrations, models


def classify_seeded_sources(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    policies = {
        "mifotra": ("primary", True),
        "un-rwanda": ("international", True),
        "job-in-rwanda": ("discovery", False),
        "reliefweb-jobs": ("international", False),
        "reliefweb-training": ("international", False),
    }
    for slug, (tier, auto_publish) in policies.items():
        OpportunitySource.objects.filter(slug=slug).update(
            source_tier=tier, auto_publish=auto_publish
        )


class Migration(migrations.Migration):
    dependencies = [("opportunities", "0003_daily_scan")]

    operations = [
        migrations.AddField(
            model_name="opportunitysource",
            name="source_tier",
            field=models.CharField(
                choices=[
                    ("primary", "Primary / official"),
                    ("international", "International / development"),
                    ("discovery", "Discovery / aggregator"),
                ],
                default="discovery",
                help_text="Controls the trust label shown to reviewers.",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="opportunitysource",
            name="auto_publish",
            field=models.BooleanField(
                default=False,
                help_text="Publish validated results without a staff review. Keep disabled for discovery sources.",
            ),
        ),
        migrations.RunPython(classify_seeded_sources, migrations.RunPython.noop),
    ]
