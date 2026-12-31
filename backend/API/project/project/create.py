from App import app, getRequestJson, logger, getCurrentKey
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages



@app.route("/api/project/<project>/create", methods=["POST"])
@requires_session
@requires_perms(Perms.ProjectLeader)
@rate_limited(limit=2, window=60)
def createProject(project: str):

    # Require parameters
    json: dict[str, Any] = getRequestJson({"name": str}) 
    if "error" in json:
        return json, 400

    user_id = session["id"]

    success: bool = DBHandler.createProject(project, user_id, getCurrentKey()[0])

    if success:
        return {"success": Messages.SUCCESSFUL_PROJECT_CREATE}, 201

    return {"error": Messages.FAILED_PROJECT_CREATE}, 500