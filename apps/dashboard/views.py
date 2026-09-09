from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404,redirect,render
from apps.comments.models import Comment
from apps.moderation.models import Violation
from apps.moderation.services import ModerationService
from .services import StatisticsService
@permission_required("moderation.view_violation",raise_exception=True)
def index(request): return render(request,"dashboard/index.html",{"stats":StatisticsService.summary(),"comments":Comment.objects.select_related("user","material").order_by("-created_at")[:50]})
@permission_required("comments.change_comment",raise_exception=True)
def comment_action(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id)
 if request.method=="POST": ModerationService.manual_decision(comment,request.POST.get("decision","hidden"),request.user,request.POST.get("reason",""))
 return redirect("dashboard:index")
