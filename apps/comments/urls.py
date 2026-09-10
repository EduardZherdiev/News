from django.urls import path
from .views import create,delete,edit,moderation_status
urlpatterns=[path("materials/<int:material_id>/comments/",create,name="comment-create"),path("account/comments/<int:comment_id>/edit/",edit,name="comment-edit"),path("account/comments/<int:comment_id>/delete/",delete,name="comment-delete"),path("account/comments/<int:comment_id>/moderation-status/",moderation_status,name="moderation-status")]
