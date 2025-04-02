from jose import jwt
from jose.exceptions import JWTError, ExpiredSignatureError
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated


from passlib.context import CryptContext
from datetime import datetime, timedelta
from fastapi import Depends

from os import getenv

SECRET_KEY = getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable not set")
ALGORITHM = getenv('ALGORITHM','HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(getenv('ACCESS_TOKEN_EXPIRE_MINUTES', 30))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/token")


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password:str, hashed_password:str)->bool:
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    """
    Encripta una contraseña en texto plano utilizando bcrypt.

    Parámetros:
    ----------
    password : str
        La contraseña en texto plano que se desea encriptar.

    Retorna:
    -------
    str
        La contraseña encriptada (hash).
    """
    return pwd_context.hash(password)

def encode_token(payload:dict)->str:
    payload["exp"] = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token = jwt.encode(payload,SECRET_KEY, algorithm=ALGORITHM)
    return token

def decode_token(token:Annotated[str, Depends(oauth2_scheme)])->dict:
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return data
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="El Token ha expirado",
        )
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
            )
