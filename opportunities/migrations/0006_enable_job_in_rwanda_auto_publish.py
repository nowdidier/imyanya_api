from django.db import migrations


def enable_confirmed_source(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    OpportunitySource.objects.filter(slug="job-in-rwanda").update(auto_publish=True)


def disable_confirmed_source(apps, schema_editor):
    OpportunitySource = apps.get_model("opportunities", "OpportunitySource")
    OpportunitySource.objects.filter(slug="job-in-rwanda").update(auto_publish=False)


class Migration(migrations.Migration):
    dependencies = [("opportunities", "0005_generic_html_source")]

    operations = [
        migrations.RunPython(enable_confirmed_source, disable_confirmed_source),
    ]
