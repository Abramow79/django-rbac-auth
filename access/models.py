from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)


class Resource(models.Model):
    name = models.CharField(max_length=50, unique=True)


class Permission(models.Model):
    action = models.CharField(max_length=50)


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
