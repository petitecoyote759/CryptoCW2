





def loginResearcher(username: str, password: str) -> dict[str, str]:
    return {
        "success!": "You are logged in",
        "type": "researcher",
        "name": username,
        }