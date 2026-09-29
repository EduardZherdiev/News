from django.db.models import F
from django.db import transaction
from django.utils.text import slugify
from django.utils import timezone
from .models import Material
def unique_slug(title, instance=None):
 base=slugify(title, allow_unicode=True) or "material"; candidate=base; n=2
 qs=Material.objects.all()
 if instance and instance.pk: qs=qs.exclude(pk=instance.pk)
 while qs.filter(slug=candidate).exists(): candidate=f"{base}-{n}"; n+=1
 return candidate
def save_material(material, **kwargs):
 for key,value in kwargs.items(): setattr(material,key,value)
 if not material.slug: material.slug=unique_slug(material.title,material)
 if material.status=="published" and not material.published_at: material.published_at=timezone.now()
 with transaction.atomic():
  material.save()
 return material
class MaterialQueryService:
 SORTS={"published_at":"-published_at","oldest":"published_at","author":"author__username","title":"title","views":"-view_count","tag":"tags__name"}
 @classmethod
 def accessible(cls,user=None):
  from django.db.models import Q
  q=Q(status="published") & (Q(access_level="public") | Q(access_level="authenticated", access_level__isnull=False))
  if user and getattr(user,"is_authenticated",False): return Material.objects.filter(q).distinct()
  return Material.objects.filter(status="published",access_level="public")
 @classmethod
 def sorted(cls,qs,sort=None): return qs.order_by(cls.SORTS.get(sort,"-published_at"),"-pk").distinct()
def increment_view_count(material): Material.objects.filter(pk=material.pk).update(view_count=F("view_count")+1)
def publish(material): return save_material(material,status="published",published_at=timezone.now())
def archive(material): return save_material(material,status="archived")
