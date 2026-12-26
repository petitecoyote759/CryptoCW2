from App import app, getRequestJson, addResponseHash, logger, getCurrentKey
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages



@app.route("/api/project/<project>/create", methods=["POST"])
@requires_session
@requires_perms(Perms.ProjectLeader)
def createProject(project: str):

    # Require parameters
    json: dict[str, Any] = getRequestJson({"name": str}) 
    if "error" in json:
        logger.error(f"Invalid inputs, request json error: '{json["error"]}'")
        return json, 400

    user_id = session["id"]

    success: bool = DBHandler.createProject(project, user_id, getCurrentKey())

    if success:
        return {"success": Messages.SUCCESSFUL_PROJECT_CREATE}, 201

    return {"error": Messages.FAILED_PROJECT_CREATE}, 500