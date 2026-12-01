import jwt
from uuid import UUID, uuid4
from App import signingKey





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