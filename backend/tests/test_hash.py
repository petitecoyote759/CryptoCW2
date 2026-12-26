
from Handlers import HashHandler

test_string: str = "Here is a testing string!" 

def test_valid_hash():

    saved_hash = HashHandler.generateHash(test_string)
    assert HashHandler.verifyHash(test_string, saved_hash) == True


def test_different_password():

    saved_hash = HashHandler.generateHash(test_string)
    assert HashHandler.verifyHash("Some other string", saved_hash) == False

def test_modified_hash():

    saved_hash = HashHandler.generateHash(test_string)
    saved_hash = "abcde" + saved_hash[5:]

    assert HashHandler.verifyHash(test_string, saved_hash) == False