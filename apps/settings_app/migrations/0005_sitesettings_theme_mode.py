from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("settings_app", "0004_sitesettings_visual_options"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="theme_mode",
            field=models.CharField(
                choices=[("light", "Світла"), ("dark", "Темна")],
                default="light",
                max_length=10,
                verbose_name="Режим теми",
            ),
        ),
    ]
