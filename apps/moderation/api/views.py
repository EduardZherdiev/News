from apps.users.permissions import IsPortalAdmin
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import SiteRule,ModerationRule,Violation
from ..services import get_site_rule,update_site_rule
from .serializers import SiteRuleSerializer,ModerationRuleSerializer,ViolationSerializer
class SiteRuleAPI(APIView):
 def get(self,request): return Response(SiteRuleSerializer(get_site_rule()).data)
 def put(self,request):
  if not (request.user.is_authenticated and (request.user.is_staff or request.user.groups.filter(name="Portal Administrators").exists())):
   return Response({"detail":"Недостатньо прав."},status=403)
  return Response(SiteRuleSerializer(update_site_rule(request.data.get("body",""),request.data.get("title","Правила сайту"),request.user)).data)
class ModerationRulesAPI(APIView):
 permission_classes=[IsPortalAdmin]
 def get(self,request): return Response(ModerationRuleSerializer(ModerationRule.objects.all(),many=True).data)
 def post(self,request):
  s=ModerationRuleSerializer(data=request.data)
  s.is_valid(raise_exception=True)
  return Response(ModerationRuleSerializer(s.save(created_by=request.user)).data,status=201)
class ViolationsAPI(APIView):
 permission_classes=[IsPortalAdmin]
 def get(self,request): return Response(ViolationSerializer(Violation.objects.all(),many=True).data)

from apps.comments.models import Comment
from apps.dashboard.services import StatisticsService
from ..services import ModerationService
class ModerationCommentActionsAPI(APIView):
 permission_classes=[IsPortalAdmin]
 def get(self,request): return Response({"results": [{"id": c.id,"status": c.status,"body": c.body,"material": c.material_id} for c in Comment.objects.select_related("material").order_by("-created_at")[:100]]})
 def post(self,request,comment_id=None):
  comment=Comment.objects.filter(pk=comment_id).first()
  if not comment: return Response({"detail":"Коментар не знайдено."},status=404)
  action=request.data.get("action","hide_comment"); decision={"restore_comment":"published","hide_comment":"hidden","reject_comment":"rejected","delete_comment":"deleted"}.get(action,"hidden")
  ModerationService.manual_decision(comment,decision,request.user,request.data.get("reason",""))
  return Response({"status":comment.status,"message":"Рішення збережено."})
class ModerationStatisticsAPI(APIView):
 permission_classes=[IsPortalAdmin]
 def get(self,request): return Response(StatisticsService.summary())
