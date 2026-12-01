import requests
from urllib.parse import quote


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





def getResearcherProjects() -> list[str]:
    headers = {
        "X-CSRFToken": csrf_token
    }

    response = session.get(f"{url}/api/researchers/projects", headers=headers)

    json = response.json()

    if 'error' in json:
        return ['Error, cant find projects.']

    return json['projects']




