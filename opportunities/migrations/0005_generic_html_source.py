from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("opportunities", "0004_source_trust_policy")]

    operations = [
        migrations.AlterField(
            model_name="opportunitysource",
            name="source_type",
            field=models.CharField(
                choices=[
                    ("job_in_rwanda", "Job in Rwanda"),
                    ("mifotra", "MIFOTRA e-Recruitment"),
                    ("un_rwanda", "United Nations Rwanda"),
                    ("reliefweb", "ReliefWeb"),
                    ("rss", "RSS / Atom feed"),
                    ("generic_html", "Configurable HTML board"),
                    ("manual", "Manual"),
                ],
                max_length=30,
            ),
        ),
    ]
