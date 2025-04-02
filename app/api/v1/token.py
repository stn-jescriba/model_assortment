
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from app.oauth.oauth import encode_token, verify_password
from app.services.users_service import get_user
from app.schemas.token import Token

summary = "Generar Token de acceso"
description = "Este endpoint genera un token JWT para autenticación."

router = APIRouter()

@router.post("/token", tags=["Auth"], response_model=Token,summary=summary,description=description)
def login(form_data:Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = get_user(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas",
        )
    new_token = encode_token({"email": user["email"]})
    return {"access_token": new_token, "token_type": "bearer"}
