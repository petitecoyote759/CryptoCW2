from enum import Enum


class Messages(Enum):
    SUCCESSFUL_LOGIN = "Successfully Logged In."
    LOGIN_FAILED = "Login Failed."

    SUCCESSFUL_PROJECT_CREATE = "Successfully Created Project."
    FAILED_PROJECT_CREATE = "Failed Project Creation"