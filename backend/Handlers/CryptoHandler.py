from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ec import EllipticCurvePrivateKey, EllipticCurvePublicKey
from cryptography.hazmat.primitives import hashes, serialization
import hashlib


def generate_AES_key() -> str:
    return Fernet.generate_key().decode()

def AES_encrypt_data(key: str, data: bytes) -> bytes:

    cipher: Fernet = Fernet(key.encode())
    encrypted_data = cipher.encrypt(data)
    return encrypted_data

def AES_decrypt_data(key: str, encrypted_data: bytes) -> bytes:

    cipher: Fernet = Fernet(key.encode())
    data = cipher.decrypt(encrypted_data)
    return data




def generate_key_pair():

    private_key = ec.generate_private_key(ec.SECP256K1())
    public_key = private_key.public_key()

    return private_key, public_key


def sign_data(private_key: EllipticCurvePrivateKey, data) -> bytes:

    return private_key.sign(data, ec.ECDSA(hashes.SHA256()))

def check_signature(public_key: EllipticCurvePublicKey, data, signature) -> bool:
    try:
        public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
        return True
    except:
        return False


def export_EC_key(private_key: EllipticCurvePrivateKey, encryption_key: bytes) -> bytes:
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(encryption_key)
    )

def import_EC_key(encrypted_key: bytes, encryption_key: bytes) -> tuple[EllipticCurvePrivateKey, EllipticCurvePublicKey] | None:
    private_key = serialization.load_pem_private_key(
        encrypted_key,
        password=encryption_key
    )
    if not isinstance(private_key, EllipticCurvePrivateKey):
        return None
    
    public_key = private_key.public_key()
    return private_key, public_key

def import_EC_publicKey(key_bytes: bytes) -> EllipticCurvePublicKey | None:

    public_key = serialization.load_pem_public_key(key_bytes)

    if not isinstance(public_key, EllipticCurvePublicKey):
        return None

    return public_key




def generate_integrity_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()