import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

if not BASE_URL:
    raise ValueError("Ошибка: Переменная BASE_URL не найдена в .env файле!")

@pytest.fixture
def courier():
    # 1. Сначала генерируем данные и сохраняем их в переменные
    unique_login = f"test_login_{os.getpid()}_{os.urandom(4).hex()}"
    unique_password = "test_password_123"
    
    payload = {
        "login": unique_login,
        "password": unique_password,
        "firstName": "TestName"
    }
    
    print(f"\n>>> [FIXTURE] Создаем курьера: login={unique_login}")
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/courier", json=payload, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ConnectionError(f"Не удалось подключиться к серверу: {BASE_URL}. Запущен ли бэкенд?")

    # 2. Проверяем статус
    if response.status_code != 201:
        print(f">>> [FIXTURE] Ошибка создания. Статус: {response.status_code}, Ответ: {response.text}")
        raise AssertionError(f"Не удалось создать курьера. Статус: {response.status_code}. Ответ: {response.text}")
    
    server_response = response.json()
    print(f">>> [FIXTURE] Ответ сервера: {server_response}")

    # 3. Формируем итоговый объект для теста.
    # Мы ДОБАВЛЯЕМ наши сохраненные логин и пароль к ответу сервера.
    # Теперь в тесте courier["login"] будет работать!
    courier_data = {
        "login": unique_login,
        "password": unique_password,
        "response": server_response  # Можно оставить и оригинальный ответ, если нужен ID
    }
    
    # Если сервер вернул ID, добавим его явно для удобства
    if "id" in server_response:
        courier_data["id"] = server_response["id"]

    yield courier_data
    
    # 4. Удаляем курьера
    courier_id = courier_data.get("id")
    if courier_id:
        try:
            del_resp = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
            if del_resp.status_code not in [200, 204]:
                print(f">>> [FIXTURE] Не удалось удалить курьера {courier_id}. Статус: {del_resp.status_code}")
        except Exception as e:
            print(f">>> [FIXTURE] Ошибка при удалении: {e}")

