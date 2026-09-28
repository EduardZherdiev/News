from django.db import migrations

class Migration(migrations.Migration):
    dependencies=[("users","0003_remove_customuser_theme")]
    operations=[
        migrations.RemoveField(model_name="customuser",name="first_name"),
        migrations.RemoveField(model_name="customuser",name="last_name"),
    ]
