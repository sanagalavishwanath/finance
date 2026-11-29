from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import os
from datetime import datetime, timedelta, timezone

import jwt
from importlib import import_module

try:
    import_module("dotenv").load_dotenv()
except ModuleNotFoundError:
    pass
_hasher=PasswordHasher()

def hash_password(password:str)->str:
    return _hasher.hash(password)

def verify_password(stored_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(stored_hash, password)
    except VerifyMismatchError:
        return False


def _secret()->str:
    secret=os.getenv("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET is not set")
    return secret

def create_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, _secret(), algorithm="HS256")


def read_token(token: str) -> int | None:
    try:
        data = jwt.decode(token, _secret(), algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None
    return int(data["sub"])
