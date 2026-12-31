import pytest
from App import app
from Decorators.Permissions import Perms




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
            roles = [str(Perms.Researcher)]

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
        user_id="researcher-123",
        username="researcher",
        roles=[str(Perms.Researcher)]
    )


@pytest.fixture
def leader_client(make_session):
    return make_session(
        user_id="leader-123",
        username="leader",
        roles=[str(Perms.ProjectLeader)]
    )