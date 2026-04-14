from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .services import has_permission
from .models import Role, Resource, Permission, RolePermission, UserRole
from .serializers import (
    RoleSerializer, ResourceSerializer, PermissionSerializer,
    RolePermissionDetailSerializer, UserRoleSerializer,
    AssignRoleSerializer, AssignPermissionSerializer
)
from .permissions import IsAdminCustom

User = get_user_model()


class OrdersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Суперюзеры имеют доступ без проверки прав
        if request.user.is_superuser:
            return Response({"orders": ["order1", "order2"]})

        if not has_permission(request.user, "orders", "read"):
            return Response({"detail": "Forbidden"}, status=403)

        return Response({"orders": ["order1", "order2"]})


# ===== ROLE MANAGEMENT =====

class RoleListView(APIView):
    permission_classes = [IsAdminCustom]

    def get(self, request):
        """Получить список всех ролей"""
        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)


class RoleCreateView(APIView):
    permission_classes = [IsAdminCustom]

    def post(self, request):
        """Создать новую роль"""
        serializer = RoleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===== RESOURCE & PERMISSION MANAGEMENT =====

class ResourceListView(APIView):
    permission_classes = [IsAdminCustom]

    def get(self, request):
        """Получить список всех ресурсов"""
        resources = Resource.objects.all()
        serializer = ResourceSerializer(resources, many=True)
        return Response(serializer.data)


class PermissionListView(APIView):
    permission_classes = [IsAdminCustom]

    def get(self, request):
        """Получить список всех действий"""
        permissions = Permission.objects.all()
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data)


# ===== ROLE PERMISSION MANAGEMENT =====

class RolePermissionListView(APIView):
    permission_classes = [IsAdminCustom]

    def get(self, request):
        """Получить все разрешения ролей"""
        role_id = request.query_params.get('role_id')
        if role_id:
            perms = RolePermission.objects.filter(role_id=role_id)
        else:
            perms = RolePermission.objects.all()
        serializer = RolePermissionDetailSerializer(perms, many=True)
        return Response(serializer.data)


# ===== USER ROLE MANAGEMENT =====

class UserRoleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Получить роли текущего пользователя или другого (для админа)"""
        user_id = request.query_params.get('user_id')

        if user_id and request.user.is_superuser:
            user_roles = UserRole.objects.filter(user_id=user_id)
        else:
            user_roles = UserRole.objects.filter(user=request.user)

        serializer = UserRoleSerializer(user_roles, many=True)
        return Response(serializer.data)


# ===== ASSIGN PERMISSIONS =====

class AssignRoleView(APIView):
    permission_classes = [IsAdminCustom]

    def post(self, request):
        """Назначить роль пользователю"""
        serializer = AssignRoleSerializer(data=request.data)
        if serializer.is_valid():
            user_id = serializer.validated_data['user_id']
            role_id = serializer.validated_data['role_id']

            if not User.objects.filter(id=user_id).exists():
                return Response({"detail": "User not found"}, status=404)

            if not Role.objects.filter(id=role_id).exists():
                return Response({"detail": "Role not found"}, status=404)

            user_role, created = UserRole.objects.get_or_create(
                user_id=user_id,
                role_id=role_id
            )

            if created:
                return Response(
                    {"detail": "Role assigned"},
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response(
                    {"detail": "Role already assigned"},
                    status=status.HTTP_200_OK
                )
        return Response(
            serializer.errors, status=status.HTTP_400_BAD_REQUEST
        )


class AssignPermissionView(APIView):
    permission_classes = [IsAdminCustom]

    def post(self, request):
        """Выдать разрешение роли"""
        serializer = AssignPermissionSerializer(data=request.data)
        if serializer.is_valid():
            role_id = serializer.validated_data['role_id']
            resource_id = serializer.validated_data['resource_id']
            permission_id = serializer.validated_data['permission_id']

            if not Role.objects.filter(id=role_id).exists():
                return Response(
                    {"detail": "Role not found"}, status=404
                )

            if not Resource.objects.filter(id=resource_id).exists():
                return Response(
                    {"detail": "Resource not found"}, status=404
                )

            if not Permission.objects.filter(id=permission_id).exists():
                return Response(
                    {"detail": "Permission not found"}, status=404
                )

            role_permission, created = (
                RolePermission.objects.get_or_create(
                    role_id=role_id,
                    resource_id=resource_id,
                    permission_id=permission_id
                )
            )

            if created:
                return Response(
                    {"detail": "Permission assigned"},
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response(
                    {"detail": "Permission already assigned"},
                    status=status.HTTP_200_OK
                )
        return Response(
            serializer.errors, status=status.HTTP_400_BAD_REQUEST
        )
