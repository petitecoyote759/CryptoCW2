from flask import Flask, request, session
from flask_cors import CORS
import os, json
from pathlib import Path
from typing import Any
from flask_wtf.csrf import CSRFProtect
from configparser import ConfigParser, SectionProxy
import Settings

import threading
from ConsoleHandler import handleConsole



def getEnvItem(name: str, collection: SectionProxy) -> str:
    if name not in collection:
        raise Exception(f"Missing item '{name}' in .env")
    return collection[name]



# Reading Keys

parser = ConfigParser()
parser.read(Path(__file__).parent / ".env")
if 'Keys' not in parser:
    raise Exception("Missing 'Keys' section in .env")
keys = parser['Keys']
signingKey: str = getEnvItem("signing_key", keys)








sessions: dict[str, dict[str, str]] = {}    


    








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
app.config['MAX_CONTENT_LENGTH'] = Settings.maxFileSize * 1024 * 1024
CORS(app,
     resources={
         r"/api/*": {
             "origins": ["http://localhost:5173"] # Would need to be changed in a non-prototype system
         }
     },
     supports_credentials=True)

app.secret_key = signingKey
csrf = CSRFProtect(app)






def runFlask():
    commandThread = threading.Thread(target=handleConsole)
    commandThread.start()

    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)