from pydantic import BaseModel

class ModelAssortment(BaseModel):
    orden_corte: str
    po: str
    op: str
    cliente: str
    estilo_cliente: str
    estilo_version: str
    combo: str
    partida:str
    ruta_molde: str