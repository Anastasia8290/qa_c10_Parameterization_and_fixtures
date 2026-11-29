import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

@pytest.fixture
def courier():
    # 1. Подготовка данных (выполняется ПЕРЕД тестом)
    # Генерируем уникальный логин, чтобы не было конфликтов при повторных запусках
    unique_login = f"test_login_{os.getpid()}_{os.urandom(4).hex()}"
    
    payload = {
        "login": unique_login,
        "password": "test_password_123",
        "firstName": "TestName"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/courier", json=payload)
    
    # Проверка, что курьер успешно создан (опционально, но полезно для отладки)
    assert response.status_code == 201, f"Не удалось создать курьера: {response.text}"
    
    courier_data = response.json()
    
    # Ключевой момент: yield передает данные в тест
    yield courier_data
    
    # 2. Очистка данных (выполняется ПОСЛЕ теста, даже если он упал)
    courier_id = courier_data.get("id")
    if courier_id:
        requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
