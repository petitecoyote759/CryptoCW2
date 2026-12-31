from flask import Flask, request, session
from flask_cors import CORS
import os, json, base64, hashlib
from pathlib import Path
from typing import Any, Union
from types import NoneType, UnionType
import typing
import datetime
from flask_wtf.csrf import CSRFProtect
from configparser import ConfigParser, SectionProxy
import Settings
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S"
)


import threading



logger = logging.getLogger(__name__)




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

encryptionKey0: str = getEnvItem("encryption_key0", keys)
encryptionKey1: str = getEnvItem("encryption_key1", keys)
encryptionKey2: str = getEnvItem("encryption_key2", keys)
encryptionKeys = [encryptionKey0, encryptionKey1, encryptionKey2]



def saveEnv():
    
    parser["Keys"]["encryption_key0"] = encryptionKeys[0]
    parser["Keys"]["encryption_key1"] = encryptionKeys[1]
    parser["Keys"]["encryption_key2"] = encryptionKeys[2]

    with open(Path(__file__).parent / ".env", "w") as configFile:
        parser.write(configFile)





for i in range(len(encryptionKeys)):
    print(encryptionKeys[i])
    if encryptionKeys[i] in {"\"\"", ""}:
        encryptionKeys[i] = base64.b64encode(os.urandom(32)).decode('utf-8') 
        saveEnv()

currentEncryptionKey: int = int(getEnvItem("current_encryption_key", keys))


def getCurrentKey() -> tuple[str, int]:
    return encryptionKeys[currentEncryptionKey], currentEncryptionKey

def getKey(number: int) -> str | None:
    if (0 <= number and number < len(encryptionKeys)) == False:
        return None
    return encryptionKeys[number]




def _type_is_nullable(var_type: type | UnionType):
    origin = typing.get_origin(var_type)
    if origin is Union or origin is UnionType:
        return NoneType in typing.get_args(var_type)

    return False

def getRequestJson(required: dict[str, type | UnionType]) -> dict[str, Any]:
    """
    Gets the json from the most recent request, if nullable (union with None) then it will return None instead of error on missing param
    """

    data = request.get_json()
    if not isinstance(data, dict):
        logger.error(f"Incorrect json type in request. Found {type(data)}")
        return {"error": f"Missing json"}
    values: dict[str, Any] = {}

    for key in required:
        var_type: type | UnionType = required[key] 
        value: Any | None = data.get(key)
        if value == None:
            if _type_is_nullable(var_type):
                values[key] = None
            else:
                logger.warning(f"Request sent missing required parameter '{key}'")
                return {"error": f"missing {key} in parameters"}
        if not isinstance(value, required[key]): # is not correct type
            logger.warning(f"When accessing required parameters from json, one was the wrong type. required = '{required}', data = '{data}'")
            if _type_is_nullable(var_type):
                values[key] = None
            else:
                return {"error": f"parameter {key} was incorrect type, should be {required[key]}"}
        values[key] = value

    return values






app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = Settings.maxFileSize * 1024 * 1024
CORS(app,
     resources={
         r"/api/*": {
             "origins": ["https://localhost:5173"] # Would need to be changed in a non-prototype system
         }
     },
     supports_credentials=True)

app.secret_key = signingKey
app.permanent_session_lifetime = datetime.timedelta(minutes=Settings.tokenDuration)
csrf = CSRFProtect(app)





def runFlask():
    print(app.url_map)
    app.run(
        host='0.0.0.0', 
        port=5000, 
        debug=True, 
        use_reloader=False, 
        ssl_context=('cert.pem', 'key.pem')
    )