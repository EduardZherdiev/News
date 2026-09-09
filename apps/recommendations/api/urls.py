from django.urls import path
from .views import RecommendationAPI
urlpatterns=[path("recommendations/",RecommendationAPI.as_view())]
