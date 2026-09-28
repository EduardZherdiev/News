from datetime import timedelta
from collections import Counter
from django.db.models import Count,Q
from django.utils import timezone
from apps.materials.models import Material,Tag
from .models import ViewHistory
class ViewHistoryService:
 @staticmethod
 def record(user,material,interval=timedelta(minutes=30)):
  if ViewHistory.objects.filter(user=user,material=material,viewed_at__gte=timezone.now()-interval).exists(): return False
  ViewHistory.objects.create(user=user,material=material); return True
 @staticmethod
 def tag_statistics(user):
  tags=list(Tag.objects.filter(materials__view_history__user=user).annotate(view_count=Count("materials__view_history",filter=Q(materials__view_history__user=user))).values("id","name","slug","view_count").order_by("-view_count","name"))
  maximum=max((tag["view_count"] for tag in tags),default=0)
  for tag in tags: tag["chart_width"]=max(4,round(tag["view_count"]/maximum*100)) if maximum else 0
  return tags
class RecommendationService:
 @staticmethod
 def for_user(user,limit=20,material_type=None):
  base=Material.objects.filter(status="published",access_level__in=["public","authenticated"]).prefetch_related("tags")
  if material_type: base=base.filter(material_type=material_type)
  histories=list(ViewHistory.objects.filter(user=user).select_related("material").prefetch_related("material__tags").order_by("-viewed_at")[:200])
  tag_weights=Counter(t.pk for history in histories for t in history.material.tags.all())
  category_weights=Counter(history.material.category_id for history in histories if history.material.category_id)
  viewed_ids={history.material_id for history in histories}
  now=timezone.now(); scored=[]
  for m in base:
   tag_score=sum(tag_weights.get(tag.pk,0)*3 for tag in m.tags.all()); category_score=category_weights.get(m.category_id,0) if m.category_id else 0; popularity_score=min(m.view_count/100,10); age=max((now-(m.published_at or m.created_at)).days,0); freshness_score=max(0,10-age/30); scored.append((tag_score+category_score+popularity_score+freshness_score,m))
  ranked=[m for _,m in sorted(scored,key=lambda x:(-x[0],-(x[1].published_at or x[1].created_at).timestamp(),-x[1].pk)) if m.pk not in viewed_ids]
  if len(ranked)<limit: ranked.extend(m for _,m in sorted(scored,key=lambda x:(-(x[1].published_at or x[1].created_at).timestamp(),-x[1].pk)) if m.pk in viewed_ids and m not in ranked)
  return ranked[:limit]
