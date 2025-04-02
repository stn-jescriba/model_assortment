from fastapi import APIRouter, HTTPException
from app.services.model_assortment_service import get_model_assortment

from fastapi import Depends
from app.oauth.oauth import decode_token

from app.schemas.model_assortment import ModelAssortment

summary="Obtener orden de corte"
description="Este endpoint obtiene una orden de corte por su código."

router = APIRouter()

@router.get("/orden/{codigo}", response_model=ModelAssortment, summary=summary, description=description,dependencies=[Depends(decode_token)])
def read_order(codigo: str):
    model = get_model_assortment(codigo)
    if model is None:
        raise HTTPException(status_code=404, detail="orden de corte no encontrada")
    return model