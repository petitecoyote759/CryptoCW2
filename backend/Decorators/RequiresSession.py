from flask import session
from functools import wraps





def requires_session(*required_perms):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):

            if session.get("authenticated", False) == False:
                return {"error": "Session missing or invalid"}, 401

            return func(*args, **kwargs)

        return wrapper
    return decorator





