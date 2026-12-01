import requests


url = "http://127.0.0.1:5000"

session = requests.Session()

def getCSRFToken():
    response = session.post(f"{url}/api/auth")
    response.raise_for_status()

    return response.json()["csrf_token"]

csrf_token = getCSRFToken()






def loginResearcher(username: str, password: str) -> requests.Response:
    data = { "username": username, "password": password }
    headers = {
        "X-CSRFToken": csrf_token
    }

    response = session.post(f"{url}/api/researchers/login", json=data, headers=headers)

    return response