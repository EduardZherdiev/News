from rest_framework.viewsets import ReadOnlyModelViewSet
from ..models import Material,Category,Tag
from ..services import MaterialQueryService
from .serializers import MaterialSerializer,CategorySerializer,TagSerializer
class MaterialViewSet(ReadOnlyModelViewSet):
 serializer_class=MaterialSerializer
 def get_queryset(self): return MaterialQueryService.sorted(MaterialQueryService.accessible(self.request.user),self.request.query_params.get("sort"))
class CategoryViewSet(ReadOnlyModelViewSet): queryset=Category.objects.all(); serializer_class=CategorySerializer
class TagViewSet(ReadOnlyModelViewSet): queryset=Tag.objects.all(); serializer_class=TagSerializer

from rest_framework.views import APIView
from rest_framework.response import Response
from apps.core.utils import clean_query
from ..search import SearchService
class MaterialSearchAPI(APIView):
 def get(self,request): return Response(MaterialSerializer(SearchService.search(clean_query(request.query_params.get("q")),request.user),many=True).data)
class CategoryMaterialsAPI(APIView):
 def get(self,request,slug):
  category=Category.objects.filter(slug=slug).first()
  if not category: return Response({"detail":"Категорію не знайдено."},status=404)
  return Response(MaterialSerializer(MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(category=category),request.query_params.get("sort")),many=True).data)
class TagMaterialsAPI(APIView):
 def get(self,request,slug):
  tag=Tag.objects.filter(slug=slug).first()
  if not tag: return Response({"detail":"Тег не знайдено."},status=404)
  return Response(MaterialSerializer(MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(tags=tag),request.query_params.get("sort")),many=True).data)
