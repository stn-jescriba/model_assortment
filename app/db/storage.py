import pyodbc
import mysql.connector
from typing import List, Tuple, Dict, Any, Optional

class Storage:
    """
    Clase para manejar operaciones de base de datos para diferentes DBMS (SQL Server, MySQL).
    """

    def __init__(self, db_type: str, connection_string: Optional[str] = None):
        """
        Inicializa la clase Storage con el tipo de base de datos y la cadena de conexión.

        Parámetros:
        ----------
        db_type : str
            El tipo de base de datos (por ejemplo, 'sqlserver', 'mysql').
        connection_string : str, opcional
            La cadena de conexión a la base de datos.
        """
        self.db_type = db_type
        self.connection_string = connection_string
        self.conn = None
        self.cursor = None

        if not self.connection_string:
            raise ValueError("Se requiere una cadena de conexión para inicializar Storage")

    def connect(self) -> None:
        """
        Establece una conexión con la base de datos basada en el tipo de base de datos especificado.
        """
        try:
            if self.db_type == 'sqlserver':
                self.conn = pyodbc.connect(self.connection_string)
            elif self.db_type == 'mysql':
                connection_params = dict(
                    param.split("=") for param in self.connection_string.split(";") if "=" in param
                )
                self.conn = mysql.connector.connect(
                    host=connection_params.get("host"),
                    database=connection_params.get("database"),
                    user=connection_params.get("user"),
                    password=connection_params.get("password")
                )
            else:
                raise ValueError("Tipo de base de datos no soportado")
            self.cursor = self.conn.cursor()
        except Exception as e:
            raise Exception(f"Error al conectar con la base de datos: {str(e)}")

    def disconnect(self) -> None:
        """
        Cierra la conexión con la base de datos.
        """
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def read(self, table : str, filters : Optional[Dict[str, Any]]=None) -> List[Dict[str, Any]]:
        """
        Lee datos de la tabla especificada con filtros opcionales.

        Parámetros:
        ----------
        table : str
            El nombre de la tabla de la que se leerán los datos.
        filters : dict, opcional
            Un diccionario de pares columna-valor para filtrar los datos (por defecto es None).

        Retorna:
        -------
        list
            Una lista de tuplas que contienen las filas que coinciden con la consulta.
        """
        try:
            if self.db_type == 'sqlserver':
                mask="?"
            else:
                mask="%s"

            query = f"SELECT * FROM {table}"
            if filters:
                query += " WHERE " + " AND ".join([f"{k} = {mask}" for k in filters.keys()])
                self.cursor.execute(query, tuple(filters.values()))
            else:
                self.cursor.execute(query)
            columns = [col[0] for col in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            raise Exception(f"Error al leer datos de la tabla {table}: {str(e)}")
        
    def delete(self, table : str, filters: Optional[Dict[str, Any]]=None) -> None:
        """
        Elimina datos de la tabla especificada con filtros opcionales.

        Parámetros:
        ----------
        table : str
            El nombre de la tabla de la que se eliminarán los datos.
        filters : dict, opcional
            Un diccionario de pares columna-valor para filtrar los datos a eliminar (por defecto es None).
        """
        try:
            query = f"DELETE FROM {table}"
            if filters:
                query += " WHERE " + " AND ".join([f"{k} = %s" for k in filters.keys()])
                self.cursor.execute(query, tuple(filters.values()))
            else:
                self.cursor.execute(query)
            self.conn.commit()
        except Exception as e:
            raise Exception(f"Error al eliminar datos de la tabla {table}: {str(e)}")

    def insert(self, table : str, data : Dict[str, Any]) -> None:
        """
        Inserta datos en la tabla especificada.

        Parámetros:
        ----------
        table : str
            El nombre de la tabla en la que se insertarán los datos.
        data : dict
            Un diccionario de pares columna-valor que se insertarán.
        """
        try:
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["%s"] * len(data))
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            self.cursor.execute(query, tuple(data.values()))
            self.conn.commit()
        except Exception as e:
            raise Exception(f"Error al insertar datos en la tabla {table}: {str(e)}")

    def execute_sp(self, sp_name: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Ejecuta un procedimiento almacenado en SQL Server y devuelve los resultados como una lista de diccionarios.

        Parámetros:
        ----------
        sp_name : str
            El nombre del procedimiento almacenado a ejecutar.
        params : dict, opcional
            Un diccionario de pares parámetro-valor para pasar al procedimiento almacenado (por defecto es None).

        Retorna:
        -------
        list
            Una lista de diccionarios que contienen los resultados del procedimiento almacenado.
        """
        try:
            if self.db_type == 'sqlserver':
                query = f"EXEC {sp_name}"
                if params:
                    query += " " + ", ".join([f"@{k} = ?" for k in params.keys()])
                    self.cursor.execute(query, tuple(params.values()))
                else:
                    self.cursor.execute(query)
                
                columns = [column[0] for column in self.cursor.description]
                return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
            else:
                raise ValueError("Los procedimientos almacenados solo son soportados para SQL Server")
        except Exception as e:
            raise Exception(f"Error al ejecutar el procedimiento almacenado {sp_name}: {str(e)}")