from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.materials.api.serializers import MaterialSerializer
from ..services import RecommendationService
class RecommendationAPI(APIView):
 permission_classes=[IsAuthenticated]
 def get(self,request): return Response(MaterialSerializer(RecommendationService.for_user(request.user),many=True).data)
