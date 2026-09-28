from django.contrib.auth.models import AbstractUser
from django.db import models
class CustomUser(AbstractUser):
    first_name=None
    last_name=None
    class Meta: permissions=[("manage_portal", "Can manage city portal")]
