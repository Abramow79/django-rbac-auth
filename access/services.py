from .models import UserRole, RolePermission


def has_permission(user, resource, action):
    roles = UserRole.objects.filter(user=user).values_list('role', flat=True)

    return RolePermission.objects.filter(
        role__in=roles,
        resource__name=resource,
        permission__action=action
    ).exists()
