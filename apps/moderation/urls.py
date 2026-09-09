from django.urls import path
from .views import site_rules,edit_site_rules
app_name="moderation"
urlpatterns=[path("site-rules/",site_rules,name="site-rules"),path("admin/site-rules/",edit_site_rules,name="edit-site-rules")]
