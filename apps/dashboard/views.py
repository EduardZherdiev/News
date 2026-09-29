from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404,redirect,render
from apps.comments.models import Comment
from apps.moderation.models import Violation,MaterialBan
from apps.moderation.services import ModerationService,restore_material
from apps.materials.models import Material
from .services import StatisticsService
@permission_required("moderation.view_violation",raise_exception=True)
def index(request):
 stats=StatisticsService.summary()
 graph_sets=[("Перегляди",stats["materials_by_views"],"переглядів",stats["materials_by_views"][0]["view_count"] if stats["materials_by_views"] else 0),("Коментарі",stats["materials_by_comments"],"коментарів",stats["materials_by_comments"][0]["comment_count"] if stats["materials_by_comments"] else 0),("Збереження",stats["materials_by_saves"],"збережень",stats["materials_by_saves"][0]["save_count"] if stats["materials_by_saves"] else 0)]
 return render(request,"dashboard/index.html",{"stats":stats,"graph_sets":graph_sets})
@permission_required("comments.change_comment",raise_exception=True)
def comment_action(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id)
 if request.method=="POST": ModerationService.manual_decision(comment,request.POST.get("decision","hidden"),request.user,request.POST.get("reason",""))
 return redirect("dashboard:index")
@permission_required("moderation.view_violation",raise_exception=True)
def moderation_queue(request):
 comments=Comment.objects.filter(status__in=["hidden","rejected","deleted","pending"]).select_related("user","material").prefetch_related("violations","moderation_actions").order_by("-updated_at")
 material_bans=MaterialBan.objects.filter(status="active").select_related("material","created_by").order_by("-started_at")
 return render(request,"dashboard/moderation.html",{"comments":comments,"material_bans":material_bans})
@permission_required("materials.change_material",raise_exception=True)
def material_action(request,ban_id):
 ban=get_object_or_404(MaterialBan,pk=ban_id,status="active")
 if request.method=="POST": restore_material(ban.material,request.user)
 return redirect("dashboard:moderation")
