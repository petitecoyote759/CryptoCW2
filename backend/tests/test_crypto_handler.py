
import base64
import hashlib

import pytest

from cryptography.fernet import InvalidToken
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa

from Handlers import CryptoHandler



@pytest.fixture
def aes_key():
    return CryptoHandler.generate_AES_key()


@pytest.fixture
def key_pair():
    return CryptoHandler.generate_key_pair()


@pytest.fixture
def private_key(key_pair):
    return key_pair[0]


@pytest.fixture
def public_key(key_pair):
    return key_pair[1]



@pytest.fixture
def sample_data():
    return b"Some Confidential And Sensitive Document"


@pytest.fixture
def private_key_password():
    return b"5WtX2fE/eC+w4srmzMXsFRctfPh2Pc3bF46YRayHUWQ="










def test_generated_aes_key_is_valid():

    key = CryptoHandler.generate_AES_key()

    assert isinstance(key, str)

    decoded_key = base64.urlsafe_b64decode(key)

    assert len(decoded_key) == 32



def test_generated_aes_keys_are_different():

    key1 = CryptoHandler.generate_AES_key()
    key2 = CryptoHandler.generate_AES_key()

    assert key1 != key2


def test_aes_encryption_decryption(aes_key, sample_data):

    encrypted = CryptoHandler.AES_encrypt_data(aes_key, sample_data)

    decrypted = CryptoHandler.AES_decrypt_data(aes_key, encrypted)

    assert decrypted == sample_data



def test_aes_differs_from_plaintext(aes_key, sample_data):

    encrypted = CryptoHandler.AES_encrypt_data(aes_key, sample_data)

    assert encrypted != sample_data
    assert sample_data not in encrypted



def test_aes_wrong_key_fails(aes_key, sample_data):

    encrypted = CryptoHandler.AES_encrypt_data(aes_key, sample_data)

    wrong_key = CryptoHandler.generate_AES_key()

    assert wrong_key != aes_key

    with pytest.raises(
        InvalidToken): 
        CryptoHandler.AES_decrypt_data(wrong_key, encrypted)


def test_aes_tampered_ciphertext_is_rejected(aes_key, sample_data):

    encrypted = CryptoHandler.AES_encrypt_data(aes_key, sample_data)

    raw_data = bytearray(base64.urlsafe_b64decode(encrypted))

    raw_data[30] ^= 0x01

    tampered_encrypted = base64.urlsafe_b64encode(raw_data)

    with pytest.raises(InvalidToken):
        CryptoHandler.AES_decrypt_data(
            aes_key,
            tampered_encrypted
        )



def test_aes_encrypt_same_different_outputs(aes_key, sample_data):

    encrypted1 = CryptoHandler.AES_encrypt_data(aes_key, sample_data)
    encrypted2 = CryptoHandler.AES_encrypt_data(aes_key, sample_data)

    assert encrypted1 != encrypted2

    assert CryptoHandler.AES_decrypt_data(aes_key, encrypted1) == sample_data
    assert CryptoHandler.AES_decrypt_data(aes_key, encrypted2) == sample_data








