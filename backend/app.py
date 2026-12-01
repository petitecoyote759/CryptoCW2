from flask import Flask, request, session
from flask_cors import CORS
import os, json
from pathlib import Path
from typing import Any
from flask_wtf.csrf import CSRFProtect





def getRequestJson(required: dict[str, type], soft: bool = False) -> dict[str, Any]:
    """
    Gets the json from the most recent request, if 'soft' then it will not return error on missing param
    """

    data = request.get_json()
    values: dict[str, Any] = {}

    for key in required:
        value: Any | None = data.get(key)
        if value == None:
            if soft:
                continue
            else:
                return {"error": f"missing {key} in parameters"}
        if not isinstance(value, required[key]): # is not correct type
            if soft:
                continue
            else:
                return {"error": f"parameter {key} was incorrect type, should be {required[key]}"}
        values[key] = value

    return values






app = Flask(__name__)
CORS(app,
     resources={
         r"/api/*": {
             "origins": ["http://localhost:5173"] # Would need to be changed in a non-prototype system
         }
     },
     supports_credentials=True)
