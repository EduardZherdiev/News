from django.urls import path
from .views import saved_list,add_saved,delete_saved
app_name="saved"
urlpatterns=[path("",saved_list,name="list"),path("add/<int:pk>/",add_saved,name="add"),path("delete/<int:pk>/",delete_saved,name="delete")]
