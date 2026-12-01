import APIHandler
from typing import Any



def quickLogin():
    APIHandler.loginResearcher("username", "pass123")


def getPrettyListString(data: list[Any]) -> str:
    return '    '.join([f"'{item}'" for item in data])



currentProject = ""
def setProject(command: str):
    global currentProject
    project = command.split(' ')[1:][0]
    projects = APIHandler.getResearcherProjects()
    if project not in projects:
        return f"Project '{project}' not found."
    currentProject = project;


getProjects = lambda i : getPrettyListString(APIHandler.getResearcherProjects())



commands = {
    "login": quickLogin,



    "show": getProjects, 
    "projects": getProjects,

    "select": setProject,
    "set": setProject,
    "use": setProject,
}


def HandleInput():

    while True:
        command: str = input(f"{currentProject}> ")
        keyword = command.split(' ')[0]
        if keyword in commands:
            result = commands[keyword](command)
            if result != None:
                print(result)
        else:
            print("Command not recognised.")

        





if __name__ == '__main__':
    quickLogin()
    HandleInput()