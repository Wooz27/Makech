from dotenv import load_dotenv
import os
from utils.password_utils import verify_password


load_dotenv()


def login(password: str) -> bool:
    password_hash = os.getenv("ADMIN_PASSWORD_HASH")
    
    if password_hash is None:
        raise ValueError("La variable de entorno 'ADMIN_PASSWORD_HASH' no está definida.")
    
    if verify_password(password, password_hash):
        return True
    else:
        return False
    