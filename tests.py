import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from access.models import Role, Resource, Permission, UserRole, RolePermission

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def test_user(db):
    """Создать тестового пользователя"""
    return User.objects.create_user(
        email='test@mail.com',
        password='testpass123'
    )


@pytest.fixture
def admin_user(db):
    """Создать администратора"""
    return User.objects.create_superuser(
        email='admin@mail.com',
        password='adminpass123'
    )


@pytest.fixture
def setup_rbac(db, admin_user):
    """Настроить RBAC систему"""
    # Создать роли
    admin_role = Role.objects.create(name='admin')
    user_role = Role.objects.create(name='user')
    
    # Создать ресурсы
    orders_resource = Resource.objects.create(name='orders')
    admin_panel_resource = Resource.objects.create(name='admin_panel')
    
    # Создать действия
    read_perm = Permission.objects.create(action='read')
    manage_perm = Permission.objects.create(action='manage')
    
    # Выдать админу полный доступ
    RolePermission.objects.create(
        role=admin_role,
        resource=orders_resource,
        permission=read_perm
    )
    RolePermission.objects.create(
        role=admin_role,
        resource=admin_panel_resource,
        permission=manage_perm
    )
    
    # Назначить роль админу
    UserRole.objects.create(user=admin_user, role=admin_role)
    
    return {
        'admin_role': admin_role,
        'user_role': user_role,
        'orders_resource': orders_resource,
        'admin_panel_resource': admin_panel_resource,
        'read_perm': read_perm,
        'manage_perm': manage_perm
    }


# ======================== ТЕСТЫ АУТЕНТИФИКАЦИИ ========================

class TestAuthentication:
    """Тесты аутентификации и JWT токенов"""
    
    def test_register_user(self, api_client, db):
        """Успешная регистрация"""
        response = api_client.post('/register/', {
            'email': 'newuser@mail.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'Ivan',
            'last_name': 'Petrov'
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email='newuser@mail.com').exists()
    
    def test_register_password_mismatch(self, api_client, db):
        """Регистрация с разными паролями"""
        response = api_client.post('/register/', {
            'email': 'newuser@mail.com',
            'password': 'testpass123',
            'password_confirm': 'different123',
            'first_name': 'Ivan'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_login_success(self, api_client, test_user):
        """Успешный логин"""
        response = api_client.post('/login/', {
            'username': 'test@mail.com',
            'password': 'testpass123'
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_login_wrong_password(self, api_client, test_user):
        """Логин с неверным паролем"""
        response = api_client.post('/login/', {
            'username': 'test@mail.com',
            'password': 'wrongpass'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_login_inactive_user(self, api_client, db):
        """Логин неактивного пользователя"""
        inactive_user = User.objects.create_user(
            email='inactive@mail.com',
            password='pass123'
        )
        inactive_user.is_active = False
        inactive_user.save()
        
        response = api_client.post('/login/', {
            'username': 'inactive@mail.com',
            'password': 'pass123'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ======================== ТЕСТЫ ПРОФИЛЯ ========================

class TestProfile:
    """Тесты управления профилем пользователя"""
    
    def test_get_profile_authenticated(self, api_client, test_user):
        """Получить профиль аутентифицированного пользователя"""
        api_client.force_authenticate(user=test_user)
        response = api_client.get('/profile/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == 'test@mail.com'
    
    def test_get_profile_unauthenticated(self, api_client):
        """Попытка получить профиль без токена (401)"""
        response = api_client.get('/profile/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_update_profile(self, api_client, test_user):
        """Обновить профиль"""
        api_client.force_authenticate(user=test_user)
        response = api_client.put('/profile/', {
            'first_name': 'Ivan',
            'last_name': 'Smirnov'
        })
        assert response.status_code == status.HTTP_200_OK
        test_user.refresh_from_db()
        assert test_user.first_name == 'Ivan'
        assert test_user.last_name == 'Smirnov'
    
    def test_delete_profile_soft_delete(self, api_client, test_user):
        """Удаление аккаунта (мягкое)"""
        api_client.force_authenticate(user=test_user)
        response = api_client.delete('/profile/')
        assert response.status_code == status.HTTP_200_OK
        
        test_user.refresh_from_db()
        assert test_user.is_active == False
        
        # Попытка логиниться после удаления
        response = api_client.post('/login/', {
            'username': 'test@mail.com',
            'password': 'testpass123'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ======================== ТЕСТЫ АВТОРИЗАЦИИ (RBAC) ========================

class TestAuthorization:
    """Тесты системы управления доступом"""
    
    def test_orders_with_permission(self, api_client, admin_user, setup_rbac):
        """Доступ к заказам с правами"""
        # Админ уже получит роль admin через setup_rbac
        # Но нужно добавить ему разрешение на чтение orders
        setup_rbac['admin_role'].rolepermission_set.create(
            resource=setup_rbac['orders_resource'],
            permission=setup_rbac['read_perm']
        )
        
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/orders/')
        assert response.status_code == status.HTTP_200_OK
    
    def test_orders_without_permission(self, api_client, test_user, setup_rbac):
        """Доступ к заказам без прав (403)"""
        api_client.force_authenticate(user=test_user)
        response = api_client.get('/orders/')
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_orders_unauthenticated(self, api_client):
        """Доступ без токена (401)"""
        response = api_client.get('/orders/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ======================== ТЕСТЫ АДМИН API ========================

class TestAdminAPI:
    """Тесты API управления ролями (только для админа)"""
    
    def test_create_role_as_admin(self, api_client, admin_user, setup_rbac):
        """Создание роли администратором"""
        # Админ уже получил роль через setup_rbac фикстуру
        # У него есть доступ к admin_panel с действием manage
        api_client.force_authenticate(user=admin_user)
        response = api_client.post('/roles/create/', {'name': 'moderator'})
        assert response.status_code == status.HTTP_201_CREATED
    
    def test_get_roles_list(self, api_client, admin_user, setup_rbac):
        """Получить список ролей"""
        # Админ уже получил роль через setup_rbac
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/roles/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) >= 2
    
    def test_assign_role_to_user(self, api_client, admin_user, test_user, setup_rbac):
        """Назначить роль пользователю"""
        # Админ уже получил роль через setup_rbac
        api_client.force_authenticate(user=admin_user)
        response = api_client.post('/assign-role/', {
            'user_id': test_user.id,
            'role_id': setup_rbac['user_role'].id
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert UserRole.objects.filter(user=test_user).exists()
    
    def test_assign_permission_to_role(self, api_client, admin_user, setup_rbac):
        """Выдать разрешение роли"""
        UserRole.objects.create(user=admin_user, role=setup_rbac['admin_role'])
        
        api_client.force_authenticate(user=admin_user)
        response = api_client.post('/assign-permission/', {
            'role_id': setup_rbac['user_role'].id,
            'resource_id': setup_rbac['orders_resource'].id,
            'permission_id': setup_rbac['read_perm'].id
        })
        assert response.status_code == status.HTTP_201_CREATED


# ======================== ТЕСТЫ ОШИБОК ========================

class TestErrorHandling:
    """Тесты обработки ошибок"""
    
    def test_400_invalid_email_format(self, api_client):
        """400 - неверный формат email"""
        response = api_client.post('/register/', {
            'username': 'notanemail',
            'password': 'pass123',
            'password_confirm': 'pass123'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_404_user_not_found(self, api_client, admin_user, setup_rbac):
        """404 - пользователь не найден"""
        UserRole.objects.create(user=admin_user, role=setup_rbac['admin_role'])
        
        api_client.force_authenticate(user=admin_user)
        response = api_client.post('/assign-role/', {
            'user_id': 99999,
            'role_id': setup_rbac['user_role'].id
        })
        assert response.status_code == status.HTTP_404_NOT_FOUND
