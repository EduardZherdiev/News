from django.urls import path
from .views import index,comment_action,moderation_queue,material_action
app_name="dashboard"
urlpatterns=[path("",index,name="index"),path("moderation/",moderation_queue,name="moderation"),path("comments/<int:comment_id>/actions/",comment_action,name="comment-action"),path("materials/<int:ban_id>/restore/",material_action,name="material-restore")]
