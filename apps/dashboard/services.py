from django.db.models import Count,Sum
from apps.materials.models import Material
from apps.comments.models import Comment
from apps.saved.models import SavedMaterial
from apps.moderation.models import Violation,Ban
class StatisticsService:
 @staticmethod
 def summary(limit=10): return {"materials_by_views":list(Material.objects.filter(status="published").order_by("-view_count")[:limit].values("id","title","view_count")),"comments":Comment.objects.count(),"saves":SavedMaterial.objects.count(),"violations":Violation.objects.count(),"automatic_bans":Ban.objects.filter(source="automatic").count(),"manual_bans":Ban.objects.filter(source="administrator").count()}
