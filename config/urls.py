from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path("admin/", admin.site.urls), path("", include("apps.core.urls")),
    path("", include("apps.materials.urls")), path("account/", include("apps.users.urls")),
    path("saved/", include("apps.saved.urls")), path("", include("apps.comments.urls")),
    path("", include("apps.moderation.urls")), path("dashboard/", include("apps.dashboard.urls")),
    path("recommendations/", include("apps.recommendations.urls")),
    path("site-settings/", include("apps.settings_app.urls")),
    path("importers/", include("apps.importers.urls")), path("api/", include("apps.materials.api.urls")),
    path("api/", include("apps.saved.api.urls")), path("api/", include("apps.comments.api.urls")),
    path("api/", include("apps.recommendations.api.urls")), path("api/", include("apps.moderation.api.urls")),
]
if settings.DEBUG: urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
handler404 = "apps.core.errors.not_found"
handler403 = "apps.core.errors.permission_denied"
