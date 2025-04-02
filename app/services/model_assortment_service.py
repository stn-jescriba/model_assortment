from fastapi import HTTPException
from app.db.storage import Storage
from app.schemas.model_assortment import ModelAssortment
from dotenv import load_dotenv
import os

load_dotenv()

SQLSERVER_CONNECTION_STRING = os.getenv('SQLSERVER_CONNECTION_STRING')

if not SQLSERVER_CONNECTION_STRING:
    raise ValueError("SQLSERVER_CONNECTION_STRING variable de entorno no asigada")

def get_model_assortment(codigo: str)->ModelAssortment:
    try:    
        db = Storage('sqlserver',SQLSERVER_CONNECTION_STRING)
        db.connect()
        rs= db.execute_sp('co_muestra_datos_assortment_tendido',{'co_codordpro':f'{codigo}','Num_Tendido':'001','opcion':'1'})
        db.disconnect()

        if len(rs[0])==0:
            return None

        model = ModelAssortment(
            orden_corte=rs[0]['Orden_Corte'],
            po=rs[0]['PO'],
            op=rs[0]['OP'],
            cliente=rs[0]['Cliente'],
            estilo_cliente=rs[0]['Estilo_Cliente'],
            estilo_version=rs[0]['Estilo_Version'],
            combo=rs[0]['Combo'],
            partida=rs[0]['Partida'],
            ruta_molde=rs[0]['Ruta_Molde']
        )

        return model
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Error no controlado {str(e)}')
    