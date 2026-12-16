from App import app, getRequestJson, addResponseHash
from typing import Any
from ....Handlers import DBHandler
from flask import request
from ....Handlers import SessionHandler


@app.route("/api/project/<project>/create", methods=["POST"])
def example(project: str):

    # Require parameters
    json: dict[str, Any] = getRequestJson({"name": str}) 
    if "error" in json:
        return json, 400


    result, code = SessionHandler.getSessionInfo()
    if code != 200:
        return result, code
    username = result["username"]


    # Perform Actions
    roles = DBHandler.getUserRoles(username)

    DBHandler.createProject()



    return addResponseHash({}), 200