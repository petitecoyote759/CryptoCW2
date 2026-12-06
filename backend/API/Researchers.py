from App import app, getRequestJson, sessions, currentEncryptionKey, encryptionKeys
from ConsoleHandler import sessionLock, latestSession
from Handlers import DBHandler, JWTHandler
from Settings import *
from typing import Any
from flask import jsonify, Response, request
from werkzeug.utils import secure_filename
import hashlib
import hmac



@app.route("/api/researchers/login", methods=["POST"])
def loginResearcher():

    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 

    if "error" in json:
        return {"error": "Missing parameter in login request, ensure 'username' and 'password' parameters exist."}, 400

    result: dict[str, str] = DBHandler.loginResearcher(json["username"], json["password"])

    if "error" in result: # protects against enumeration
        return {"error": "Error during login, are your details correct?"}, 400

    sessionID, token = JWTHandler.generateSessionJWT()
    sessions[sessionID] = {"type": result["type"], "name": result["name"], "UUID": result["UUID"]}
    if result["type"] == "researcher":
        sessions[sessionID]["currentProject"] = "" # empty for no project

    # For console
    with sessionLock:
        latestSession.clear()
        latestSession.update(sessions)




    # Add cookie containing session id and make session for user    
    response: Response = jsonify({"success": "successfully logged in."})

    response.set_cookie(
        key="session_token",
        value=token, # SID
        httponly=True,
        secure=False,
        samesite="Lax",
        path="/",
        max_age=tokenDuration * 60 * 60
    )

    return response, 200






@app.route("/api/researchers/projects", methods=["GET"])
def getProjects():
    token = request.cookies.get("session_token")

    if token == None:
        return 'Not Logged In', 400

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return 'JWT Not Valid', 401

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 400

    projects = DBHandler.getResearcherProjects(sessionData["UUID"])

    return projects, 200





@app.route("/api/researchers/project/<project>", methods=["POST"])
def uploadProjectFile(project: str):
    token = request.cookies.get("session_token")

    if token == None:
        return 'Not Logged In', 400

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return 'JWT Not Valid', 401

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 400


    if 'file' not in request.files:
        return {"error": "Missing file..."}, 400

    file = request.files['file']

    if file.filename == '' or file.filename == None:
        return {"error": "No file selected"}, 400

    path = request.form.get("path")
    if path == None:
        return {"error": "Missing 'path' parameter"}
    path = path.replace('/', '\\')

    filename = secure_filename(file.filename)

    fileData = file.read()
    actualHash = hashlib.sha256(fileData).hexdigest()

    expectedHash = request.form.get("hash")
    if expectedHash == None:
        return {"error": "Missing file hash in json."}


    if not hmac.compare_digest(actualHash.lower(), expectedHash.lower()):
        return {"error": "Integrity check failed."}, 400


    DBHandler.saveFile(project, path, fileData, actualHash, encryptionKeys[currentEncryptionKey], currentEncryptionKey)


    return {"success": f"File {filename} saved."}










@app.route("/api/researchers/project/<project>", methods=["GET"])
def downloadProjectFile(project: str):
    token = request.cookies.get("session_token")

    if token == None:
        return 'Not Logged In', 400

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return 'JWT Not Valid', 401

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 400

    
    errorResponse = {"error": "Access Denied or project does not exist"}, 401

    if DBHandler.researcherCanAccessProject(sessionData["UUID"], project) == False:
        return errorResponse





    

    path = request.args.get('path')
    if path == None:
        return {"error": "Missing 'path' parameter"}
    path = path.replace('/', '\\')


    result = DBHandler.fetchFile(project, path, encryptionKeys)
    if "error" in result:
        return {"error": "File does not exist"}

    response = {}
    if "warning" in result:
        response["warning"] = "File integrity check failed, it may have been modified."

    response["file"] = {
        "data": result[0].decode('utf-8'),
        "signature": result[1],
        "hash": result[2]
    }
    return response











@app.route("/api/researchers/project/<project>/list", methods=["GET"])
def listProjectDirectory(project: str):
    token = request.cookies.get("session_token")

    if token == None:
        return 'Not Logged In', 400

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return 'JWT Not Valid', 401

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 400



    json = getRequestJson({"path": str, "recursive": bool})
    if "error" in json:
        return {"error": "Missing 'path' or 'recursive' in json body."}, 400


    errorResponse = {"error": "Access Denied or project does not exist"}, 401

    if DBHandler.researcherCanAccessProject(sessionData["UUID"], project) == False:
        return errorResponse


    files = DBHandler.listProjectFiles(project, json["path"], json["recursive"])

    return {"directories": files}, 200













@app.route("/api/researchers/project/<project>/checksignature", methods=["GET"])
def getSignatureCheck(project: str):
    token = request.cookies.get("session_token")

    if token == None:
        return 'Not Logged In', 400

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return 'JWT Not Valid', 401

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 400



    json = getRequestJson({"path": str})
    if "error" in json:
        return {"error": "Missing 'path' or 'recursive' in json body."}, 400


    errorResponse = {"error": "Access Denied or project does not exist"}, 401

    if DBHandler.researcherCanAccessProject(sessionData["UUID"], project) == False:
        return errorResponse


    files = DBHandler.getSignatureCheck(project, json["path"])

    if "error" in files:
        return {"error": "file not found"}

    return files  #{"signature": signature, "data": data, "name": name}