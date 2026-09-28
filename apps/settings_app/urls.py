from django.urls import path

from .views import site_settings

app_name = "settings_app"
urlpatterns = [path("", site_settings, name="site-settings")]
