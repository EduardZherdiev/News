from django.contrib.auth.models import AbstractUser
class CustomUser(AbstractUser):
    class Meta: permissions=[("manage_portal", "Can manage city portal")]
