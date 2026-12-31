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