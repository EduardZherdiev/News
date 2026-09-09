from django.db.models import Q
from apps.core.utils import clean_query
from .services import MaterialQueryService
class SearchService:
 @staticmethod
 def search(query,user=None):
  query=clean_query(query)
  if not query: return MaterialQueryService.accessible(user).none()
  return MaterialQueryService.accessible(user).filter(Q(title__icontains=query)|Q(excerpt__icontains=query)|Q(body__icontains=query)).distinct()
