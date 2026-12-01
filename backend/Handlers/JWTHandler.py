import jwt
from uuid import UUID, uuid4
from ..app import signingKey





def generateSessionJWT() -> tuple[UUID, str]:

    sessionID: UUID = uuid4()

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