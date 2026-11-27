from django.conf import settings
from django.core.validators import MinValueValidator,MaxValueValidator,RegexValidator
from django.db import models
class SiteSettings(models.Model):
 FONT_CHOICES=[("dm_sans","DM Sans"),("manrope","Manrope"),("system","Системний"),("serif","Georgia")]
 THEME_CHOICES=[("light","Світла"),("dark","Темна")]
 singleton_key=models.CharField("Ключ налаштувань",max_length=20,unique=True,default="default"); theme_mode=models.CharField("Режим теми",max_length=10,choices=THEME_CHOICES,default="light"); background_color=models.CharField("Колір фону",max_length=7,default="#f7f8fa",validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")]); text_color=models.CharField("Колір тексту",max_length=7,default="#1f2937",validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")]); accent_color=models.CharField("Акцентний колір",max_length=7,default="#ff6b4a",validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")]); primary_color=models.CharField("Основний колір",max_length=7,default="#172033",validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$")]); font_family=models.CharField("Шрифт сайту",max_length=20,choices=FONT_CHOICES,default="dm_sans"); base_font_size=models.PositiveIntegerField("Базовий розмір шрифту",default=16,validators=[MinValueValidator(12),MaxValueValidator(24)]); updated_by=models.ForeignKey(settings.AUTH_USER_MODEL,verbose_name="Змінив",null=True,blank=True,on_delete=models.SET_NULL); created_at=models.DateTimeField("Створено",auto_now_add=True); updated_at=models.DateTimeField("Оновлено",auto_now=True)
 class Meta: constraints=[models.CheckConstraint(condition=models.Q(singleton_key="default"),name="site_settings_singleton_key_default")]

 @property
 def font_family_css(self):
  return {"dm_sans":"'DM Sans', system-ui, sans-serif", "manrope":"'Manrope', system-ui, sans-serif", "system":"system-ui, sans-serif", "serif":"Georgia, serif"}.get(self.font_family, "'DM Sans', system-ui, sans-serif")
