from App import sessions
import JWTHandler
from flask import request



def getSessionInfo() -> tuple[dict[str, str], int]:
    token = request.cookies.get("session_token")

    if token == None:
        return {"error": "Not logged in."}, 401

    result = JWTHandler.JWTIsValid(token)
    if "error" in result:
        return result, 400

    sessionID = result["sessionID"]
    sessionData = sessions.get(sessionID)
    if sessionData == None:
        return {"error": "Invalid session ID, please log in again."}, 401

    return sessionData, 200

    

    
def createSession(username: str):

    sessionID, token = JWTHandler.generateSessionJWT()
    sessions[sessionID] = {
        "username": username
        }

    return token