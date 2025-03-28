from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.oauth.auth import create_access_token, verify_password, get_password_hash
from datetime import timedelta

router = APIRouter()

# Simulación de base de datos de usuarios
fake_users_db = {
    "user@example.com": {
        "username": "user@example.com",
        "full_name": "Example User",
        "hashed_password": get_password_hash("password123"),
    }
}

@router.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(data={"sub": user["username"]}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}