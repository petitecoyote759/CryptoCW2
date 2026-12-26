from flask import Flask, request, session
from flask_cors import CORS
import os, json, base64, hashlib
from pathlib import Path
from typing import Any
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






def addResponseHash(data: dict[str, Any]):
    """Adds a hash to the response for integrity checks"""
    hash = hashlib.sha256(json.dumps(
        data, 
        sort_keys=True,
        separators=(",", ":"),
        default=str
        ).encode()).hexdigest
    data["ResponseIntegrityHash"] = hash
    
    return data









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






app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False, ssl_context="adhoc")