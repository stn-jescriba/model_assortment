from fastapi import APIRouter, HTTPException
from app.services.model_assortment_service import get_model_assortment

from app.schemas.model_assortment import ModelAssortment

router = APIRouter()

@router.get("/orden/{codigo}", response_model=ModelAssortment)
def read_order(codigo: str):
    model = get_model_assortment(codigo)
    if model is None:
        raise HTTPException(status_code=404, detail="orden de corte no encontrada")
    return model
