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
    unique_login = f"test_login_{os.getpid()}_{os.urandom(4).hex()}"
    unique_password = "test_password_123"
    
    payload = {
        "login": unique_login,
        "password": unique_password,
        "firstName": "TestName"
    }
    
    print(f"\n>>> [FIXTURE] Пытаемся создать курьера: {unique_login}")
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/courier", json=payload, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ConnectionError(f"Не удалось подключиться к серверу: {BASE_URL}. ПРОВЕРЬ, ЗАПУЩЕН ЛИ БЭКЕНД!")

    if response.status_code != 201:
        print(f">>> [FIXTURE] Сервер вернул ошибку. Статус: {response.status_code}")
        print(f">>> [FIXTURE] Текст ошибки от сервера: {response.text}")
        raise AssertionError(f"Не удалось создать курьера. Статус: {response.status_code}. Ответ: {response.text}")
    
    server_response = response.json()
    print(f">>> [FIXTURE] Сервер ответил: {server_response}")

    # Возвращаем данные, которые нужны тесту
    courier_data = {
        "login": unique_login,
        "password": unique_password,
        "response": server_response
    }
    
    if "id" in server_response:
        courier_data["id"] = server_response["id"]

    yield courier_data
    
    # Очистка
    courier_id = courier_data.get("id")
    if courier_id:
        try:
            requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
        except:
            pass
