from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404,redirect,render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from apps.materials.models import Material
from apps.users.permissions import active_ban_for
from .models import SavedMaterial
from .services import save_material_for_user,remove_saved
@login_required
def saved_list(request): return render(request,"saved/list.html",{"saved":SavedMaterial.objects.filter(user=request.user,material__status="published").select_related("material__category")})

def _savable_material(request, pk):
 return get_object_or_404(Material.objects.filter(status="published").filter(Q(access_level="public") | Q(access_level="authenticated")),pk=pk)

def _redirect_after_save(request, fallback="materials:home"):
 next_url=request.POST.get("next") or request.META.get("HTTP_REFERER") or reverse(fallback)
 if url_has_allowed_host_and_scheme(next_url,allowed_hosts={request.get_host()},require_https=request.is_secure()): return redirect(next_url)
 return redirect(fallback)

@login_required
def toggle_saved(request,pk):
 if request.method!="POST": return JsonResponse({"detail":"Метод не підтримується."},status=405)
 material=_savable_material(request,pk)
 if active_ban_for(request.user): return JsonResponse({"detail":"Дії користувача тимчасово обмежені."},status=403)
 saved=SavedMaterial.objects.filter(user=request.user,material=material).first()
 if saved:
  saved.delete(); is_saved=False
 else:
  save_material_for_user(request.user,material); is_saved=True
 if request.headers.get("X-Requested-With")=="XMLHttpRequest": return JsonResponse({"is_saved":is_saved})
 return _redirect_after_save(request)

@login_required
def add_saved(request,pk):
 if request.method=="POST" and not active_ban_for(request.user):
  material=_savable_material(request,pk)
  save_material_for_user(request.user,material)
 return _redirect_after_save(request)
@login_required
def delete_saved(request,pk):
 if request.method in ("POST","DELETE"): remove_saved(request.user,get_object_or_404(Material,pk=pk))
 return _redirect_after_save(request,"saved:list")
