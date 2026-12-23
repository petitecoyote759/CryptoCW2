from App import app, getRequestJson, addResponseHash, csrf, logger
from flask_wtf.csrf import generate_csrf
from typing import Any
from ..Handlers import DBHandler
from flask import Response, jsonify, session
from messages import Messages



@app.route("/api/login", methods=["POST"])
@csrf.exempt
def login():

    # Require parameters
    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 
    if "error" in json:
        return json, 400

    username: str = json["username"]
    password: str = json["password"]

    # Attempt to log in
    result = DBHandler.loginUser(username, password)
    if result == None:
        logger.info(f"Failed login attempt, username: '{username}', password: '{password}'")
        return {"error": Messages.LOGIN_FAILED}

    id: str = result

    session.clear()
    session["authenticated"] = True
    session["username"] = username
    session["id"] = id

    roles: list[str] = DBHandler.getUserRoles(username) or []
    session["roles"] = roles



    csrf_token = generate_csrf()
    
    response = jsonify({
        "success": Messages.SUCCESSFUL_LOGIN,
        "csrf_token": csrf_token
        })

    response.set_cookie(
        "csrf_token", 
        csrf_token,
        httponly=False,
        secure=True,
        samesite="Lax",
        path="/")
        
    return response, 200