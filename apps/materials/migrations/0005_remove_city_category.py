from django.db import migrations


def remove_city_category(apps, schema_editor):
    Category = apps.get_model("materials", "Category")
    Category.objects.filter(slug="city").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("materials", "0004_remove_materials_without_images"),
    ]

    operations = [
        migrations.RunPython(remove_city_category, migrations.RunPython.noop),
    ]
