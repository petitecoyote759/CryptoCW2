from flask import session, request
from functools import wraps
from threading import Lock
import time
from App import logger
from API.messages import Messages


class RateLimiter:
    def __init__(self):
        self.all_attempts: dict[str, list[float]] = {}
        self.lock = Lock()

    def check(self, key: str, limit: int, window: float) -> tuple[bool, float]:
        now = time.monotonic()
        with self.lock:
            client_attempts = self.all_attempts.get(key)
            if client_attempts == None:
                self.all_attempts[key] = []
                return False, 0
            
            while len(client_attempts) > 0 and client_attempts[0] <= now - window:
                client_attempts.pop(0) # Remove attempts outside window
            
            attempts_in_window = len(client_attempts)
            if attempts_in_window >= limit:
                time_since_last = now - client_attempts[0]
                wait_duration = window - time_since_last
                return True, wait_duration
            
            client_attempts.append(now)
            return False, 0

rate_limiter: RateLimiter = RateLimiter() 




def rate_limited(limit: int, window: float):
    """
    'limit':
        The max amount of requests allowed in the window
    'window':
        Amount of time the limiter checks for in seconds
    """
    def decorator(func):
        func_name: str = func.__name__
        @wraps(func)
        def wrapper(*args, **kwargs):

            requires_wait, wait = rate_limiter.check(f"{func_name}-{request.remote_addr}", limit, window)
            if requires_wait:
                logger.warning(f"Client '{request.remote_addr}' hit rate limiter on '{func_name}'")
                return {"error": Messages.RATE_LIMIT_REACHED}, 429

            return func(*args, **kwargs)

        return wrapper
    return decorator






