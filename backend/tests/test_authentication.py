import pytest
from App import app
from Handlers import DBHandler
from API.messages import Messages
from Decorators.Permissions import Perms

researcher: str = str(Perms.Researcher)
project_leader: str = str(Perms.ProjectLeader)
admin: str = str(Perms.Admin)



VALID_USERNAME = "username"
VALID_PASSWORD = "pass123"
VALID_USER_ID = "22a65d10-1fd5-483a-92ab-59b83205e93f"



@pytest.fixture
def valid_login(monkeypatch: pytest.MonkeyPatch):

    def fake_login(username: str, password: str):
        """Fake login function made to mimic DBHandler.loginUser, later used to replace it for tests."""
        if username == VALID_USERNAME and password == VALID_PASSWORD:
            return VALID_USER_ID

        return None

    monkeypatch.setattr(
        DBHandler,
        "loginUser",
        fake_login
    )

    monkeypatch.setattr(
        DBHandler,
        "getUserRoles",
        lambda user_id: [researcher]
    )

    monkeypatch.setattr( # Remove rate limiter
        "Decorators.RateLimiter.rate_limiter.check",
        lambda key, limit, window: (False, 0)
    )

    return {
        "username": VALID_USERNAME,
        "password": VALID_PASSWORD
    }




def test_login_with_valid_credentials(client, valid_login):

    response = client.post(
        "/api/login",
        json=valid_login
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "success" in data
    assert "csrf_token" in data
    assert "roles" in data

    assert data["roles"] == [researcher]


    with client.session_transaction() as session:
        assert session["authenticated"] is True
        assert session["username"] == VALID_USERNAME
        assert session["id"] == VALID_USER_ID
        assert session["roles"] == [researcher]



def test_login_with_incorrect_password(client, valid_login):

    response = client.post(
        "/api/login",
        json={
            "username": VALID_USERNAME,
            "password": "incorrect password"
        }
    )

    assert response.status_code == 401

    data = response.get_json()

    assert "success" not in data
    assert "csrf_token" not in data
    assert "roles" not in data
    assert "error" in data
    assert data["error"] == Messages.LOGIN_FAILED

    with client.session_transaction() as session:
        assert session.get("authenticated") != True # None or False


def test_login_with_incorrect_username(client, valid_login):

    response = client.post(
        "/api/login",
        json={
            "username": "unknown username",
            "password": VALID_PASSWORD
        }
    )

    assert response.status_code == 401

    data = response.get_json()

    assert "success" not in data
    assert "csrf_token" not in data
    assert "roles" not in data
    assert "error" in data
    assert data["error"] == Messages.LOGIN_FAILED

    with client.session_transaction() as session:
        assert session.get("authenticated") != True # None or False


def test_login_with_no_username(client, valid_login):

    response = client.post(
        "/api/login",
        json={
            "password": VALID_PASSWORD
        }
    )

    assert response.status_code == 400
    assert "error" in response.get_json()





@pytest.mark.parametrize(
    "username,password",
    [
        (123, "password"),
        (True, "password"),
        (None, "password"),
        ("user", 123),
        ("user", True),
        ("user", None),
        (["user"], "password"),
        ("user", ["password"]),
    ]
)
def test_login_incorrect_parameter_types(client, valid_login, username, password):

    response = client.post(
        "/api/login",
        json={
            "username": username,
            "password": password
            }
        )

    assert response.status_code == 400




def test_login_rejects_null_json(client):
    response = client.post(
        "/api/login",
        data="null",
        content_type="application/json"
    )

    assert response.status_code == 400