from django.urls import path
from .views import SavedMaterialList,SavedMaterialDetail
urlpatterns=[path("saved-materials/",SavedMaterialList.as_view()),path("saved-materials/<int:pk>/",SavedMaterialDetail.as_view())]
