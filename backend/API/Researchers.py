from ..app import app, getRequestJson
from ..Handlers import DBHandler
from ..Settings import *
from typing import Any
from flask import jsonify, Response



@app.route("/api/researchers/login", methods=["POST"]):
def login():

    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 

    if "error" in json:
        return {"error": "Missing parameter in login request, ensure 'username' and 'password' parameters exist."}, 400

    result: dict[str, str] = DBHandler.login(json["username"], json["password"])

    if "error" in result:
        return {"error": "Error during login, are your details correct?"}, 400

    # Add cookie containing session id and make session for user    
    response: Response = jsonify({"success": "successfully logged in."})

    response.set_cookie(
        key="session_token",
        value="", # SID
        httponly=True,
        secure=True,
        samesite="Lax",
        path="/",
        max_age=tokenDuration * 60 * 60
    )

    return response, 200


