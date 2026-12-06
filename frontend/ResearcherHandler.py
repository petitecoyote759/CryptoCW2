import APIHandler
from typing import Any
import os
import pathlib



CYAN = "\033[36m"
GREEN = "\033[32m"
WHITE = "\033[37m"
END_COLOUR = "\033[0m"






def quickLogin(_ = ""):
    APIHandler.loginResearcher("username", "pass123")


def getPrettyListString(data: list[Any]) -> str:
    return '    '.join([f"'{item}'" for item in data])


currentPath = ""
currentProject = ""
def setProject(command: str):
    global currentProject
    project = command.split(' ')[1:][0]
    projects = APIHandler.getResearcherProjects()
    if project not in projects:
        return f"Project '{project}' not found."
    currentProject = project;


def getProjects(_): 
    return getPrettyListString(APIHandler.getResearcherProjects())


def getHelpString(_):
    output: str = ""

    currentCommand: None | function = None
    for key in commands:
        if currentCommand != commands[key]:
            currentCommand = commands[key]
            output += f"\n[{currentCommand.__name__}]\n"
        output += f"{key}\n"

    return output



def uploadFile(command: str):
    path = '\\ '.join(command.split(' ')[1:])
    if pathlib.Path(path).exists() == False:
        return "Invalid Path."

    return APIHandler.uploadProjectFile(currentProject, path)

def downloadFile(command: str):
    path = '\\ '.join(command.split(' ')[1:])
    path = str(pathlib.Path(currentPath) / path)

    return APIHandler.downloadFile(currentProject, path)






def changeDirectory(command: str):
    global currentPath
    targetPath = ' '.join(command.split(' ')[1:])
    targetPath = os.path.normpath(os.path.join(currentPath, targetPath))

    if targetPath == ".":
        currentPath = ""
        return

    contents = APIHandler.listProjectDirectory(currentProject, "", True)

    entry = next(
        (item for item in contents if os.path.normpath(item[0]) == targetPath),
        None
    )

    if entry is None:
        print("Directory does not exist.")
        return
    if entry[1] != "directory":
        print("Target is a file, not a directory.")
        return

    currentPath = targetPath


def listDirectory(command: str):
    recursive = False
    params = (' '.join(command.split(' ')[1:])).strip().lower()
    if params == "-r":
        recursive = True
    result = APIHandler.listProjectDirectory(currentProject, currentPath, recursive)
    if result == None:
        return
    return getPrettyDirectoryString(result)

def getPrettyDirectoryString(content: list[tuple[str, str]]):
    # Uses ANSI escape codes for colours
    
    return '    '.join(
        #  ANSI  # V Cyan if directory, if file white V      name   closing info
        [f"\033[{"36" if item[1] == "directory" else "37"}m{item[0]}\033[0m" for item in content])






def checkSig(command: str):
    targetPath = ' '.join(command.split(' ')[1:])
    targetPath = os.path.normpath(os.path.join(currentPath, targetPath))
    APIHandler.requestSigCheck(currentProject, targetPath)

def requestSig(command: str):
    targetPath = ' '.join(command.split(' ')[1:])
    targetPath = os.path.normpath(os.path.join(currentPath, targetPath))

def requestAccess(command: str):
    targetProject = ' '.join(command.split(' ')[1:])
    targetPath = os.path.normpath(os.path.join(currentPath, targetPath))





commands = {
    "help": getHelpString,


    "login": quickLogin,



    "show": getProjects, 
    "projects": getProjects,

    "select": setProject,
    "set": setProject,
    "use": setProject,

    "upload": uploadFile,
    "up": uploadFile,

    "cd": changeDirectory,

    "ls": listDirectory,

    "download": downloadFile,
    "down": downloadFile,
}


def HandleInput():

    while True:
        command: str = input(f"{CYAN}{currentProject}{WHITE}|{GREEN}{currentPath}{END_COLOUR}> ")
        keyword = command.split(' ')[0]
        if currentProject == "":
            if keyword not in {"select", "set", "use", "show", "projects", "help", "login"}:
                print("Select a project (help for more info)")
                continue
        if keyword in commands:
            result = commands[keyword](command)
            if result != None:
                print(result)
        else:
            print("Command not recognised.")

        





if __name__ == '__main__':
    quickLogin()
    HandleInput()