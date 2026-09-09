from django.urls import path
from .views import CommentCreate
urlpatterns=[path("materials/<int:material_id>/comments/",CommentCreate.as_view())]
