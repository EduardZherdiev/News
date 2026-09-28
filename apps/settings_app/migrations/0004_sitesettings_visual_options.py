from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ("settings_app", "0003_alter_sitesettings_background_color_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="accent_color",
            field=models.CharField(
                default="#ff6b4a",
                max_length=7,
                validators=[django.core.validators.RegexValidator("^#[0-9A-Fa-f]{6}$")],
                verbose_name="Акцентний колір",
            ),
        ),
        migrations.AddField(
            model_name="sitesettings",
            name="primary_color",
            field=models.CharField(
                default="#172033",
                max_length=7,
                validators=[django.core.validators.RegexValidator("^#[0-9A-Fa-f]{6}$")],
                verbose_name="Основний колір",
            ),
        ),
        migrations.AddField(
            model_name="sitesettings",
            name="font_family",
            field=models.CharField(
                choices=[
                    ("dm_sans", "DM Sans"),
                    ("manrope", "Manrope"),
                    ("system", "Системний"),
                    ("serif", "Georgia"),
                ],
                default="dm_sans",
                max_length=20,
                verbose_name="Шрифт сайту",
            ),
        ),
    ]
