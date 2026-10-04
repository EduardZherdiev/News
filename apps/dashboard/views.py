from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.db.models import Q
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
 query=request.GET.get("q","").strip(); active_tab=request.GET.get("tab","materials") if request.GET.get("tab") in {"materials","comments"} else "materials"; comment_status=request.GET.get("comment_status",""); comment_source=request.GET.get("comment_source",""); comment_sort=request.GET.get("comment_sort","newest"); material_source=request.GET.get("material_source",""); material_sort=request.GET.get("material_sort","newest")
 comments=Comment.objects.filter(status__in=["hidden","rejected","deleted","pending"]).select_related("user","material").prefetch_related("violations","moderation_actions")
 if comment_status in {"pending","hidden","rejected","deleted"}: comments=comments.filter(status=comment_status)
 if query: comments=comments.filter(Q(body__icontains=query)|Q(material__title__icontains=query)|Q(user__username__icontains=query))
 if comment_source in {"automatic","administrator"}: comments=comments.filter(Q(violations__source=comment_source)|Q(moderation_actions__source=comment_source)).distinct()
 comments=comments.order_by({"oldest":"updated_at","material":"material__title","author":"user__username"}.get(comment_sort,"-updated_at"))
 material_bans=MaterialBan.objects.filter(status="active").select_related("material","created_by")
 if material_source in {"automatic","administrator"}: material_bans=material_bans.filter(source=material_source)
 if query: material_bans=material_bans.filter(Q(material__title__icontains=query)|Q(reason__icontains=query)|Q(created_by__username__icontains=query))
 material_bans=material_bans.order_by({"oldest":"started_at","title":"material__title","author":"created_by__username"}.get(material_sort,"-started_at"))
 comment_total=comments.count(); material_total=material_bans.count()
 return render(request,"dashboard/moderation.html",{"comments":Paginator(comments,10).get_page(request.GET.get("comment_page")),"material_bans":Paginator(material_bans,10).get_page(request.GET.get("material_page")),"comment_total":comment_total,"material_total":material_total,"active_tab":active_tab,"query":query,"comment_status":comment_status,"comment_source":comment_source,"comment_sort":comment_sort,"material_source":material_source,"material_sort":material_sort})
@permission_required("materials.change_material",raise_exception=True)
def material_action(request,ban_id):
 ban=get_object_or_404(MaterialBan,pk=ban_id,status="active")
 if request.method=="POST": restore_material(ban.material,request.user)
 return redirect("dashboard:moderation")
