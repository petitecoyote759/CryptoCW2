import App
import os, base64
from Handlers import DBHandler



def cycleKeys():

    # make new key
    # unencrypt and reencrypt everything
    # cycle keys
    # save .env

    App.currentEncryptionKey = (App.currentEncryptionKey + 1) % 3 # new key
    print(f"Cycling to key {App.currentEncryptionKey}")
    oldkey = App.encryptionKeys[App.currentEncryptionKey]
    newKey = base64.b64encode(os.urandom(32)).decode('utf-8') 


    # find all files and thigns that use App.currentEncryptionKey to encrypt, (like all 1s or whatever)
    DBHandler.cycleKey(App.currentEncryptionKey, oldkey, newKey)



    App.encryptionKeys[App.currentEncryptionKey] = newKey

    App.parser["Keys"]["current_encryption_key"] = str(App.currentEncryptionKey)
    App.saveEnv()



