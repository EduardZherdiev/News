from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.materials.models import Material
from apps.users.permissions import IsActiveUser
from ..services import create_comment
from .serializers import CommentSerializer
class CommentCreate(APIView):
 permission_classes=[IsActiveUser]
 def get_permissions(self):
  return [] if self.request.method == "GET" else [IsActiveUser()]
 def get(self,request,material_id):
  from ..models import Comment
  from django.db.models import Q
  queryset=Comment.objects.filter(material_id=material_id).filter(
   Q(status="published") | Q(user=request.user if request.user.is_authenticated else None)
  ).order_by("created_at")
  return Response(CommentSerializer(queryset,many=True).data)
 def post(self,request,material_id):
  material=Material.objects.filter(pk=material_id,status="published").first()
  if not material: return Response({"detail":"Матеріал не знайдено."},status=404)
  try: c=create_comment(user=request.user,material=material,body=request.data.get("body","")); return Response({"comment_id":c.pk,"status":c.status,"message":"Коментар прийнято.","moderation_state":c.status},status=201)
  except Exception as exc: return Response({"detail":str(exc)},status=400)
