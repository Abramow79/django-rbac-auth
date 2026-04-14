"""
🧪 Автоматический скрипт тестирования API
Использование: python test_api.py
"""

import requests
import sys
from typing import Dict, Any

BASE_URL = "http://127.0.0.1:8000"


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'


def print_test(name: str):
    print(f"\n{Colors.BLUE}▶ {name}{Colors.END}")


def print_success(msg: str):
    print(f"  {Colors.GREEN}✅ {msg}{Colors.END}")


def print_error(msg: str):
    print(f"  {Colors.RED}❌ {msg}{Colors.END}")


def print_warning(msg: str):
    print(f"  {Colors.YELLOW}⚠️  {msg}{Colors.END}")


def test_endpoint(method: str, url: str, **kwargs) -> Dict[str, Any]:
    """Вспомогательная функция для тестирования эндпоинта"""
    try:
        if method == "GET":
            response = requests.get(url, **kwargs)
        elif method == "POST":
            response = requests.post(url, **kwargs)
        elif method == "PUT":
            response = requests.put(url, **kwargs)
        elif method == "DELETE":
            response = requests.delete(url, **kwargs)
        else:
            return {"error": f"Unknown method: {method}"}

        return {
            "status": response.status_code,
            "data": response.json() if response.text else {}
        }
    except Exception as e:
        return {"error": str(e), "status": 0}
    except requests.exceptions.ConnectionError:
        print_error(f"Не удалось подключиться к {BASE_URL}")
        print_error("Убедитесь что сервер запущен: python manage.py runserver")
        sys.exit(1)
    except Exception as e:
        return {"error": str(e)}

# ======================== ТЕСТЫ =========================


def test_registration():
    """Тест регистрации нового пользователя"""
    print_test("Регистрация нового пользователя")

    response = test_endpoint(
        "POST",
        f"{BASE_URL}/register/",
        json={
            "email": "testuser@example.com",
            "password": "testpass123",
            "password_confirm": "testpass123",
            "first_name": "Test",
            "last_name": "User"
        },
        headers={"Content-Type": "application/json"}
    )

    if response["status"] == 201:
        print_success("Пользователь создан")
        return True
    elif (
        response["status"] == 400
        and "already" in str(response.get("data", {})).lower()
    ):
        print_warning("Пользователь уже существует")
        return True
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return False


def test_login():
    """Тест логина и получения JWT токена"""
    print_test("Логин администратора")

    response = test_endpoint(
        "POST",
        f"{BASE_URL}/login/",
        json={
            "username": "admin@system.com",
            "password": "admin123"
        },
        headers={"Content-Type": "application/json"}
    )

    if response["status"] == 200 and "access" in response["data"]:
        token = response["data"]["access"]
        print_success(f"Получен JWT токен (дл: {len(token)} символов)")
        return token
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return None


def test_profile(token: str):
    """Тест получения профиля"""
    print_test("Получение профиля пользователя")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/profile/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response["status"] == 200:
        email = response["data"].get("email", "?")
        print_success(f"Профиль получен (email: {email})")
        return True
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return False


def test_unauthorized():
    """Тест доступа без авторизации"""
    print_test("Попытка доступа без авторизации")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/orders/"
    )

    if response["status"] == 401:
        print_success("Получена ошибка 401 Unauthorized (как и ожидалось)")
        return True
    else:
        print_error(f"Ожидалась 401, получена {response['status']}")
        return False


def test_orders_without_permission(token: str):
    """Тест доступа без прав"""
    print_test("Попытка доступа к /orders/ без разрешений")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/orders/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response["status"] == 403:
        print_success("Получена ошибка 403 Forbidden (как и ожидалось)")
        return True
    elif response["status"] == 200:
        print_warning("Доступ разрешен (возможно админ аккаунт)")
        return True
    else:
        print_error(f"Ожидалась 403 или 200, получена {response['status']}")
        return False


def test_roles_list(token: str):
    """Тест получения списка ролей"""
    print_test("Получение списка ролей")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/roles/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response["status"] == 200 and isinstance(response["data"], list):
        count = len(response["data"])
        print_success(f"Получено {count} ролей")
        return True
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return False


def test_resources_list(token: str):
    """Тест получения списка ресурсов"""
    print_test("Получение списка ресурсов")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/resources/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response["status"] == 200 and isinstance(response["data"], list):
        count = len(response["data"])
        print_success(f"Получено {count} ресурсов")
        return True
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return False


def test_permissions_list(token: str):
    """Тест получения списка действий"""
    print_test("Получение списка действий (permissions)")

    response = test_endpoint(
        "GET",
        f"{BASE_URL}/permissions/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if response["status"] == 200 and isinstance(response["data"], list):
        count = len(response["data"])
        print_success(f"Получено {count} действий")
        return True
    else:
        print_error(f"HTTP {response['status']}: {response['data']}")
        return False


def main():
    """Запуск всех тестов"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print("🧪  Тестирование API Auth System")
    print(f"{'='*60}{Colors.END}\n")

    results = []

    # Basig tests
    results.append(("Регистрация", test_registration()))

    token = test_login()
    results.append(("Логин", token is not None))

    if token:
        results.append(("Получение профиля", test_profile(token)))
        results.append(
            ("Доступ без прав (403)", test_orders_without_permission(token))
            )
        results.append(("Список ролей", test_roles_list(token)))
        results.append(("Список ресурсов", test_resources_list(token)))
        results.append(("Список действий", test_permissions_list(token)))

    results.append(("Доступ без авторизации (401)", test_unauthorized()))

    # Итоги
    print(f"\n{Colors.BLUE}{'='*60}")
    print("📊 ИТОГИ ТЕСТИРОВАНИЯ")
    print(f"{'='*60}{Colors.END}")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = (
            f"{Colors.GREEN}✅ PASS{Colors.END}"
            if result
            else f"{Colors.RED}❌ FAIL{Colors.END}"
        )
        print(f"  {status} | {name}")

    print(
        f"\n{Colors.BLUE}Результат: "
        f"{Colors.GREEN}{passed}/{total}{Colors.END} "
        f"тестов пройдено"
        )

    if passed == total:
        print(f"{Colors.GREEN}🎉 Все тесты пройдены успешно!{Colors.END}\n")
    else:
        print(f"{Colors.RED}⚠️  Некоторые тесты не пройдены{Colors.END}\n")


if __name__ == "__main__":
    main()
