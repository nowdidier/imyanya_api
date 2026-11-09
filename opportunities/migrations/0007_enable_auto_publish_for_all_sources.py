from django.db import migrations, models


def enable_auto_publish_for_existing_sources(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    OpportunitySource.objects.update(auto_publish=True)


class Migration(migrations.Migration):
    dependencies = [("opportunities", "0006_enable_job_in_rwanda_auto_publish")]

    operations = [
        migrations.AlterField(
            model_name="opportunitysource",
            name="auto_publish",
            field=models.BooleanField(
                default=True,
                help_text="Publish validated results without a staff review.",
            ),
        ),
        migrations.RunPython(
            enable_auto_publish_for_existing_sources,
            migrations.RunPython.noop,
        ),
    ]
