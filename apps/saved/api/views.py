from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.users.permissions import IsActiveUser
from apps.materials.models import Material
from ..models import SavedMaterial
from ..services import save_material_for_user
from .serializers import SavedMaterialSerializer
class SavedMaterialList(APIView):
 permission_classes=[IsActiveUser]
 def get(self,request): return Response(SavedMaterialSerializer(SavedMaterial.objects.filter(user=request.user),many=True).data)
 def post(self,request):
  material=Material.objects.filter(pk=request.data.get("material")).first()
  if not material: return Response({"detail":"Матеріал не знайдено."},status=404)
  obj,_=save_material_for_user(request.user,material); return Response(SavedMaterialSerializer(obj).data,status=status.HTTP_200_OK)
class SavedMaterialDetail(APIView):
 permission_classes=[IsActiveUser]
 def delete(self,request,pk): SavedMaterial.objects.filter(pk=pk,user=request.user).delete(); return Response(status=204)
