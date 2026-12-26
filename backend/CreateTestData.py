from Handlers import DBHandler, CryptoHandler
from Handlers.DBHandler import database
import App
from cryptography.hazmat.primitives import serialization




database.executeQuery("""
-- username = 'username', password = 'pass123'
INSERT INTO public.users (username, password_hash, status)
VALUES (
    'username', 
    '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
    'default'
    )
RETURNING id;
""")
ultimate_user_id = database.fetchone()[0]

database.executeQuery("""

INSERT INTO public.users (username, password_hash, status)
VALUES ('researcher', 
    '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
    'default')
RETURNING id;
""")
researcher_user_id = database.fetchone()[0]

database.executeQuery("""
INSERT INTO public.users (username, password_hash, status)
VALUES ('project_leader', 
    '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
    'default')
RETURNING id;
""")
project_leader_user_id = database.fetchone()[0]

database.executeQuery("""
INSERT INTO public.users (username, password_hash, status)
VALUES ('admin', 
    '$argon2id$v=19$m=65536,t=3,p=4$x5uZ1auObg81kAWCTuI3UA$hl3ilK/q7/JQ4pebT3xYd9WSvpFYqtpSp70c7lGDCJk',
    'default')
RETURNING id;
""")
admin_user_id = database.fetchone()[0]




database.executeQuery("""
INSERT INTO public.roles (user_id, role)
VALUES 
    (%s, 'admin'),
    (%s, 'project_leader'),
    (%s, 'researcher'),

    (%s, 'admin'),
    (%s, 'project_leader'),
    (%s, 'researcher');
""", (ultimate_user_id, ultimate_user_id, ultimate_user_id, admin_user_id, project_leader_user_id, researcher_user_id))





database.executeQuery("""
INSERT INTO public.projects (name)
VALUES ('Test Project')
RETURNING id
""")
testing_project_id = database.fetchone()[0]



encryption_key = App.getKey(0)
if encryption_key == None:
    print("Encryption Key was None")
    exit()

testing_private_key, testing_public_key = CryptoHandler.generate_key_pair()
exported_testing_private_key = CryptoHandler.export_EC_key(testing_private_key, encryption_key.encode())
exported_testing_public_key = testing_public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
) # 'serialization.load_pem_public_key' to get it back
database.executeQuery("""
INSERT INTO public.project_leaders (project_id, user_id, encrypted_private_key, public_key, encryption_key_ver)
VALUES (%s, %s, %s, %s, %s)
""", (testing_project_id, project_leader_user_id, exported_testing_private_key, exported_testing_public_key, 0))




database.executeQuery("""
INSERT INTO public.projects (name)
VALUES ('Ultimate Project')
RETURNING id
""")
ultimate_project_id = database.fetchone()[0]

ultimate_private_key, ultimate_public_key = CryptoHandler.generate_key_pair()
exported_ultimate_private_key = CryptoHandler.export_EC_key(ultimate_private_key, encryption_key.encode())
exported_ultimate_public_key = ultimate_public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
) # 'serialization.load_pem_public_key' to get it back
database.executeQuery("""
INSERT INTO public.project_leaders (project_id, user_id, encrypted_private_key, public_key, encryption_key_ver)
VALUES (%s, %s, %s, %s, %s)
""", (ultimate_project_id, ultimate_user_id, exported_ultimate_private_key, exported_ultimate_public_key, 0))



database.conn.commit()




database.executeQuery("""
INSERT INTO public.project_members (user_id, project_id, access_level)
VALUES 
    (%s, %s, ''),
    (%s, %s, ''),
    (%s, %s, ''),
    (%s, %s, '')
""", (project_leader_user_id, testing_project_id,
      researcher_user_id, testing_project_id,
      ultimate_user_id, testing_project_id,
      ultimate_user_id, ultimate_project_id))



with open("requirements.txt", "rb") as file:
    data = file.read()
    hash = CryptoHandler.generate_integrity_hash(data)
    encrypted_data = CryptoHandler.AES_encrypt_data(encryption_key, data)
database.executeQuery("""
INSERT INTO public.project_files (project_id, name, file_hash, data, encryption_key_ver)
VALUES 
    (%s, %s, %s, %s, 0),
    (%s, %s, %s, %s, 0),
    (%s, %s, %s, %s, 0)
""", (testing_project_id, 'requirements.txt', hash, encrypted_data,
      testing_project_id, 'alt_requirements.txt', hash, encrypted_data,
      ultimate_project_id, 'ultimate_requirements', hash, encrypted_data))


database.conn.commit()