from django.contrib.auth.decorators import permission_required
from django.shortcuts import render
from .services import get_site_rule
def site_rules(request): return render(request,"moderation/site_rules.html",{"rule":get_site_rule()})
@permission_required("moderation.change_siterule",raise_exception=True)
def edit_site_rules(request):
 from .services import update_site_rule
 rule=get_site_rule()
 if request.method=="POST": rule=update_site_rule(request.POST.get("body",""),request.POST.get("title","Правила сайту"),request.user)
 return render(request,"moderation/site_rules.html",{"rule":rule,"editing":True})
