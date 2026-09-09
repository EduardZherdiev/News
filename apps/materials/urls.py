from django.urls import path
from .views import home,material_list,category_list,tag_list,search,detail
app_name="materials"
urlpatterns=[path("",home,name="home"),path("news/",lambda r:material_list(r,"news"),name="news"),path("articles/",lambda r:material_list(r,"article"),name="articles"),path("categories/<slug:slug>/",category_list,name="category"),path("tags/<slug:slug>/",tag_list,name="tag"),path("search/",search,name="search"),path("news/<str:slug>/",detail,name="detail")]
