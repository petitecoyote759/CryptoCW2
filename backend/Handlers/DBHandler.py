from pathlib import Path
from configparser import ConfigParser
import psycopg2
from psycopg2.extensions import connection, cursor


def loadConfig():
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



class Database:
    def __init__(self):

        try:
            config = loadConfig()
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





database: Database = Database()







def loginResearcher(username: str, password: str) -> dict[str, str]:
    return {
        "success!": "You are logged in",
        "type": "researcher",
        "name": username,
        }