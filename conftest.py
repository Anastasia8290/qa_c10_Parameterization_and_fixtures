import os
import uuid
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "[https://api.yandex-samokat.ru](https://api.yandex-samokat.ru)")

@pytest.fixture
def courier():
    login = f"courier_{uuid.uuid4().hex[:8]}"
    courier_data = {
        "login": login,
        "password": "1234",
        "firstName": "Test",
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/couriers",
        json=courier_data,
        timeout=10
    )
    response.raise_for_status()
    created_data = response.json()
    courier_id = created_data["id"]

    yield {
        "login": courier_data["login"],
        "password": courier_data["password"],
        "id": courier_id,
    }

    requests.delete(
        f"{BASE_URL}/api/v1/couriers/{courier_id}",
        timeout=10
    )
