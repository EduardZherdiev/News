from django.urls import path
from .views import site_rules,edit_site_rules,material_action
app_name="moderation"
urlpatterns=[path("site-rules/",site_rules,name="site-rules"),path("admin/site-rules/",edit_site_rules,name="edit-site-rules"),path("moderation/materials/<int:material_id>/actions/",material_action,name="material-action")]
