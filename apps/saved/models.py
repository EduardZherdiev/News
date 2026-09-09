from django.conf import settings
from django.db import models
class SavedMaterial(models.Model):
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="saved_materials"); material=models.ForeignKey("materials.Material",on_delete=models.CASCADE,related_name="saved_by"); created_at=models.DateTimeField(auto_now_add=True)
 class Meta: constraints=[models.UniqueConstraint(fields=["user","material"],name="unique_saved_material")]; ordering=["-created_at"]
