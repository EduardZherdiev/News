from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("materials", "0007_alter_category_slug_alter_material_slug_and_more")]

    operations = [
        migrations.AlterField(
            model_name="material",
            name="status",
            field=models.CharField(choices=[("draft", "Чернетка"), ("published", "Опубліковано"), ("archived", "Архів"), ("deleted", "Видалено")], db_index=True, default="draft", max_length=20, verbose_name="Статус"),
        ),
    ]
