from App import app, getRequestJson, logger
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages
from HelperFunctions import convert_id_to_name


@app.route("/api/project/<project>/files", methods=["GET"])
@requires_session
@requires_perms(Perms.Researcher, Perms.ProjectLeader)
def manage_files(project: str):

    id = session["id"]
    allowed: bool = DBHandler.user_can_access_project(id, project)
    if allowed == False:
        return {"error": Messages.ACCESS_DENIED}, 401
    

    if request.method == "GET":
        file_name: str | None = request.headers.get("file")
        if file_name == None: # list mode

            
            project_files = DBHandler.get_project_files(project)

            project_files = convert_id_to_name(project_files, "signer_id", "signer")

            return { "files": project_files }, 200

        else: # Download specific file mode
            result = DBHandler.retrieve_project_file(project, file_name)
            if result == None:
                return {"error": Messages.PROJECT_FILE_NOT_FOUND}, 404
            file = result[0]
            stored_hash = result[1]
            signature = result[2]
            signer_id = result[3]
            signer_name = DBHandler.get_user_name(signer_id)
            return {"file": file, "hash": stored_hash, "signature": signature, "signer": signer_name}, 200




    return {"error": "Not Implemented."}, 500