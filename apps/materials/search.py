from django.db.models import Q
from apps.core.utils import clean_query, is_valid_search_query
from .services import MaterialQueryService
class SearchService:
 @staticmethod
 def search(query,user=None):
  query=clean_query(query)
  if not is_valid_search_query(query): return MaterialQueryService.accessible(user).none()
  return MaterialQueryService.accessible(user).filter(Q(title__icontains=query)|Q(excerpt__icontains=query)|Q(body__icontains=query)).distinct()
