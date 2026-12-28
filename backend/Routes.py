from flask import Flask, send_from_directory
import os
from App import app


DIST_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "dist"
)


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    file_path = os.path.join(DIST_FOLDER, path)

    if path and os.path.isfile(file_path):
        return send_from_directory(DIST_FOLDER, path)

    return send_from_directory(DIST_FOLDER, "index.html")