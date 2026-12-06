from App import app, getRequestJson, sessions
from ConsoleHandler import sessionLock, latestSession
from typing import Any
from ..Handlers import DBHandler, JWTHandler
from flask import Response, jsonify
import Settings



@app.route("/api/login", methods=["POST"])
def login():

    # Require parameters
    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 
    if "error" in json:
        return json, 400

    # Attempt to log in
    result = DBHandler.login(json["username"], json["password"])
    if result == False:
        return {"error": "Login Failed."}

    # Create session
    sessionID, token = JWTHandler.generateSessionJWT()
    sessions[sessionID] = {"name": json["username"]}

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
        secure=False, # Should be secure in a production environment
        samesite="Lax",
        path="/",
        max_age=Settings.tokenDuration * 60 * 60
    )

    return response, 200