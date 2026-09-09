from django.urls import path
from .views import index,comment_action
app_name="dashboard"
urlpatterns=[path("",index,name="index"),path("comments/<int:comment_id>/actions/",comment_action,name="comment-action")]
