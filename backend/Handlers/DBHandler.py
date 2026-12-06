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



    def select(self, query: str, args: tuple[Any, ...]):
        """
        Selects a single row of data with the given query, requires 'entry_hash' to be last in SELECT.
        """
        result = database.executeQuery(query, args)
    
        if result == -1:
            return None
    
        data = database.fetchone()
        if data == None:
            return None
    
        storedHash = data[-1]
        actualHash = database.generateHash(data[:-1])
    
        if storedHash != actualHash:
            print(f">>>ERROR: DATABASE WAS MODIFIED BY AN UNAUTHORISED USER<<<")
            raise Exception(f"Database was modified in some unauthorised way, noticed on query: '{query}' with args: '{args}'")

        return data[:-1]


database: Database = Database()







def login(username: str, passwordHash: str) -> bool:

    result = database.select("""
    SELECT id, username, password_hash, status, entry_hash FROM public.users
    WHERE username = %s
    """, (username,))

    if result == None:
        return False

    savedHash = result[2]
    actualHash = HashHandler.generateHash(passwordHash)

    if savedHash != actualHash:
        return False

    status = result[3] # Account closure check
    if status == Settings.closedAccountString:
        return False

    return True

    