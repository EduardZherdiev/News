from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies=[("users","0001_initial")]
    operations=[migrations.AddField(model_name="customuser",name="theme",field=models.CharField(choices=[("light","Світла"),("dark","Темна")],default="light",max_length=10))]
