from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.model_assortment import router as router_assortment

from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Annotated
from fastapi import Depends
from jose import jwt
from jose.exceptions import JWTError, ExpiredSignatureError
from fastapi import HTTPException

from app.db.storage import Storage
from passlib.context import CryptContext
from datetime import datetime, timedelta
from os import getenv

SECRET_KEY = getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable not set")
ALGORITHM = getenv('ALGORITHM','HS256')
ACCESS_TOKEN_EXPIRE_MINUTES = int(getenv('ACCESS_TOKEN_EXPIRE_MINUTES', 30))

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

app = FastAPI()
app.title = "API de Assortment"
app.description = "API para obtener información de un Assortment"
app.version = "1.0.0"

origins=[
    "http://localhost:5500",
    "https://60786g2m-5500.brs.devtunnels.ms"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Home"])
def read_root():
    return {"Hello": "World"}


def get_user(username:str)->dict:    
    db = Storage('sqlserver',config_file='../config/devconfig.ini')
    db.connect()
    rs= db.read("users_apis",{'email':username})
    db.disconnect()

    if rs:
        return {
          "email": rs[0]['email'],
          "hashed_password": rs[0]['hashed_password']            
        }
    return None

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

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

@app.post("/token", tags=["Auth"], summary="Generar Token de acceso",description="Este endpoint genera un token JWT para autenticación.")
def login(form_data:Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = get_user(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=400,
            detail="Credenciales incorrectas",
        )
    token = encode_token({"username": user["email"]})
    return {"access_token": token, "token_type": "bearer"}


app.include_router(router_assortment, prefix="/api/v1", tags=["Assortment"], dependencies=[Depends(decode_token)])