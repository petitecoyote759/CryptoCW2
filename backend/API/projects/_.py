from App import app, getRequestJson, addResponseHash
from ...Handlers import DBHandler
from flask import request, session
from ...Decorators import *


@app.route("/api/projects", methods=["GET"])
@requires_perms(Perms.Researcher, Perms.ProjectLeader)
@requires_session
def getProjects():

    user_id = session["id"]

    projects = DBHandler.getUserProjects(user_id)

    return {"projects": projects}, 200