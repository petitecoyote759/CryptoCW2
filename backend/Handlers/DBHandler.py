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
from uuid import UUID
import logging

logger = logging.getLogger(__name__)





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
    
    def fetchall(self) -> list[tuple[Any, ...]]:
        return self.cur.fetchall()


database: Database = Database()















def loginUser(username: str, password: str) -> None | str:

    database.executeQuery("""
    SELECT id, password_hash, status FROM public.users
    WHERE username = %s
    """, (username,))

    result = database.fetchone()

    if result == None:
        logger.warning(f"Login attempt made to non-existant account: {username}")
        return None

    savedHash = result[1]
    
    if HashHandler.verifyHash(password, savedHash) == False:
        logger.warning(f"Failed login attempt. User: '{username}'")
        return None

    status = result[2] # Account closure check
    if status == Settings.closedAccountString:
        logger.warning(f"User with closed account attempted to login. User: '{username}'")
        return None

    return result[0]




def getUserProjects(user_id: str) -> list[str]:

    database.executeQuery("""
    SELECT 
        pr.name
    FROM public.project_members AS pm
    WHERE pm.user_id = %s
    JOIN public.projects as pr
        ON pm.project_id = pr.id
    """, (user_id,))


    result = database.fetchall()

    return [item[0] for item in result]




def getUserRoles(user_id: str) -> list[str] | None:

    database.executeQuery("""
    SELECT user_id, role FROM public.roles
    WHERE user_id = %s
    """, (user_id,))

    result = database.fetchall()

    return [item[1] for item in result]
    




def listProjectFiles(project_id: str) -> list[tuple[str, str, str, str]]:

    database.executeQuery("""
    SELECT name, file_hash, signature, signer_id
    WHERE project_id = %s
    """, (project_id,))

    result = database.fetchall() 

    return [(file[0], file[1], file[2], file[3]) for file in result]



    

                
def createProject(project_name: str, user_id: str) -> bool:

    database.executeQuery("""
    SELECT * FROM public.projects 
    WHERE name = %s
    """, (project_name,))

    result = database.fetchone()
    if result != None:
        return False


    
    database.cur.execute("""
    INSERT INTO public.projects (name)
    VALUES (%s)
    RETURNING id
    """, (project_name))

    result = database.fetchone()
    if result == None:
        logger.error(f"Failed to create project for unknown reason. Name: '{project_name}'")
        return False

    project_id = result[0]



    database.cur.execute("""
    INSERT INTO public.project_leaders (project_id, user_id, encrypted_public_key, encrypted_private_key)
    """, (project_id, user_id, ))

    database.conn.commit()

    return True