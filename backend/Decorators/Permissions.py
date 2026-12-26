from flask import session
from enum import Enum
from functools import wraps





class Perms(Enum):
    Researcher = "researcher"
    ProjectLeader = "project_leader"
    Admin = "admin"
    





def requires_perms(*required_perms):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user_perms = session.get("roles", [])

            if any(perm.value in user_perms for perm in required_perms) == False:

                return {"error": f"Missing required permissions, found '{user_perms}'."}, 403

            return func(*args, **kwargs)

        return wrapper
    return decorator





