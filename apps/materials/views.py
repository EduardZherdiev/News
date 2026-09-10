from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404,redirect,render
from .models import Material,Category,Tag
from .services import MaterialQueryService,increment_view_count
from .search import SearchService
def home(request):
 qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user),request.GET.get("sort")); return render(request,"materials/list.html",{"materials":Paginator(qs,12).get_page(request.GET.get("page")),"title":"Останні матеріали"})
def material_list(request,material_type=None):
 qs=MaterialQueryService.accessible(request.user);
 if material_type: qs=qs.filter(material_type=material_type)
 qs=MaterialQueryService.sorted(qs,request.GET.get("sort")); return render(request,"materials/list.html",{"materials":Paginator(qs,12).get_page(request.GET.get("page")),"title":"Матеріали"})
def category_list(request,slug):
 category=get_object_or_404(Category,slug=slug); qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(category=category),request.GET.get("sort")); return render(request,"materials/list.html",{"materials":qs,"title":category.name})
def tag_list(request,slug):
 tag=get_object_or_404(Tag,slug=slug); qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(tags=tag),request.GET.get("sort")); return render(request,"materials/list.html",{"materials":qs,"title":tag.name})
def search(request):
 q=request.GET.get("q","").strip()
 from apps.core.utils import is_valid_search_query
 if not is_valid_search_query(q):
  return redirect("materials:home")
 title=f"Пошук: {q}" if q else "Пошук новин"
 return render(request,"materials/list.html",{"materials":SearchService.search(q,request.user),"title":title,"query":q})
def detail(request,slug):
 material=get_object_or_404(MaterialQueryService.accessible(request.user),slug=slug); increment_view_count(material); material.refresh_from_db(fields=["view_count"]); return render(request,"materials/detail.html",{"material":material})
