from django.urls import path
from .views import (
    OrdersView, RoleListView, RoleCreateView, ResourceListView,
    PermissionListView, RolePermissionListView, UserRoleListView,
    AssignRoleView, AssignPermissionView
)

urlpatterns = [
    # Business endpoints
    path('orders/', OrdersView.as_view()),

    # RBAC - Admin management
    path('roles/', RoleListView.as_view(), name='roles-list'),
    path('roles/create/', RoleCreateView.as_view(),
         name='roles-create'),
    path('resources/', ResourceListView.as_view(),
         name='resources-list'),
    path('permissions/', PermissionListView.as_view(),
         name='permissions-list'),
    path('role-permissions/', RolePermissionListView.as_view(),
         name='role-permissions-list'),
    path('user-roles/', UserRoleListView.as_view(),
         name='user-roles-list'),
    path('assign-role/', AssignRoleView.as_view(), name='assign-role'),
    path('assign-permission/', AssignPermissionView.as_view(),
         name='assign-permission'),
]
