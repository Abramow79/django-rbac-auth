from rest_framework import serializers
from .models import Role, UserRole, RolePermission, Resource, Permission
from django.contrib.auth import get_user_model

User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = '__all__'


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = '__all__'


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = '__all__'


class RolePermissionDetailSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(
        source='role.name', read_only=True
    )
    resource_name = serializers.CharField(
        source='resource.name', read_only=True
    )
    action = serializers.CharField(
        source='permission.action', read_only=True
    )

    class Meta:
        model = RolePermission
        fields = ('id', 'role_name', 'resource_name', 'action')


class UserRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)

    class Meta:
        model = UserRole
        fields = ('id', 'role_name')


class AssignRoleSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role_id = serializers.IntegerField()


class AssignPermissionSerializer(serializers.Serializer):
    role_id = serializers.IntegerField()
    resource_id = serializers.IntegerField()
    permission_id = serializers.IntegerField()
