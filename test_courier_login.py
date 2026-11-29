import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

class TestCourierLogin:
    @pytest.mark.parametrize(
        "login, password, expected_status, expected_message_part",
        [
            # Позитивный сценарий: используем данные из фикстуры courier
            ("from_fixture", "from_fixture", 200, None),

            # Негативные сценарии: теперь с реальными текстами ошибок API
            (None, "any_password", 400, "Недостаточно данных для входа"),
            ("any_login", None, 400, "Недостаточно данных для входа"),
            ("wrong_login", "wrong_password", 404, "Учетная запись не найдена"),
        ]
    )
    def test_courier_login(self, login, password, expected_status, expected_message_part, courier):
        # Если в тесте указано "from_fixture", берём реальные данные курьера из фикстуры
        if login == "from_fixture":
            login = courier["login"]
            password = courier["password"]

        payload = {}
        if login is not None:
            payload["login"] = login
        if password is not None:
            payload["password"] = password

        response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)

        # 1. Проверяем статус код
        assert response.status_code == expected_status

        # 2. Проверяем сообщение об ошибке, если оно ожидается
        if expected_message_part:
            json_response = response.json()
            assert "message" in json_response, f"В ответе нет поля 'message'. Ответ: {json_response}"
            actual_message = json_response.get("message", "")
            assert expected_message_part in actual_message, \
                f"Сообщение не совпадает. Ожидалось: '{expected_message_part}', получено: '{actual_message}'"
        else:
            # Для успешного входа проверяем наличие ID
            assert "id" in response.json(), "При успешном входе должен возвращаться ID курьера"