from App import app, getRequestJson, logger, getKey
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages


@app.route("/api/check-signature", methods=['POST'])
@requires_session
@requires_perms(Perms.ProjectLeader, Perms.Researcher)
def check_signature():

    # Require parameters
    json: dict[str, Any] = getRequestJson({"file": str, "project": str}) 
    if "error" in json:
        return json, 400

    
    file_name: str = json["file"]
    project_name: str = json["project"]
    project_id: str | None = DBHandler.get_project_id(project_name)
    if project_id == None:
        return {"error": Messages.ACCESS_DENIED}, 401

    user_id = session["id"]

    if DBHandler.user_can_access_project(user_id, project_id) == False:
        return {"error": Messages.ACCESS_DENIED}, 401

    sig_check_data = DBHandler.check_signature(file_name, project_id, getKey)

    if "error" in sig_check_data:
        type: str = sig_check_data["type"]
        if type == "no-sig":
            return {"failure": "This file was not signed."}, 200
        if type == "no-file":
            return {"failure": "This file was not found."}, 400 

        return {"error": sig_check_data["error"]}, 500


    signer_id = sig_check_data["signer_id"]
    signer_name = DBHandler.get_user_name(signer_id)
       
    return {
        "success": sig_check_data["success"], 
        "signature": sig_check_data["signature"], 
        "signer": signer_name, 
        "public_key_bytes": sig_check_data["public_key_bytes"]
    }, 200