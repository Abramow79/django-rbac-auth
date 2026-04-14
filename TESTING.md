# 🧪 Руководство по тестированию Auth System

## Быстрый старт

### 1️⃣ Запуск сервера

```bash
cd /c/Dev2/auth_system
source venv/Scripts/activate
python manage.py runserver
```

Сервер будет доступен на http://127.0.0.1:8000/

---

## 🔄 Способ 1: REST Client в VS Code (САМЫЙ ПРОСТОЙ)

### Установка
1. В VS Code → Extensions
2. Поиск "REST Client" (автор: Huachao Mao)
3. Установить

### Использование
1. Открой файл `test.rest` в корне проекта
2. Кликни на "Send Request" над каждым запросом
3. Ответ откроется в правой панели

### Примеры в файле `test.rest`:
- ✅ Регистрация пользователя
- ✅ Логин (получение JWT токена)
- ✅ Получение профиля
- ✅ Обновление профиля
- ✅ Изменение пароля
- ✅ Удаление аккаунта
- ✅ Получение заказов
- ✅ RBAC управление

---

## 🔌 Способ 2: cURL (для терминала)

### Сценарий полного тестирования

#### Шаг 1: Регистрация пользователя
```bash
curl -X POST http://127.0.0.1:8000/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ivan@mail.com",
    "password": "password123",
    "password_confirm": "password123",
    "first_name": "Ivan",
    "last_name": "Petrov"
  }'
```

**Ожидаемый результат:** HTTP 201 Created

---

#### Шаг 2: Логин и получение JWT токена
```bash
curl -X POST http://127.0.0.1:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ivan@mail.com",
    "password": "password123"
  }'
```

**Ответ:**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Скопируй `access` токен для следующих шагов!**

---

#### Шаг 3: Попытка доступа без прав (ожидается 403)
```bash
export TOKEN="your_access_token_here"

curl -X GET http://127.0.0.1:8000/orders/ \
  -H "Authorization: Bearer $TOKEN"
```

**Ожидаемый результат:** HTTP 403 Forbidden
```json
{"detail": "Forbidden"}
```

---

#### Шаг 4: Логин администратора
```bash
curl -X POST http://127.0.0.1:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@system.com",
    "password": "admin123"
  }'
```

**Скопируй admin токен:**
```bash
export ADMIN_TOKEN="admin_access_token_here"
```

---

#### Шаг 5: Получить ID пользователя ivan
```bash
# Через Django shell
python manage.py shell
>>> from django.contrib.auth import get_user_model
>>> User = get_user_model()
>>> user = User.objects.get(email='ivan@mail.com')
>>> print(user.id)  # Скопирируй ID
```

---

#### Шаг 6: Назначить роль пользователю
```bash
curl -X POST http://127.0.0.1:8000/assign-role/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "user_id": 2,
    "role_id": 2
  }'
```

**Ожидаемый результат:** HTTP 201 Created или 200 OK

---

#### Шаг 7: Теперь пользователь может читать заказы
```bash
curl -X GET http://127.0.0.1:8000/orders/ \
  -H "Authorization: Bearer $TOKEN"
```

**Ожидаемый результат:** HTTP 200 OK
```json
{"orders": ["order1", "order2"]}
```

---

## 📬 Способ 3: Postman

### Установка
1. Скачай [Postman](https://www.postman.com/downloads/)
2. Зарегистрируйся/залогинься

### Создание коллекции

**Шаг 1: Создай переменные окружения**
- Откройте Environment settings
- Создай новое окружение "Auth System"
- Добавь переменные:
  - `base_url`: `http://127.0.0.1:8000`
  - `admin_token`: (оставь пусто, заполнится после логина)
  - `user_token`: (оставь пусто)

**Шаг 2: Создай request "Admin Login"**
- URL: `{{base_url}}/login/`
- Method: POST
- Body:
  ```json
  {
    "username": "admin@system.com",
    "password": "admin123"
  }
  ```
- Tab "Tests" (добавить скрипт для сохранения токена):
  ```javascript
  if (pm.response.code === 200) {
      pm.environment.set("admin_token", pm.response.json().access);
  }
  ```

**Шаг 3: Создай request "Get Orders"**
- URL: `{{base_url}}/orders/`
- Method: GET
- Headers → Authorization:
  - Type: `Bearer Token`
  - Token: `{{admin_token}}`

**Шаг 4: Запускай requests по порядку**

---

## 🧬 Способ 4: Unit тесты (pytest)

### Установка
```bash
pip install -r requirements.txt
```

### Запуск всех тестов
```bash
cd /c/Dev2/auth_system
source venv/Scripts/activate
pytest
```

### Запуск конкретного теста
```bash
pytest tests.py::TestAuthentication::test_login_success -v
```

### Запуск с покрытием кода
```bash
pytest --cov=access --cov=users --cov-report=html
```

### Примеры тестов в `tests.py`:

#### ✅ Тесты аутентификации
- `test_register_user` - успешная регистрация
- `test_register_password_mismatch` - разные пароли
- `test_login_success` - успешный логин
- `test_login_wrong_password` - неверный пароль
- `test_login_inactive_user` - неактивный пользователь

#### ✅ Тесты профиля
- `test_get_profile_authenticated` - получить профиль
- `test_get_profile_unauthenticated` - 401 без токена
- `test_update_profile` - обновить профиль
- `test_delete_profile_soft_delete` - мягкое удаление

#### ✅ Тесты авторизации (RBAC)
- `test_orders_with_permission` - доступ с правами
- `test_orders_without_permission` - 403 без прав
- `test_orders_unauthenticated` - 401 без токена

#### ✅ Тесты Admin API
- `test_create_role_as_admin` - создание роли
- `test_get_roles_list` - список ролей
- `test_assign_role_to_user` - назначение роли
- `test_assign_permission_to_role` - выдача разрешения

---

## 📋 Тестовые сценарии для ручного тестирования

### Сценарий 1: Полный цикл регистрации и логина
1. ✅ Зарегистрируйся новым пользователем
2. ✅ Залогинься с его учетными данными
3. ✅ Получи свой профиль
4. ✅ Обнови информацию в профиле

### Сценарий 2: Проверка контроля доступа
1. ✅ Попытайся получить `/orders/` без токена (401)
2. ✅ Попытайся получить `/orders/` с токеном без прав (403)
3. ✅ Админ назначит тебе роль
4. ✅ Теперь ты сможешь получить `/orders/` (200)

### Сценарий 3: Управление ролями (admin)
1. ✅ Логинься как админ
2. ✅ Получи список ролей GET `/roles/`
3. ✅ Получи все ресурсы GET `/resources/`
4. ✅ Получи все действия GET `/permissions/`
5. ✅ Получи разрешения ролей GET `/role-permissions/`

### Сценарий 4: Мягкое удаление
1. ✅ Создай пользователя
2. ✅ Залогинься его аккаунтом
3. ✅ DELETE `/profile/` (удаление)
4. ✅ Попытайся залогиниться заново (должно не пройти)

---

## 🚨 Коды ответов для проверки

| Код | Значение | Когда | Пример |
|-----|----------|-------|--------|
| 200 | OK | Успешный GET/PUT | `GET /profile/` с токеном |
| 201 | Created | Ресурс создан | `POST /register/` успешно |
| 400 | Bad Request | Ошибка валидации | Пароли не совпадают |
| 401 | Unauthorized | Нет авторизации | Нет токена при запросе |
| 403 | Forbidden | Нет прав доступа | Нет разрешения на ресурс |
| 404 | Not Found | Ресурс не существует | user_id не найден |

---

## 💡 Советы и трики

### Сохранение токена в переменную (bash)
```bash
# Логинься и сохрани токен в переменную
RESPONSE=$(curl -s -X POST http://127.0.0.1:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin@system.com", "password": "admin123"}')

TOKEN=$(echo $RESPONSE | grep -o '"access":"[^"]*' | cut -d'"' -f4)
echo "Token: $TOKEN"

# Используй токен в следующих запросах
curl -X GET http://127.0.0.1:8000/orders/ \
  -H "Authorization: Bearer $TOKEN"
```

### Красивый формат JSON в curl
```bash
curl ... | python -m json.tool
```

### Просмотр заголовков запроса
```bash
curl -v http://127.0.0.1:8000/orders/
```

---

## 📊 Проверка покрытия кода тестами

```bash
pytest --cov=access --cov=users --cov-report=term-missing
```

Результат покажет какие строки кода не покрыты тестами.

---

## 🐛 Если что-то не работает

### Проблема: 401 Unauthorized при всех запросах
**Решение:** Проверь что:
1. Сервер запущен (`python manage.py runserver`)
2. Токен правильно скопирован
3. Токен передается в заголовке `Authorization: Bearer <token>`

### Проблема: 403 Forbidden на /orders/
**Решение:** Это нормально! Пользователю нужно назначить роль:
```bash
curl -X POST http://127.0.0.1:8000/assign-role/ \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"user_id": 2, "role_id": 2}'
```

### Проблема: PostgreSQL не запущена
**Решение:**
```bash
# Windows
net start postgresql-14
# или используй services.msc

# Linux
sudo systemctl start postgresql
```

---

## ✅ Чеклист для полного тестирования

- [ ] Сервер запущен и доступен
- [ ] Регистрация работает
- [ ] Логин возвращает токены
- [ ] GET /profile/ работает с токеном
- [ ] GET /orders/ без прав возвращает 403
- [ ] Админ может назначить роль
- [ ] После роли /orders/ возвращает 200
- [ ] Удаление аккаунта работает (is_active=False)
- [ ] Все unit тесты проходят (pytest)
- [ ] Покрытие кода > 80%

Успехов в тестировании! 🚀
