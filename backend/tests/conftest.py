import pytest
from App import app






@pytest.fixture
def client():
    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False
    })

    with app.test_client() as client:
        yield client





@pytest.fixture
def make_session(client):

    def authenticate(
        user_id="user-123",
        username="test_user",
        roles=None
    ):
        if roles is None:
            roles = ["researcher"]

        with client.session_transaction() as session:
            session["authenticated"] = True
            session["id"] = user_id
            session["username"] = username
            session["roles"] = roles

        return client

    return authenticate


@pytest.fixture
def researcher_client(make_session):
    return make_session(
        user_id="f9de26d1-7da5-4134-9f1c-72c093a2cdab",
        username="researcher",
        roles=["researcher"]
    )


@pytest.fixture
def leader_client(make_session):
    return make_session(
        user_id="1fc4eb39-4e5d-4d9e-aaaf-02184eccf373",
        username="leader",
        roles=["project_leader"]
    )