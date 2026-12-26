from App import app, getRequestJson, logger
from typing import Any
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from API.messages import Messages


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
            
            signer_names = {}
            project_files = DBHandler.get_project_files(project)
            for file in project_files:
                id = file["signer_id"]
                del file["signer_id"]


                if id == None:
                    file["signer"] = None
                    continue

                if id in signer_names:
                    file["signer"] = signer_names[id]
                    continue

                name = DBHandler.get_user_name(id)
                signer_names[id] = name
                file["signer"] = name
                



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