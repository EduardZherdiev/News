from django.contrib.auth.models import AbstractUser
from django.db import models
class CustomUser(AbstractUser):
    THEME_CHOICES=[("light","Світла"),("dark","Темна")]
    theme=models.CharField(max_length=10,choices=THEME_CHOICES,default="light")
    class Meta: permissions=[("manage_portal", "Can manage city portal")]
