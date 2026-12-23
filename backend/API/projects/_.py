from App import app, getRequestJson, addResponseHash
from typing import Any
from ...Handlers import DBHandler
from flask import request, session
from ...Handlers import SessionHandler
from ...Decorators.Permissions import requires_perms, Perms
from ...Decorators import *


@app.route("/api/projects", methods=["GET"])
@requires_perms(Perms.Researcher, Perms.ProjectLeader)
@requires_session
def getProjects():

    username = session["username"]

    projects = DBHandler.getUserProjects(username)

    return {"projects": projects}, 200