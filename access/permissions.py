from rest_framework.permissions import BasePermission
from .services import has_permission


class IsAdminCustom(BasePermission):
    def has_permission(self, request, view):
        return has_permission(request.user, "admin_panel", "manage")
