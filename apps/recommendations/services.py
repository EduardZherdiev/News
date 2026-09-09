from datetime import timedelta
from django.db.models import Count
from django.utils import timezone
from apps.materials.models import Material
from .models import ViewHistory
class ViewHistoryService:
 @staticmethod
 def record(user,material,interval=timedelta(minutes=30)):
  if ViewHistory.objects.filter(user=user,material=material,viewed_at__gte=timezone.now()-interval).exists(): return False
  ViewHistory.objects.create(user=user,material=material); return True
class RecommendationService:
 @staticmethod
 def for_user(user,limit=20):
  base=Material.objects.filter(status="published",access_level__in=["public","authenticated"]).prefetch_related("tags")
  histories=ViewHistory.objects.filter(user=user).select_related("material").order_by("-viewed_at")[:20]
  tags={t.pk for h in histories for t in h.material.tags.all()}; cats={h.material.category_id for h in histories if h.material.category_id}
  now=timezone.now(); scored=[]
  for m in base:
   tag_score=sum(1 for t in m.tags.all() if t.pk in tags); category_score=1 if m.category_id in cats and m.category_id else 0; popularity_score=min(m.view_count/100,10); age=max((now-(m.published_at or m.created_at)).days,0); freshness_score=max(0,10-age/30); scored.append((tag_score+category_score+popularity_score+freshness_score,m))
  return [m for _,m in sorted(scored,key=lambda x:(-x[0],-(x[1].published_at or x[1].created_at).timestamp(),-x[1].pk))[:limit]]
