from django.db import transaction
from django.utils import timezone
from .models import ExternalSource,ImportedMaterial
from .adapters import FeedAdapter
class ImportService:
 def __init__(self,adapter=None): self.adapter=adapter or FeedAdapter()
 def preview(self,source):
  try:
   entries=self.adapter.fetch(source.feed_url); source.last_fetched_at=timezone.now(); source.save(update_fields=["last_fetched_at"]); return entries
  except Exception as exc: raise ValueError("Не вдалося отримати стрічку джерела.") from exc
 @transaction.atomic
 def import_entry(self,source,entry,user=None):
  obj,_=ImportedMaterial.objects.get_or_create(external_source=source,external_id=entry.external_id,defaults={"title":entry.title[:255],"url":entry.url,"raw_data":{"summary":entry.summary},"status":"approved"})
  if obj.material_id: return obj.material
  from apps.materials.services import save_material
  from apps.materials.models import Material
  material=save_material(Material(title=entry.title[:255],excerpt=entry.summary,body=entry.summary,author=user,status="draft")); obj.material=material; obj.status="imported"; obj.imported_at=timezone.now(); obj.save(update_fields=["material","status","imported_at"]); return material
