from django.urls import path
from django.http import HttpResponse
urlpatterns=[path("",lambda r: HttpResponse("Importers dashboard"),name="list")]
