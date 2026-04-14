from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from access.models import Role, Resource, Permission, UserRole, RolePermission

User = get_user_model()


class Command(BaseCommand):
    help = 'Загружает тестовые данные для системы RBAC'

    def handle(self, *args, **options):
        self.stdout.write('🔄 Загрузка тестовых данных...\n')

        # Создание ролей
        admin_role, _ = Role.objects.get_or_create(name='admin')
        user_role, _ = Role.objects.get_or_create(name='user')
        viewer_role, _ = Role.objects.get_or_create(name='viewer')

        self.stdout.write('✅ Роли: admin, user, viewer')

        # Создание ресурсов
        orders_resource, _ = Resource.objects.get_or_create(
            name='orders'
        )
        reports_resource, _ = Resource.objects.get_or_create(
            name='reports'
        )
        admin_panel_resource, _ = Resource.objects.get_or_create(
            name='admin_panel'
        )

        self.stdout.write(
            '✅ Ресурсы: orders, reports, admin_panel'
        )

        # Создание действий
        read_perm, _ = Permission.objects.get_or_create(action='read')
        write_perm, _ = Permission.objects.get_or_create(action='write')
        delete_perm, _ = Permission.objects.get_or_create(
            action='delete'
        )
        manage_perm, _ = Permission.objects.get_or_create(action='manage')

        self.stdout.write('✅ Действия: read, write, delete, manage')

        # Назначение прав ролям
        permissions_config = [
            # Admin - полный доступ ко всему (включая admin_panel)
            (admin_role, orders_resource, manage_perm),
            (admin_role, reports_resource, manage_perm),
            (admin_role, admin_panel_resource, manage_perm),

            # User - может читать и писать заказы и отчеты
            (user_role, orders_resource, read_perm),
            (user_role, orders_resource, write_perm),
            (user_role, reports_resource, read_perm),
            (user_role, reports_resource, write_perm),

            # Viewer - может только читать
            (viewer_role, orders_resource, read_perm),
            (viewer_role, reports_resource, read_perm),
        ]

        for role, resource, permission in permissions_config:
            RolePermission.objects.get_or_create(
                role=role,
                resource=resource,
                permission=permission
            )

        self.stdout.write('✅ Права назначены ролям')

        # Назначение ролей суперюзеру (если существует)
        superuser = User.objects.filter(is_superuser=True).first()
        if superuser:
            UserRole.objects.get_or_create(
                user=superuser, role=admin_role
            )
            self.stdout.write(
                f'✅ Суперюзер {superuser.email} получил роль admin'
            )
        else:
            self.stdout.write('⚠️  Суперюзер не найден')

        self.stdout.write(
            self.style.SUCCESS(
                '\n✨ Тестовые данные успешно загружены!'
                '\n\nРоли и их разрешения:'
                '\n- admin: полный доступ ко всем ресурсам'
                '\n- user: чтение и запись orders & reports'
                '\n- viewer: только чтение orders & reports'
            )
        )
