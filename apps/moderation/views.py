from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404,redirect,render
from apps.materials.models import Material
from .models import MaterialBan
from .rules import DEFAULT_PROHIBITED_WORDS
from .services import get_site_rule
def site_rules(request): return render(request,"moderation/site_rules.html",{"rule":get_site_rule(),"prohibited_words":DEFAULT_PROHIBITED_WORDS})
@permission_required("moderation.change_siterule",raise_exception=True)
def edit_site_rules(request):
 from .services import update_site_rule
 rule=get_site_rule()
 if request.method=="POST": rule=update_site_rule(request.POST.get("body",""),request.POST.get("title","Правила сайту"),request.user)
 return render(request,"moderation/site_rules.html",{"rule":rule,"editing":True,"prohibited_words":DEFAULT_PROHIBITED_WORDS})
@permission_required("materials.change_material",raise_exception=True)
def material_action(request,material_id):
 from .services import ban_material,restore_material
 material=get_object_or_404(Material,pk=material_id)
 if request.method=="POST":
  if request.POST.get("action")=="restore": restore_material(material,request.user)
  else: ban_material(material,request.POST.get("reason"),request.user)
 return redirect("materials:detail",slug=material.slug)
