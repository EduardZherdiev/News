from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import MaterialViewSet,CategoryViewSet,TagViewSet,MaterialSearchAPI,CategoryMaterialsAPI,TagMaterialsAPI
router=DefaultRouter(); router.register("materials",MaterialViewSet,basename="materials"); router.register("categories",CategoryViewSet); router.register("tags",TagViewSet)
urlpatterns=router.urls+[path("search/",MaterialSearchAPI.as_view()),path("categories/<slug:slug>/materials/",CategoryMaterialsAPI.as_view()),path("tags/<slug:slug>/materials/",TagMaterialsAPI.as_view())]
