from fastapi import APIRouter, Depends, HTTPException
from app.services.model_assortment_service import get_model_assortment
from app.schemas.model_assortment import ModelAssortment
from app.oauth.auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)
    return payload.get("sub")

@router.get("/orden/{codigo}", response_model=ModelAssortment)
def read_order(codigo: str, current_user: str = Depends(get_current_user)):
    model = get_model_assortment(codigo)
    if model is None:
        raise HTTPException(status_code=404, detail="orden de corte no encontrada")
    return model
