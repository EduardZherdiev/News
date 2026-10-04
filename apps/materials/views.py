from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404,redirect,render
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .models import Material,Category,Tag
from .services import MaterialQueryService,increment_view_count,save_material
from .forms import MaterialForm
from .search import SearchService
from apps.recommendations.services import ViewHistoryService,RecommendationService
from apps.saved.models import SavedMaterial
from apps.moderation.models import MaterialBan
from apps.moderation.services import ban_material,restore_material
from apps.comments.models import Comment
from apps.moderation.models import ModerationAction,ModerationResult,Violation
from django.db import transaction
from django.utils import timezone

def _saved_ids(request):
 if not request.user.is_authenticated: return set()
 return set(SavedMaterial.objects.filter(user=request.user).values_list("material_id",flat=True))

def home(request):
 qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(material_type="news"),"-published_at")
 materials=RecommendationService.for_user(request.user,limit=3,material_type="news") if request.user.is_authenticated else list(qs[:3])
 if not materials: materials=list(qs[:3])
 return render(request,"materials/list.html",{"materials":materials,"title":"Для вас" if request.user.is_authenticated else "Останні новини","is_home":True,"saved_material_ids":_saved_ids(request)})
def material_list(request,material_type=None):
 qs=MaterialQueryService.accessible(request.user)
 category=request.GET.get("category")
 if category:
  qs=qs.filter(category__slug=category)
 selected_type=request.GET.get("type",material_type or "")
 if selected_type:
  qs=qs.filter(material_type=selected_type)
 query=request.GET.get("q","").strip()
 if query:
  qs=qs.filter(Q(title__icontains=query)|Q(excerpt__icontains=query))
 page=Paginator(MaterialQueryService.sorted(qs,request.GET.get("sort")),9).get_page(request.GET.get("page"))
 return render(request,"materials/list.html",{"materials":page,"title":"Новини" if material_type=="news" else "Статті" if material_type=="article" else "Матеріали","categories":Category.objects.all(),"selected_category":category,"selected_type":selected_type,"selected_sort":request.GET.get("sort",""),"saved_material_ids":_saved_ids(request)})
def category_list(request,slug):
 category=get_object_or_404(Category,slug=slug)
 qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(category=category),request.GET.get("sort"))
 return render(request,"materials/list.html",{"materials":Paginator(qs,9).get_page(request.GET.get("page")),"title":category.name,"categories":Category.objects.all(),"selected_category":slug,"selected_sort":request.GET.get("sort",""),"saved_material_ids":_saved_ids(request)})
def tag_list(request,slug):
 tag=get_object_or_404(Tag,slug=slug)
 qs=MaterialQueryService.sorted(MaterialQueryService.accessible(request.user).filter(tags=tag),request.GET.get("sort"))
 return render(request,"materials/list.html",{"materials":Paginator(qs,9).get_page(request.GET.get("page")),"title":tag.name,"categories":Category.objects.all(),"selected_sort":request.GET.get("sort",""),"saved_material_ids":_saved_ids(request)})
def search(request):
 q=request.GET.get("q","").strip()
 from apps.core.utils import is_valid_search_query
 if not is_valid_search_query(q):
  return redirect("materials:home")
 title=f"Пошук: {q}" if q else "Пошук новин"
 qs=MaterialQueryService.sorted(SearchService.search(q,request.user),request.GET.get("sort"))
 return render(request,"materials/list.html",{"materials":Paginator(qs,9).get_page(request.GET.get("page")),"title":title,"query":q,"categories":Category.objects.all(),"selected_sort":request.GET.get("sort",""),"saved_material_ids":_saved_ids(request)})
def detail(request,slug):
 qs=Material.objects.exclude(status="deleted") if request.user.is_staff else MaterialQueryService.accessible(request.user)
 material=get_object_or_404(qs,slug=slug)
 if material.status!="archived": increment_view_count(material)
 if request.user.is_authenticated: ViewHistoryService.record(request.user,material)
 is_saved=request.user.is_authenticated and material.saved_by.filter(user=request.user).exists()
 material.refresh_from_db(fields=["view_count"]); active_material_ban=MaterialBan.objects.filter(material=material,status="active").first()
 return render(request,"materials/detail.html",{"material":material,"is_saved":is_saved,"active_material_ban":active_material_ban})

def _editor_required(request):
 if not request.user.is_authenticated or not request.user.is_staff: raise PermissionDenied
def _material_admin(user):
 return user.is_superuser or user.has_perm("materials.delete_material") or user.groups.filter(name="Portal Administrators").exists()

@login_required
def editorial_index(request):
 _editor_required(request)
 qs=Material.objects.all() if _material_admin(request.user) else Material.objects.filter(author=request.user)
 category=request.GET.get("category")
 material_type=request.GET.get("type")
 status=request.GET.get("status")
 query=request.GET.get("q","").strip()
 if category: qs=qs.filter(category__slug=category)
 if material_type: qs=qs.filter(material_type=material_type)
 if status in {"draft","published","archived","deleted"}: qs=qs.filter(status=status)
 if query: qs=qs.filter(Q(title__icontains=query)|Q(excerpt__icontains=query))
 qs=MaterialQueryService.sorted(qs,request.GET.get("sort"))
 return render(request,"materials/editorial_index.html",{"materials":Paginator(qs,9).get_page(request.GET.get("page")),"categories":Category.objects.all(),"selected_category":category,"selected_type":material_type,"selected_status":status,"selected_sort":request.GET.get("sort",""),"query":query})

@login_required
def editorial_create(request):
 _editor_required(request)
 form=MaterialForm(request.POST or None,request.FILES or None)
 if form.is_valid():
  material=form.save(commit=False); material.author=request.user; save_material(material); form.save_m2m()
  return redirect("materials:editorial")
 return render(request,"materials/editorial_form.html",{"form":form,"title":"Додати матеріал"})

@login_required
def editorial_edit(request,material_id):
 _editor_required(request)
 qs=Material.objects.all() if _material_admin(request.user) else Material.objects.filter(author=request.user)
 material=get_object_or_404(qs,pk=material_id)
 if request.method=="POST" and request.POST.get("moderation_action"):
  if request.POST.get("moderation_action")=="restore": restore_material(material,request.user)
  else: ban_material(material,request.POST.get("moderation_reason"),request.user)
  return redirect("materials:editorial-edit",material_id=material.id)
 form=MaterialForm(request.POST or None,request.FILES or None,instance=material)
 if form.is_valid():
  material=form.save(commit=False); save_material(material); form.save_m2m()
  return redirect("materials:editorial")
 return render(request,"materials/editorial_form.html",{"form":form,"title":"Редагувати матеріал","material":material,"active_material_ban":MaterialBan.objects.filter(material=material,status="active").first(),"can_delete_material":material.author_id==request.user.id or _material_admin(request.user)})
def _hard_delete_material(material):
 comments=Comment.objects.filter(material=material)
 ModerationResult.objects.filter(comment__in=comments).delete()
 Violation.objects.filter(comment__in=comments).delete()
 ModerationAction.objects.filter(comment__in=comments).update(comment=None)
 comments.delete()
 material.delete()
@login_required
def editorial_delete(request,material_id):
 _editor_required(request)
 material=get_object_or_404(Material,pk=material_id)
 if material.author_id!=request.user.id and not _material_admin(request.user): raise PermissionDenied
 if request.method=="POST":
  MaterialBan.objects.filter(material=material,status="active").update(status="revoked",revoked_at=timezone.now(),revoked_by=request.user)
  material.status="deleted"; material.save(update_fields=["status","updated_at"])
 return redirect("materials:editorial-edit",material_id=material.id)
@login_required
def editorial_permanent_delete(request,material_id):
 _editor_required(request)
 material=get_object_or_404(Material,pk=material_id,status="deleted")
 if material.author_id!=request.user.id and not _material_admin(request.user): raise PermissionDenied
 if request.method=="POST":
  with transaction.atomic(): _hard_delete_material(material)
 return redirect("materials:editorial")
