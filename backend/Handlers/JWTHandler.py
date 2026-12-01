import jwt
from uuid import UUID, uuid4
from App import signingKey
from typing import Any




def generateSessionJWT() -> tuple[str, str]:

    sessionID: str = str(uuid4())

    claims = {
        "sessionID": sessionID
    }

    token = jwt.encode(
        headers={"typ": "JWT"},
        key=signingKey,
        payload=claims,
        algorithm="HS256"
    )

    return (sessionID, token)


def getSessionID(token: str) -> dict[str, str]:

    try:
        return {"sessionID": jwt.decode(token, options={"verify_signature": False}, algorithms="HS256")["sessionID"]}
    except:
        return {"error": "failed JWT decode"}


def JWTIsValid(token: str) -> dict[str, Any]:
    try: 
        return {"sessionID": jwt.decode(token, signingKey, algorithms="HS256")}
    except:
        return {"error": "not valid"}