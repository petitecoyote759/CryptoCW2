from App import app, getRequestJson, addResponseHash, logger
from typing import Any
from ..Handlers import DBHandler
from flask import request
from ..Decorators import *
from messages import Messages


#@app.route("/api/path", methods=[])
@requires_session
@requires_perms(Perms.Researcher)
def example():

    # Require parameters
    json: dict[str, Any] = getRequestJson({"username": str, "password": str}) 
    if "error" in json:
        return json, 400



    # Perform Actions



    return {}, 200