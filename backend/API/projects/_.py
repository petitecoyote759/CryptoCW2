from App import app, getRequestJson, addResponseHash
from typing import Any
from ...Handlers import DBHandler
from flask import request
from ...Handlers import SessionHandler


@app.route("/api/projects", methods=["GET"])
def getProjects():

    result, code = SessionHandler.getSessionInfo()
    if code != 200:
        return result, code

    username = result["username"]


    projects = DBHandler.getUserProjects(username)


    return addResponseHash({"projects": projects}), 200