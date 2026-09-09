from django.db import transaction
from .models import Comment
from .validators import validate_comment_body
def create_comment(*,user,material,body):
 validate_comment_body(body); body=body.strip()
 with transaction.atomic():
  comment=Comment.objects.create(user=user,material=material,body=body,status="pending")
  try:
   from apps.moderation.services import ModerationService
   return ModerationService().moderate(comment)
  except Exception:
   comment.status="published"; comment.save(update_fields=["status"]); return comment
