from App import app, getRequestJson, sessions
from ConsoleHandler import sessionLock, latestSession
from Handlers import DBHandler, JWTHandler
from Settings import *
from typing import Any
from flask import jsonify, Response, request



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

