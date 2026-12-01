from App import app, getRequestJson, sessions
from ConsoleHandler import sessionLock, latestSession
from Handlers import DBHandler, JWTHandler
from Settings import *
from typing import Any
from flask import jsonify, Response



@app.route("/api/researchers/login", methods=["POST"])
def loginResearcher():

    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 

    if "error" in json:
        return {"error": "Missing parameter in login request, ensure 'username' and 'password' parameters exist."}, 400

    result: dict[str, str] = DBHandler.loginResearcher(json["username"], json["password"])

    if "error" in result:
        return {"error": "Error during login, are your details correct?"}, 400

    sessionID, token = JWTHandler.generateSessionJWT()
    sessions[sessionID] = {"type": result["type"], "name": result["name"]}
    if result["type"] == "researcher":
        sessions[sessionID]["currentProject"] = ""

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
        secure=True,
        samesite="Lax",
        path="/",
        max_age=tokenDuration * 60 * 60
    )

    return response, 200


