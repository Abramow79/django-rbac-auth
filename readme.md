# 🔐 Custom Auth & RBAC System (Django + DRF)

## 📌 Описание проекта

Backend-приложение с собственной системой аутентификации и авторизации на основе JWT и RBAC (Role-Based Access Control).

Система не использует стандартные Django permissions “из коробки”, а реализует собственную модель доступа к ресурсам.

---

## 🚀 Технологии

- Python 3.11
- Django
- Django REST Framework
- SimpleJWT
- PostgreSQL (опционально)

---

## 🧠 Архитектура системы доступа (RBAC)

User → UserRole → Role → RolePermission → Resource + Permission

---

## 📌 Сущности и архитектура RBAC

**Схема управления ограничениями доступа:**

```
User → UserRole → Role → RolePermission → (Resource + Permission)
```

- **User** — пользователь системы (email, first_name, last_name, middle_name, is_active)
- **Role** — роль (admin, user, viewer)
- **UserRole** — связь пользователь-роль (M2M)
- **Resource** — защищаемый ресурс (orders, reports, admin_panel)
- **Permission** — действие (read, write, delete, manage)
- **RolePermission** — права роли (что может делать эта роль)

**Проверка доступа** выполняется функцией `has_permission(user, resource, action)`:
```python
roles = UserRole.objects.filter(user=user).values_list('role', flat=True)
RolePermission.objects.filter(
    role__in=roles,
    resource__name=resource,
    permission__action=action
).exists()
```

---

## 🧪 Загрузка тестовых данных

```bash
python manage.py seed_permissions
```

Загружает:
- **Роли:** admin, user, viewer
- **Ресурсы:** orders, reports, admin_panel
- **Действия:** read, write, delete, manage
- **Разрешения:**
  - admin: полный доступ ко всем ресурсам (action=manage)
  - user: чтение и запись orders & reports (actions=read, write)
  - viewer: только чтение orders & reports (action=read)

## � HTTP Коды ответов

- **200 OK** - успешный запрос
- **201 Created** - ресурс создан
- **400 Bad Request** - ошибка валидации
- **401 Unauthorized** - требуется аутентификация (нет токена)
- **403 Forbidden** - пользователь аутентифицирован, но требуется проверенное разрешение
- **404 Not Found** - ресурс не найден

---

## 🔐 Аутентификация (JWT)

### Получение токенов

```http
POST /login/
Content-Type: application/json

{
  "username": "user@mail.com",
  "password": "password123"
}
```

Response: HTTP 200
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### Обновление токена

```http
POST /refresh/
Content-Type: application/json

{"refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}
```

---

## 👤 Управление пользователем

### Регистрация

```http
POST /register/
{"username": "user@mail.com", "password": "pass123", "password_confirm": "pass123"}
```

### Получить профиль

```http
GET /profile/
Authorization: Bearer <ACCESS_TOKEN>
```

### Обновить профиль

```http
PUT /profile/
Authorization: Bearer <ACCESS_TOKEN>
{"first_name": "Ivan", "last_name": "Smirnov"}
```

### Изменить пароль

```http
POST /change-password/
Authorization: Bearer <ACCESS_TOKEN>
{"old_password": "old", "new_password": "new123", "new_password_confirm": "new123"}
```

### Удалить аккаунт (мягкое удаление)

```http
DELETE /profile/
Authorization: Bearer <ACCESS_TOKEN>
```

---

## 🎯 RBAC API (только для администраторов)

---

## 🎯 RBAC API (только для администраторов)

### Получить все роли

```http
GET /roles/
Authorization: Bearer <ADMIN_TOKEN>
```

### Создать роль

```http
POST /roles/create/
Authorization: Bearer <ADMIN_TOKEN>
{"name": "moderator"}
```

### Получить все ресурсы

```http
GET /resources/
Authorization: Bearer <ADMIN_TOKEN>
```

### Получить все действия (permissions)

```http
GET /permissions/
Authorization: Bearer <ADMIN_TOKEN>
```

### Получить разрешения ролей

```http
GET /role-permissions/
Authorization: Bearer <ADMIN_TOKEN>
```

### Назначить роль пользователю

```http
POST /assign-role/
Authorization: Bearer <ADMIN_TOKEN>
{"user_id": 5, "role_id": 2}
```

### Выдать разрешение роли

```http
POST /assign-permission/
Authorization: Bearer <ADMIN_TOKEN>
{"role_id": 2, "resource_id": 1, "permission_id": 1}
```

---

## 📡 Endpoints

🔐 Auth
POST /login/
POST /refresh/

👤 Users
POST /register/
GET/PUT/DELETE /profile/
POST /change-password/

🎯 RBAC (admin only)
GET /roles/
POST /roles/create/
GET /resources/
GET /permissions/
GET /role-permissions/
GET /user-roles/
POST /assign-role/
POST /assign-permission/

📦 Business mock endpoints
GET /orders/

---

## 🚨 Коды ответов

401 Unauthorized  (no token)
403 Forbidden (no permission)
200 OK  

---

## 🚀 Запуск проекта

### Миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

### Загрузка тестовых данных

```bash
python manage.py seed_permissions
```

### Запуск сервера

```bash
python manage.py runserver
```

Сервер будет доступен по адресу http://127.0.0.1:8000/

---

## 🧪 Пример сценария работы

1. Регистрация пользователя
```bash
POST /register/
{"username": "john@mail.com", "password": "pass123", "password_confirm": "pass123"}
→ 201 Created
```

2. Логин
```bash
POST /login/
{"username": "john@mail.com", "password": "pass123"}
→ 200 OK
{"access": "...", "refresh": "..."}
```

3. Попытка доступа без прав
```bash
GET /orders/
Authorization: Bearer <ACCESS_TOKEN>
→ 403 Forbidden
{"detail": "Forbidden"}
```

4. Администратор назначает роль
```bash
POST /assign-role/
Authorization: Bearer <ADMIN_TOKEN>
{"user_id": 1, "role_id": 2}  // роль "user"
→ 201 Created
```

5. Теперь пользователь может читать заказы
```bash
GET /orders/
Authorization: Bearer <ACCESS_TOKEN>
→ 200 OK
{"orders": ["order1", "order2"]}
```

---

## 🧩 Особенности реализации

✅ **Полностью кастомная RBAC система** без использования стандартных Django permissions  
✅ **JWT-аутентификация** с access и refresh токенами  
✅ **Soft delete пользователей** (is_active = False)  
✅ **Разделение authentication и authorization**  
✅ **Проверка прав на уровне запроса**  
✅ **Защита от дублирования ролей** (get_or_create)  
✅ **Русскоязычные сообщения об ошибках**  
✅ **Admin API для управления ролями и разрешениями**  

---

## 📦 Запуск проекта

```bash
# Установка зависимостей
pip install -r requirements.txt

# Миграции БД
python manage.py makemigrations
python manage.py migrate

# Загрузка тестовых данных  
python manage.py seed_permissions

# Запуск сервера
python manage.py runserver
```

Откройте http://127.0.0.1:8000/admin/ для просмотра БД

---

## 📊 Test Coverage

Проект покрыт unit-тестами (pytest + pytest-cov).

**Покрытие кода: 64%**

![Coverage](docs/coverage.png)
![Coverage](docs/coverage1.png)

---

## 👨‍💻 Author

Django DRF RBAC test project  
Custom authentication and authorization system

