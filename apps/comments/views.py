from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404,redirect,render
from apps.materials.models import Material
from apps.users.services import active_ban_for
from .models import Comment
from .services import create_comment
@login_required
def create(request,material_id):
 material=get_object_or_404(Material,pk=material_id)
 if request.method=="POST" and not active_ban_for(request.user): create_comment(user=request.user,material=material,body=request.POST.get("body",""))
 return redirect("materials:detail",slug=material.slug)
@login_required
def moderation_status(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id,user=request.user); return render(request,"comments/status.html",{"comment":comment})
