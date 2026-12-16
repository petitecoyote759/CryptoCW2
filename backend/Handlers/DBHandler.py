from pathlib import Path
from configparser import ConfigParser
import psycopg2, os, base64
from psycopg2.extensions import connection, cursor
from typing import Any
from . import HashHandler
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import hashlib, hmac
import json
import Settings






class Database:
    def __init__(self):

        try:
            config = self.loadConfig()
            self.conn: connection = psycopg2.connect(**config)
            self.cur: cursor = self.conn.cursor()
            self.conn.rollback()
        except Exception as e:
            print(f"Something went wrong with setup. Error : '{e}'")
            exit()


        self.cur.execute("""
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name = 'projects'
        );
        """)

        tableExists = self.cur.fetchone()
        if tableExists == None:
            print("Something has gone really wrong, fetch is none.")
            exit()

        if tableExists[0] == False:
            print("Tables dont exist, setting up...")
            self.createDB()
        else:
            print("Tables exist, skipping setup")

    def createDB(self):

        with open (Path(__file__).parent.parent / "config" / "dbSetup.txt") as file:
            commands = file.read()

        self.cur.execute(commands)
        self.conn.commit()



        
    def loadConfig(self):
        filename = Path("config") / "database.ini"
        section = "postgresql"

        parser = ConfigParser()
        fullPath = Path(__file__).parent.parent / filename
        if Path(fullPath).exists() == False:
            raise Exception(f"No config file found at '{fullPath}'")

        parser.read(fullPath)

        config = {}
        if parser.has_section(section):
            params = parser.items(section)
            for param in params:
                config[param[0]] = param[1]
        else:
            raise Exception(f"Section '{section}' not found in config file")

        return config




    def executeQuery(self, query: str, values: tuple[Any, ...] = ()) -> int:

        try:
            self.cur.execute(query, values)
        except Exception as e:
            print(f"Error raised in query: '{query}', \nException:'{e}'")
            return -1

        return self.cur.rowcount

    def fetchone(self) -> tuple[Any, ...] | None:
        return self.cur.fetchone()
    
    def fetchall(self) -> list[tuple[Any, ...]] | None:
        return self.cur.fetchall()





    def generateHash(self, data: tuple[Any, ...]):
        """
        Requires exclusion of the original 'entry_hash', can be done via data[:-1] if the hash is the final item in the 'SELECT'.
        """
        message = json.dumps( # Makes the output consistent
            data, 
            sort_keys=True,
            separators=(",", ":"),
            default=str
            ).encode()

        return hmac.new(
            "asdawdawd".encode(),
            message,
            hashlib.sha256
        ).hexdigest()



    def select(self, query: str, args: tuple[Any, ...]) -> None | list[tuple[Any, ...]]:
        """
        Selects a single row of data with the given query, requires 'entry_hash' to be last in SELECT.
        """
        result = database.executeQuery(query, args)
    
        if result == -1:
            return None
    
        data = database.fetchall()
        if data == None:
            return None
        
        for row in data:
            storedHash = row[-1]
            actualHash = database.generateHash(row[:-1])
        
            if storedHash != actualHash:
                print(f">>>ERROR: DATABASE WAS MODIFIED BY AN UNAUTHORISED USER<<<")
                print(f"EXCPECTED: '{storedHash}'")
                print(f"GOT: '{actualHash}'")
                raise Exception(f"Database was modified in some unauthorised way, noticed on query: '{query}' with args: '{args}' in row '{row}'")

        return data


database: Database = Database()















def login(username: str, passwordHash: str) -> bool:

    result = database.select("""
    SELECT username, password_hash, status, entry_hash FROM public.users
    WHERE username = %s
    """, (username,))

    if result == None or len(result) != 1:
        return False

    data = result[0]

    savedHash = data[1]
    actualHash = HashHandler.generateHash(passwordHash)

    if savedHash != actualHash:
        return False

    status = data[2] # Account closure check
    if status == Settings.closedAccountString:
        return False

    return True




def getUserProjects(username: str) -> list[str] | None:

    result = database.select("""
    SELECT project_id, username, role, entry_hash FROM public.project_members
    WHERE username = %s
    """, (username,))

    if result == None:
        return None

    projects = result
    projectIds = [project[0] for project in projects]

    result = database.select("""
    SELECT id, name, entry_hash FROM public.projects
    WHERE id = Any(%s)
    """, (projectIds,))

    if result == None:
        return None

    return [item[1] for item in result]


<<<<<<< HEAD


def getUserRoles(username: str):

    result = database.select("""
    SELECT username, role, entry_hash FROM public.roles
    WHERE username = %s
    """, (username,))
=======
    




def listProjectFiles(project: str) -> list[list[str]] | None:

    result = database.select("""
    SELECT id, project_id, name, parent_id, entry_hash FROM public.project_folders
    WHERE project_id = %s
    """, (project,))
>>>>>>> 47991cb2e0fd64f4b27ba1094c0d251c389e3e5c

    if result == None:
        return None

<<<<<<< HEAD
    return [item[1] for item in result]
=======
    folders = result
    
    layers: list[list[str]] = []

    currentLayer: int = -1

    while len(folders) > 0:
        currentLayer += 1
        layers.append([])

        foldersToRemove = []
        for folder in folders:

            if currentLayer == 0 and folder[3] == None or \
                folder[3] in layers[currentLayer - 1]:

                layers[currentLayer].append(folder)
                foldersToRemove.append(folder)

        for folder in foldersToRemove:
            folders.remove(folder)

    layers.append([]) # Add the layer for the folders in the layer above
>>>>>>> 47991cb2e0fd64f4b27ba1094c0d251c389e3e5c




<<<<<<< HEAD
def createProject(name: str, owner: str):

    # if they are a leader
    # if exists already, return no
    # create


    database.executeQuery("""

    """)
    pass
=======
    result = database.select("""
    SELECT id, project_id, folder_id, name, file_hash, signature, signer_id, entry_hash FROM public.project_files
    WHERE project_id = %s
    """, (project,))

    if result == None:
        return None
    
    files = result

    for file in files:
        parentFolder = file[3]
        for i in range(len(layers)):
            layer = layers[i]
            if parentFolder in layer:
                layers[i + 1].append(file)
                break

    return layers


    

                
>>>>>>> 47991cb2e0fd64f4b27ba1094c0d251c389e3e5c
