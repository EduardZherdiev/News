from django.db import migrations


def remove_materials_without_images(apps, schema_editor):
    Material = apps.get_model("materials", "Material")
    Material.objects.filter(image__isnull=True).delete()
    Material.objects.filter(image="").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("materials", "0003_alter_material_image"),
    ]

    operations = [
        migrations.RunPython(remove_materials_without_images, migrations.RunPython.noop),
    ]
