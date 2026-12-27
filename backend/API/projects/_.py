from App import app, getRequestJson
from Handlers import DBHandler
from flask import request, session
from Decorators import *
from HelperFunctions import convert_id_to_name


@app.route("/api/projects", methods=["GET"])
@requires_perms(Perms.Researcher, Perms.ProjectLeader)
@requires_session
def getProjects():

    user_id = session["id"]

    projects = DBHandler.getUserProjects(user_id)

    projects = convert_id_to_name(projects, "owner_id", "owner")

    return {"projects": projects}, 200