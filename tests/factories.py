from apps.users.models import CustomUser
from apps.materials.models import Material
def user(**kwargs): return CustomUser.objects.create_user(username=kwargs.pop("username","reader"),password=kwargs.pop("password","StrongPass123!"),**kwargs)
def material(**kwargs): return Material.objects.create(title=kwargs.pop("title","Міська новина"),slug=kwargs.pop("slug","miska-novyna"),body=kwargs.pop("body","Текст"),status=kwargs.pop("status","published"),**kwargs)
