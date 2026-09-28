from django.db import models
from django.db.models import Count
from apps.materials.models import Material
from apps.comments.models import Comment
from apps.saved.models import SavedMaterial
from apps.moderation.models import Violation,Ban
class StatisticsService:
 @staticmethod
 def _with_chart_width(items,field):
  maximum=max((item[field] for item in items),default=0)
  count=len(items)
  for index,item in enumerate(items):
   item["metric_value"]=item[field]
   item["chart_width"]=max(4,round(item[field]/maximum*100)) if maximum else 0
   item["graph_x"]=round((index/(count-1))*100,2) if count>1 else 50
   item["graph_y"]=round(item[field]/maximum*100,2) if maximum else 0
  points=" ".join(f"{item['graph_x']},{100-item['graph_y']}" for item in items)
  for item in items: item["graph_points"]=points
  return items
 @staticmethod
 def summary(limit=10):
  published=Material.objects.filter(status="published")
  by_views=list(published.order_by("-view_count","-published_at")[:limit].values("id","slug","title","view_count"))
  by_comments=list(published.annotate(comment_count=Count("comments",filter=~models.Q(comments__status="deleted"))).order_by("-comment_count","-published_at")[:limit].values("id","slug","title","comment_count"))
  by_saves=list(published.annotate(save_count=Count("saved_by")).order_by("-save_count","-published_at")[:limit].values("id","slug","title","save_count"))
  return {
   "materials_by_views":StatisticsService._with_chart_width(by_views,"view_count"),
   "materials_by_comments":StatisticsService._with_chart_width(by_comments,"comment_count"),
   "materials_by_saves":StatisticsService._with_chart_width(by_saves,"save_count"),
   "comments":Comment.objects.count(),"saves":SavedMaterial.objects.count(),"violations":Violation.objects.count(),
   "automatic_bans":Ban.objects.filter(source="automatic").count(),"manual_bans":Ban.objects.filter(source="administrator").count(),
  }
