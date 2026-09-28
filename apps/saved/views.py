from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404,redirect,render
from apps.materials.models import Material
from apps.users.permissions import active_ban_for
from .models import SavedMaterial
from .services import save_material_for_user,remove_saved
@login_required
def saved_list(request): return render(request,"saved/list.html",{"saved":SavedMaterial.objects.filter(user=request.user).select_related("material")})
@login_required
def add_saved(request,pk):
 if request.method=="POST" and not active_ban_for(request.user):
  material=get_object_or_404(Material.objects.filter(status="published").filter(access_level="public") | Material.objects.filter(status="published",access_level="authenticated"),pk=pk)
  save_material_for_user(request.user,material)
 return redirect("saved:list")
@login_required
def delete_saved(request,pk):
 if request.method in ("POST","DELETE"): remove_saved(request.user,get_object_or_404(Material,pk=pk))
 return redirect("saved:list")
