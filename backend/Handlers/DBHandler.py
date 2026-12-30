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
from Handlers import CryptoHandler
from collections.abc import Callable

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
        logger.warning(f"Failed login attempt. User: '{username}'. Incorrect Password.")
        return None

    status = result[2] # Account closure check
    if status == Settings.closedAccountString:
        logger.warning(f"User with closed account attempted to login. User: '{username}'")
        return None

    return result[0]




def getUserProjects(user_id: str) -> list[dict[str, str]]:

    database.executeQuery("""
    SELECT 
        pr.name, pl.user_id
    FROM public.project_members AS pm
    JOIN public.projects as pr
        ON pm.project_id = pr.id
    JOIN public.project_leaders AS pl
        ON pl.project_id = pr.id
    WHERE pm.user_id = %s
    """, (user_id,))


    result = database.fetchall()

    return [{"project_name": item[0], "owner_id": item[1]} for item in result]




def getUserRoles(user_id: str) -> list[str]:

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



    

                
def createProject(project_name: str, user_id: str, encryption_key: str) -> bool:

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


    private_key, public_key = CryptoHandler.generate_key_pair()
    exported_key = CryptoHandler.export_EC_key(private_key, encryption_key.encode())

    database.cur.execute("""
    INSERT INTO public.project_leaders (project_id, user_id, encrypted_private_key, public_key)
    VALUES (%s, %s, %s)
    """, (project_id, user_id, exported_key, public_key))

    database.conn.commit()

    return True










def user_can_access_project(id: str, project_name: str):
    """
    Returns True if user can access project, and False if either the user cannot, or if the project does not exist
    """

    database.executeQuery("""
    SELECT 1
    FROM public.project_members AS pm
    JOIN public.projects AS p 
        ON pm.project_id = p.id
    WHERE pm.user_id = %s AND p.name = %s
    """, (id, project_name))

    can_access: bool = database.fetchone() != None

    return can_access


def get_project_files(project_name: str) -> list[dict[str, str | None]]:

    database.executeQuery("""
    SELECT pf.name, pf.file_hash, pf.signature, pf.signer_id
    FROM public.project_files AS pf
    JOIN public.projects AS p
        ON pf.project_id = p.id
    WHERE p.name = %s
    """, (project_name,))

    result = database.fetchall()

    return [{"name": item[0], "file_hash": item[1], "signature": item[2], "signer_id": item[3]} for item in result]




def retrieve_project_file(project_name: str, file_name: str) -> tuple[bytes, bytes, bytes, str] | None:

    database.executeQuery("""
    SELECT 
        pf.data, 
        pf.file_hash,
        pf.signature, 
        pf.signer_id
    FROM public.project_files AS pf
    JOIN public.projects AS p
        ON pf.project_id = p.id
    WHERE p.name = %s AND pf.name = %s
    """, (project_name, file_name))

    result = database.fetchone()

    if result == None:
        return None

    return result










def get_user_name(id: str) -> str | None:

    database.executeQuery("""
    SELECT username FROM public.users
    WHERE id = %s
    """, (id,))

    result = database.fetchone()
    if result == None:
        return None;
    return result[0]

def get_user_id(username: str) -> str | None:

    database.executeQuery("""
    SELECT id FROM public.users
    WHERE username = %s
    """, (username,))

    result = database.fetchone()
    if result == None:
        return None
    return result[0]



def get_project_name(id: str) -> str | None:

    database.executeQuery("""
    SELECT name FROM public.projects
    WHERE id = %s
    """, (id,))

    result = database.fetchone()
    if result == None:
        return None;
    return result[0]

def get_project_id(name: str) -> str | None:

    database.executeQuery("""
    SELECT id FROM public.projects
    WHERE name = %s
    """, (name,))

    result = database.fetchone()
    if result == None:
        return None
    return result[0]













def sign_project_file(user_id: str, project_id: str, file_name: str, getKey: Callable[[int], str | None]) -> dict[str, str]:

    
    database.executeQuery("""
    SELECT encrypted_private_key, encryption_key_ver FROM public.project_leaders
    WHERE project_id = %s AND user_id = %s
    """, (project_id, user_id))

    result = database.fetchone()
    if result == None:
        return {"error": f"You are not project leader of this project."}

    encrypted_private_key: bytes = result[0]
    private_key_encryption_ver: int = result[1]
    
    private_key_encryption_key: str | None = getKey(private_key_encryption_ver)
    if private_key_encryption_key == None:
        logger.error(f"Invalid encryption key version found for user = '{user_id}' on project '{project_id}'. Found '{private_key_encryption_ver}'")
        return {"error": f"Invalid encryption key version. Found {private_key_encryption_ver}"}

    keys = CryptoHandler.import_EC_key(encrypted_private_key, private_key_encryption_key.encode())
    if keys == None:
        logger.error("Failed to load encryption keys.")
        return {"error": "Failed to load encryption keys"}
    private_key, public_key = keys



    database.executeQuery("""
    SELECT file_hash, data, encryption_key_ver, signature, signer_id 
    FROM public.project_files
    WHERE project_id = %s AND name = %s
    """, (project_id, file_name))

    result = database.fetchone()
    if result == None:
        logger.warning(f"Attempted to access file that doesnt exist. File = '{project_id}'/'{file_name}'")
        return {"error": "File Not Found"}

    stored_file_hash: str = result[0]
    data: bytes = bytes(result[1])
    data_encryption_ver: int = result[2]
    signature: str = result[3]
    signer_id: str = result[4]

    if signature != None and signer_id != None:
        logger.warning(f"Attempted to sign already signed file. File = '{project_id}'/'{file_name}', signer = '{user_id}', signed_by = '{signer_id}'")
        return {"error": f"Project file already signed."}


    data_encryption_key: str | None = getKey(data_encryption_ver)
    if data_encryption_key == None:
        logger.error(f"Invalid encryption key version found for file = '{project_id}'/'{file_name}'. Found '{data_encryption_ver}'")
        return {"error": f"Invalid encryption key version. Found {data_encryption_ver}"}

    unencrypted_data = CryptoHandler.AES_decrypt_data(data_encryption_key, data)
    actual_file_hash = CryptoHandler.generate_integrity_hash(unencrypted_data)

    if actual_file_hash != stored_file_hash:
        logger.critical(f"File integrity check failed, file = '{project_id}'/'{file_name}'. Saved Hash = {stored_file_hash}, Actual Hash = {actual_file_hash}")
        return {"error": "File has been modified by an unauthorised source."}


    new_signature = CryptoHandler.sign_data(private_key, unencrypted_data).hex()


    database.executeQuery("""
    UPDATE public.project_files
    SET signature = %s, signer_id = %s
    WHERE project_id = %s AND name = %s
    """, (new_signature, user_id, project_id, file_name))

    database.conn.commit()


    return {"signature": new_signature, "signer_id": user_id}


    
def unsign_project_file(user_id: str, project_id: str, file_name: str) -> dict[str, str]:

    rows = database.executeQuery("""
    UPDATE public.project_files AS pf
    SET signature = null, signer_id = null

    FROM public.project_leaders AS pl 

    WHERE pf.project_id = pl.project_id
        AND pl.user_id = %s 
        AND pf.name = %s
        AND pf.project_id = %s  

    """, (user_id, file_name, project_id))

    if rows == 0:
        return {"error": "File does not exist or you are not the project leader."}

    database.conn.commit()

    return {"success": "File unsigned."}











def cycleKey(key_ver: int, old_key: str, new_key: str):

    # files

    database.executeQuery("""
    SELECT id, file_hash, data 
    FROM public.project_files
    WHERE encryption_key_ver = %s 
    """, (key_ver,))

    files: list[tuple[str, str, bytes]] = database.fetchall()

    for file in files:
        id = file[0]
        stored_hash = file[1]
        encrypted_data = file[2]

        unencrypted_data =  CryptoHandler.AES_decrypt_data(old_key, encrypted_data)
        actual_hash = CryptoHandler.generate_integrity_hash(unencrypted_data)

        if stored_hash != actual_hash:
            logger.critical(f"Integrity hash for file = '{id}' failed! Expected '{stored_hash}' got '{actual_hash}'")

        reencrypted_data = CryptoHandler.AES_encrypt_data(new_key, unencrypted_data)

        database.executeQuery("""
        UPDATE public.project_files
        SET data = %s
        WHERE id = %s
        """, (reencrypted_data, id))



    # project leader keys

    database.executeQuery("""
    SELECT id, encrypted_private_key FROM public.project_leaders
    WHERE encryption_key_ver = %s
    """, (key_ver,))

    leaders: list[tuple[str, bytes]] = database.fetchall()

    for leader in leaders:
        id = leader[0]
        encrypted_private_key = leader[1]

        keys = CryptoHandler.import_EC_key(encrypted_private_key, old_key.encode())
        if keys is None:
            logger.critical(f"Project Leader id='{id}' encrypted key failed to import")
            continue

        private_key, public_key = keys
        reencrypted_private_key = CryptoHandler.export_EC_key(private_key, new_key.encode())

        database.executeQuery("""
        UPDATE public.project_leaders
        SET encrypted_private_key = %s
        WHERE id = %s
        """, (reencrypted_private_key, id))


    database.conn.commit()











def check_signature(file_name: str, project_id: str, get_key: Callable[[int], str | None]) -> dict[str, Any]:

    database.executeQuery("""
    SELECT 
        pf.data, 
        pf.file_hash, 
        pf.encryption_key_ver, 
        pf.signature, 
        pf.signer_id,
        pl.public_key
    FROM public.project_files AS pf
    JOIN public.project_leaders AS pl
        ON pl.project_id = pf.project_id
    WHERE pf.project_id = %s AND pf.name = %s
    """, (project_id, file_name))

    file: tuple[bytes, str, int, str | None, str | None, bytes] | None = database.fetchone()
    if file == None:
        return {"error": "File not found.", "type": "no-file"}

    encrypted_data: bytes = file[0]
    stored_hash: str = file[1]
    encryption_key_ver: int = file[2]
    signature: str | None = file[3]
    signer_id: str | None = file[4]
    public_key_bytes: bytes = file[5]
    public_key = CryptoHandler.import_EC_publicKey(public_key_bytes)
    if public_key == None:
        logger.error(f"Public key for project = '{project_id}' failed to import.")
        return {"error": "Public key failed to import", "type": "failed-key"}

    if signature == None or signer_id == None:
        return {"error": "File had no signature", "type": "no-sig"}

    encryption_key: str | None = get_key(encryption_key_ver)
    if encryption_key == None:
        logger.error(f"Encryption key version was invalid for file = '{file_name}' in project = '{project_id}'. Version = {encryption_key_ver}")
        return {"error": f"Encryption key version was invalid.", "type": "invalid-key"}
    data: bytes = CryptoHandler.AES_decrypt_data(encryption_key, encrypted_data)

    actual_hash: str = CryptoHandler.generate_integrity_hash(data)
    if actual_hash != stored_hash:
        logger.error(f"Integrity check failed for file = '{file_name}' in project = '{project_id}'")
        return {"error": "Integrity Check Failed.", "type": "integrity-failure"}


    valid: bool = CryptoHandler.check_signature(public_key, data, signature)
    if valid == False:
        logger.error(f"Signature check failed for file = '{file_name}' in project = '{project_id}'")
        return {"error": "Signature Check Failed", "type": "sig-check-fail"}


    return {
        "success": "Signature Check Passed", 
        "signature": signature, 
        "signer_id": signer_id, 
        "public_key_bytes": public_key_bytes
    }
    

    