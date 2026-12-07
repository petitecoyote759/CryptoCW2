from App import app, getRequestJson, addResponseHash
from typing import Any
from ..Handlers import DBHandler
from flask import request
from ..Handlers import SessionHandler


#@app.route("/api/path", methods=[])
def example():

    # Require parameters
    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 
    if "error" in json:
        return json, 400


    result, code = SessionHandler.getSessionInfo()
    if code != 200:
        return result, code


    # Perform Actions



    return addResponseHash({}), 200