from App import app
from API import *
import pytest



@pytest.fixture
def client():

    with app.test_client() as client:
        yield client


def test_failed_login(client):

    response = client.post("/api/login",json={"username": "some_username", "password": "some_password"})
    
    assert response.status_code == 401
    assert "error" in response.json

def test_missing_inputs_login(client):

    response = client.post("/api/login", json={"something_else": "yup!"})

    assert response.status_code == 400
    assert "error" in response.json

def test_enumeration(client):

    responseA = client.post("/api/login", json={"username": "username", "password": "some_password"})
    responseB = client.post("/api/login", json={"username": "other_username", "password": "some_password"})

    assert responseA.status == responseB.status
    assert responseA.json == responseB.json

    

def test_successful_login(client):

    response = client.post("/api/login", json={"username": "username", "password": "pass123"})

    assert response.status_code == 200
    print(client._cookies)
    csrf_cookie = client.get_cookie("csrf_token") 
    assert csrf_cookie is not None

    with client.session_transaction() as session:
        assert session["authenticated"] is True
        assert session["username"] == "username"
        assert session["id"] is not None
        assert isinstance(session["roles"], list)
    
