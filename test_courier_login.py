import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "[https://api.yandex-samokat.ru](https://api.yandex-samokat.ru)")

class TestCourierLogin:
    @pytest.mark.parametrize(
        "login_type, password_type, expected_status, expected_check",
        [
            ("valid", "valid", 200, lambda r: "id" in r.json()),
            ("missing", "valid", 400, lambda r: r.json().get("message") == "Login is required"),
            ("valid", "missing", 400, lambda r: r.json().get("message") == "Password is required"),
            ("invalid", "valid", 404, lambda r: r.json().get("message") == "Courier not found"),
        ],
    )
    def test_courier_login(self, courier, login_type, password_type, expected_status, expected_check):
        login = None
        password = None

        if login_type == "valid":
            login = courier["login"]
        elif login_type == "invalid":
            login = "fake_login"

        if password_type == "valid":
            password = courier["password"]
        elif password_type == "invalid":
            password = "fake_pass"

        payload = {}
        if login is not None:
            payload["login"] = login
        if password is not None:
            payload["password"] = password

        response = requests.post(f"{BASE_URL}/api/v1/courier/login", json=payload)

        assert response.status_code == expected_status
        assert expected_check(response)
