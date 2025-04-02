from app.db.storage import Storage
from fastapi import HTTPException

def get_user(username:str)->dict:
    try:    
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
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Error al obtener el usuario {str(e)}')