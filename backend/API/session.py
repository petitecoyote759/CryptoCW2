from App import app, getRequestJson, logger, csrf
from typing import Any
from Handlers import DBHandler
from flask import request, session, jsonify
from Decorators import *
from API.messages import Messages
from flask_wtf.csrf import generate_csrf


@app.route("/api/session", methods=["GET"])
@csrf.exempt
@requires_session
def get_session():

    csrf_token = generate_csrf()

    response = jsonify({
        "username": session["username"],
        "csrf_token": csrf_token,
        "roles": session["roles"]
    })     
    
    return response, 200