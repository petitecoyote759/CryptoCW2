import requests
from urllib.parse import quote
import hashlib, hmac
import pathlib
import os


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




def uploadProjectFile(project: str, path: str):
    headers = {
        "X-CSRFToken": csrf_token
    }

    with open(path, "rb") as file:
        fileData = file.read()

        fileHash = hashlib.sha256(fileData).hexdigest()

        file.seek(0) # reset to start of file
        response = session.post(
            f"{url}/api/researchers/project/{project}",
            files={"file": file},
            data={"hash": fileHash, "path": path},
            headers=headers
            )
    return response, response.text






def listProjectDirectory(project: str, path: str, recursive: bool = False):
    headers = {
        "X-CSRFToken": csrf_token
    }

    response = session.get(
        f"{url}/api/researchers/project/{project}/list", 
        headers=headers, 
        json={"path": path, "recursive": recursive}
        )

    json = response.json()

    if "error" in json:
        print(f"Error during getting directory : {json["error"]}")

    return json['directories']





def downloadFile(project: str, path: str):
    headers = {
        "X-CSRFToken": csrf_token
    }

    response = session.get(
        f"{url}/api/researchers/project/{project}",
        headers=headers,
        params={"path": path}
        )

    json = response.json()

    if "error" in json:
        print(f"Error: {json["error"]}")
        return

    if "warning" in json:
        print(f"Warning: {json["warning"]}")


    actualHash = hashlib.sha256(json["file"]["data"].encode()).hexdigest()

    expectedHash = json["file"]["hash"]

    if not hmac.compare_digest(actualHash.lower(), expectedHash.lower()):
        print(path, f"Integriy check on file '{path}' failed! It may have been tampered with.")



    targetPath = pathlib.Path(os.getcwd()) / "projects" / project / path
    targetPath.parent.mkdir(parents=True, exist_ok=True)

    with open(targetPath, "wb") as file:
        file.write(json["file"]["data"].encode())

    if json["file"]["signature"] != None:
        with open(f"{targetPath}.sig", "wb") as file:
            file.write(json["file"]["signature"].encode())







def requestSigCheck(project: str, path: str):
    headers = {
        "X-CSRFToken": csrf_token
    }

    response = session.get(
        f"{url}/api/researchers/project/{project}/checksignature", 
        headers=headers, 
        json={"path": path}
        )

    json = response.json()

    if "error" in json:
        print(f"Error during getting signature : {json["error"]}")

    return json['result']