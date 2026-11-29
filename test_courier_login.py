import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


class TestCourierLogin:

    @pytest.mark.parametrize(
        "login_type, password_type, expected_status",
        [
           ("valid", "valid", 200),      # Позитивный сценарий: верные логин и пароль
            ("missing", "valid", 400),   # Негативный: отсутствует логин
            ("valid", "missing", 400),  # Негативный: отсутствует пароль
            ("invalid", "valid", 404),   # Негативный: неверный логин
        ],
    )
    def test_courier_login(
        self,
        courier,
        login_type,
        password_type,
        expected_status,
    ):
        if login_type == "valid":
            login = courier["login"]
        elif login_type == "missing":
            login = ""
        elif login_type == "invalid":
            login = "nonexistent_login"

        if password_type == "valid":
            password = courier["password"]
        elif password_type == "missing":
            password = ""


        payload = {
            "login": login,
            "password": password,
        }

        response = requests.post(
            f"{BASE_URL}/api/v1/courier/login",
            json=payload
        )

        assert response.status_code == expected_status
    # Дополнительная проверка тела ответа
        if expected_status == 200:
            # При успешной авторизации проверяем наличие поля "id"
            assert "id" in response.json()
        else:
            # При ошибках проверяем наличие поля "message" с описанием ошибки
            assert "message" in response.json()