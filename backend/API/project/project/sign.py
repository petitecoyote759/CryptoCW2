from App import app, getRequestJson, logger, getKey
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages


@app.route("/api/project/<project>/sign", methods=['POST', 'DELETE'])
@requires_session
@requires_perms(Perms.ProjectLeader)
def sign_file(project: str):

    # Require parameters
    json: dict[str, Any] = getRequestJson({"file_name": str}) 
    if "error" in json:
        return json, 400

    file_name: str = json["file_name"]
    user_id: str = session["id"]

    if DBHandler.user_can_access_project(user_id, project) == False:
        return {"error": Messages.ACCESS_DENIED}, 401

    project_id: str | None = DBHandler.get_project_id(project)
    if project_id == None:
        return {"error": Messages.ACCESS_DENIED}, 401

    username = session["username"]


    if request.method == 'POST':
        result: dict[str, str] = DBHandler.sign_project_file(user_id, project_id, file_name, getKey)

        if "error" in result:
            return {"error": result["error"]}

        return {"signature": result["signature"], "signer": username}, 200

    elif request.method == 'DELETE':
        result: dict[str, str] = DBHandler.unsign_project_file(user_id, project_id, file_name)

        if "error" in result:
            return {"error": result["error"]}

        return {"success": Messages.UNSIGN_SUCCESSFUL}, 200


    return {"error": Messages.METHOD_NOT_ALLOWED}, 405
                