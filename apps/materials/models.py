from django.conf import settings
from django.db import models
class Category(models.Model):
 name=models.CharField("Назва",max_length=120,unique=True); slug=models.SlugField("Технічний ідентифікатор",max_length=140,unique=True); description=models.TextField("Опис",blank=True); created_at=models.DateTimeField("Створено",auto_now_add=True); updated_at=models.DateTimeField("Оновлено",auto_now=True)
 class Meta: ordering=["name"]
 def __str__(self): return self.name
class Tag(models.Model):
 name=models.CharField("Назва",max_length=80,unique=True); slug=models.SlugField("Технічний ідентифікатор",max_length=100,unique=True); created_at=models.DateTimeField("Створено",auto_now_add=True); updated_at=models.DateTimeField("Оновлено",auto_now=True)
 def __str__(self): return self.name
class Material(models.Model):
 TYPES=[("news","Новина"),("article","Стаття")]; STATUSES=[("draft","Чернетка"),("published","Опубліковано"),("archived","Архів"),("deleted","Видалено")]; ACCESS=[("public","Відкритий"),("authenticated","Для користувачів")]
 material_type=models.CharField("Тип матеріалу",max_length=20,choices=TYPES,default="news"); title=models.CharField("Заголовок",max_length=255); slug=models.SlugField("Технічний ідентифікатор",max_length=280,unique=True,db_index=True); excerpt=models.TextField("Короткий опис",blank=True); body=models.TextField("Текст матеріалу"); author=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Автор",null=True,blank=True,on_delete=models.SET_NULL,related_name="materials"); created_at=models.DateTimeField("Створено",auto_now_add=True); published_at=models.DateTimeField("Дата публікації",null=True,blank=True); updated_at=models.DateTimeField("Оновлено",auto_now=True); status=models.CharField("Статус",max_length=20,choices=STATUSES,default="draft",db_index=True); access_level=models.CharField("Доступ",max_length=20,choices=ACCESS,default="public"); image=models.ImageField("Локальне зображення",upload_to="materials/",blank=True,null=True); image_url=models.URLField("Посилання на зображення",blank=True); view_count=models.PositiveIntegerField("Перегляди",default=0); category=models.ForeignKey(Category,verbose_name="Тема",null=True,blank=True,on_delete=models.SET_NULL,related_name="materials"); tags=models.ManyToManyField(Tag,verbose_name="Теги",blank=True,related_name="materials")
 class Meta: indexes=[models.Index(fields=["status","published_at"]),models.Index(fields=["material_type","published_at"]),models.Index(fields=["author"]),models.Index(fields=["category"]),models.Index(fields=["view_count"])]
 def __str__(self): return self.title
