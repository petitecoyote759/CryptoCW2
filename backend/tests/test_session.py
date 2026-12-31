from Handlers import DBHandler
from pytest import MonkeyPatch
from Decorators.Permissions import Perms

researcher: str = str(Perms.Researcher)

TEST_USER = "test_user"
TEST_PASSWORD = "test_password"



def test_session_after_successful_login(client, monkeypatch: MonkeyPatch):

    monkeypatch.setattr(
        DBHandler,
        "loginUser",
        lambda username, password: "3ad6dd8f-b598-4e1e-8e53-ac194f16cd7e"
    )

    monkeypatch.setattr(
        DBHandler,
        "getUserRoles",
        lambda user_id: [researcher]
    )

    login_response = client.post(
        "/api/login",
        json={
            "username": TEST_USER,
            "password": TEST_PASSWORD
        }
    )

    assert login_response.status_code == 200

    response = client.get("/api/session")

    assert response.status_code == 200

    data = response.get_json()

    assert data.get("username") == TEST_USER
    assert data.get("roles") == [researcher]
    assert "csrf_token" in data



def test_session_access_without_auth(client):

    response = client.get("/api/session")

    assert response.status_code == 401
