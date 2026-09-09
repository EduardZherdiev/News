from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from .services import active_ban_for
class ActiveUserRequiredMixin(UserPassesTestMixin):
    def test_func(self): return self.request.user.is_authenticated and not active_ban_for(self.request.user)
    def handle_no_permission(self): raise PermissionDenied("Активні дії недоступні для заблокованого користувача.")
class IsActiveUser(IsAuthenticated):
    def has_permission(self, request, view): return super().has_permission(request, view) and not active_ban_for(request.user)
class IsPortalAdmin(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and (
            request.user.is_staff or request.user.groups.filter(name="Portal Administrators").exists()
        )
class PortalAdminRequiredMixin(UserPassesTestMixin):
    required_permission=None
    def test_func(self): return self.request.user.is_staff or (self.required_permission and self.request.user.has_perm(self.required_permission))
