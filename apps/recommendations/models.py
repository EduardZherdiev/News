from django.conf import settings
from django.db import models
class ViewHistory(models.Model):
 user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="view_history"); material=models.ForeignKey("materials.Material",on_delete=models.CASCADE,related_name="view_history"); viewed_at=models.DateTimeField(auto_now_add=True)
 class Meta: indexes=[models.Index(fields=["user","viewed_at"]),models.Index(fields=["material","viewed_at"])]
