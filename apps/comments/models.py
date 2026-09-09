from django.conf import settings
from django.db import models
class Comment(models.Model):
 STATUSES=[("pending","На перевірці"),("published","Опубліковано"),("hidden","Приховано"),("deleted","Видалено"),("rejected","Відхилено")]
 user=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL,related_name="comments"); material=models.ForeignKey("materials.Material",on_delete=models.PROTECT,related_name="comments"); body=models.TextField(); status=models.CharField(max_length=20,choices=STATUSES,default="pending"); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True); moderation_locked=models.BooleanField(default=False); deleted_at=models.DateTimeField(null=True,blank=True)
 class Meta: ordering=["created_at"]
 @property
 def author_label(self): return self.user.username if self.user else "Користувач видалений"
