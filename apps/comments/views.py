from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404,redirect,render
from apps.materials.models import Material
from apps.users.services import active_ban_for
from .models import Comment
from .services import create_comment
from .validators import validate_comment_body
@login_required
def create(request,material_id):
 material=get_object_or_404(Material,pk=material_id)
 if request.method=="POST" and not active_ban_for(request.user): create_comment(user=request.user,material=material,body=request.POST.get("body",""))
 return redirect("materials:detail",slug=material.slug)
@login_required
def moderation_status(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id,user=request.user); return render(request,"comments/status.html",{"comment":comment})

@login_required
def edit(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id,user=request.user)
 if request.method=="POST":
  body=request.POST.get("body","")
  try:
   validate_comment_body(body)
  except ValidationError as error:
   return render(request,"comments/edit.html",{"comment":comment,"error":error.message})
  comment.body=body.strip()
  comment.status="pending"
  comment.moderation_locked=False
  comment.save(update_fields=["body","status","moderation_locked","updated_at"])
  from apps.moderation.services import ModerationService
  ModerationService().moderate(comment)
  return redirect("materials:detail",slug=comment.material.slug)
 return render(request,"comments/edit.html",{"comment":comment})

@login_required
def delete(request,comment_id):
 comment=get_object_or_404(Comment,pk=comment_id,user=request.user)
 if request.method=="POST":
  from django.utils import timezone
  comment.status="deleted"
  comment.deleted_at=timezone.now()
  comment.save(update_fields=["status","deleted_at","updated_at"])
 return redirect("materials:detail",slug=comment.material.slug)
