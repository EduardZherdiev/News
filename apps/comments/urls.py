from django.urls import path
from .views import create,moderation_status
urlpatterns=[path("materials/<int:material_id>/comments/",create,name="comment-create"),path("account/comments/<int:comment_id>/moderation-status/",moderation_status,name="moderation-status")]
