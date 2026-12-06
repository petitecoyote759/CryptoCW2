from App import app, csrf
from flask_wtf.csrf import generate_csrf
from flask import jsonify





@app.route("/api/auth", methods=["POST"])
@csrf.exempt
def authCheck():
    # CSRF Token
    csrf_token = generate_csrf()

    response = jsonify({"csrf_token": csrf_token})

    response.set_cookie(
        "csrf_token", 
        csrf_token,
        httponly=False,
        secure=False, # True in production
        samesite="Lax",
        path="/")
    

    return response