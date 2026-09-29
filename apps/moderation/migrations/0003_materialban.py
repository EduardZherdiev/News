from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("moderation", "0002_initial"),
        ("materials", "0007_alter_category_slug_alter_material_slug_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="MaterialBan",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reason", models.TextField()),
                ("source", models.CharField(choices=[("automatic", "Автоматично"), ("administrator", "Адміністратор")], default="administrator", max_length=20)),
                ("status", models.CharField(choices=[("active", "Активний"), ("revoked", "Скасований")], default="active", max_length=20)),
                ("previous_status", models.CharField(default="published", max_length=20)),
                ("started_at", models.DateTimeField(auto_now_add=True)),
                ("revoked_at", models.DateTimeField(blank=True, null=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_material_bans", to=settings.AUTH_USER_MODEL)),
                ("material", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="material_bans", to="materials.material")),
                ("revoked_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="revoked_material_bans", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddConstraint(
            model_name="materialban",
            constraint=models.UniqueConstraint(condition=models.Q(("status", "active")), fields=("material",), name="unique_active_material_ban"),
        ),
    ]
