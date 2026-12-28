from App import app, getRequestJson, csrf, logger
from flask_wtf.csrf import generate_csrf
from typing import Any
from Handlers import DBHandler
from flask import Response, jsonify, session
from API.messages import Messages
from Decorators.RateLimiter import rate_limited



@app.route("/api/login", methods=["POST"])
@csrf.exempt
@rate_limited(limit=10, window=60)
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
        logger.info(f"Failed login attempt, username: '{username}'")
        return {"error": Messages.LOGIN_FAILED}, 401

    id: str = result

    session.clear()
    session["authenticated"] = True
    session["username"] = username
    session["id"] = id

    roles: list[str] = DBHandler.getUserRoles(id)
    session["roles"] = roles



    csrf_token = generate_csrf()
    
    response = jsonify({
        "success": Messages.SUCCESSFUL_LOGIN,
        "csrf_token": csrf_token,
        "roles": roles
        })

    response.set_cookie(
        "csrf_token", 
        csrf_token,
        httponly=False,
        secure=False, # Should be true in production
        samesite="Lax",
        path="/")
        
    return response, 200