from django.urls import path
from .views import feed,history
urlpatterns=[path("",feed,name="feed"),path("history/",history,name="history")]
