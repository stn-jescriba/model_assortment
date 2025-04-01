import pyodbc
import mysql.connector
import configparser
import os
from typing import List, Tuple, Dict, Any, Optional

class Storage:
    """
    Una clase para manejar operaciones de base de datos para diferentes sistemas de gestión de bases de datos (DBMS).

    Atributos:
    ----------
    db_type : str
        El tipo de base de datos (por ejemplo, 'sqlserver', 'mysql').
    config : configparser.ConfigParser
        El analizador de configuración para leer los detalles de conexión de la base de datos.
    conn : objeto de conexión
        El objeto de conexión a la base de datos.
    cursor : objeto de cursor
        El objeto de cursor de la base de datos.

    Métodos:
    -------
    connect():
        Establece una conexión con la base de datos.
    disconnect():
        Cierra la conexión con la base de datos.
    read(table, filters=None):
        Lee datos de la tabla especificada con filtros opcionales.
    delete(table, filters=None):
        Elimina datos de la tabla especificada con filtros opcionales.
    insert(table, data):
        Inserta datos en la tabla especificada.
    execute_sp(sp_name, params=None):
        Ejecuta un procedimiento almacenado en SQL Server.
    """

    def __init__(self, db_type : str, config_file : str):
        """
        Inicializa la clase Storage con el tipo de base de datos y el archivo de configuración especificados.

        Parámetros:
        ----------
        db_type : str
            El tipo de base de datos (por ejemplo, 'sqlserver', 'mysql').
        config_file : str, opcional
            La ruta al archivo de configuración (por defecto es 'config/config.ini').
        """
        self.db_type = db_type
        self.config = configparser.ConfigParser()
        self.config.read(os.path.join(os.path.dirname(__file__),config_file))
        self.conn = None
        self.cursor = None

    def connect(self) -> None:
        """
        Establece una conexión con la base de datos basada en el tipo de base de datos especificado.
        """
        if self.db_type == 'sqlserver':
            connection_string = self.config['sqlserver_connection']['connection_string']
            self.conn = pyodbc.connect(connection_string)
        elif self.db_type == 'mysql':
            self.conn = mysql.connector.connect(
                host=self.config['mysql']['host'],
                database=self.config['mysql']['database'],
                user=self.config['mysql']['user'],
                password=self.config['mysql']['password']
            )
        else:
            raise ValueError("Tipo de base de datos no soportado")
        self.cursor = self.conn.cursor()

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

    def execute_sp(self, sp_name : str , params : Optional[Dict[str, Any]] = None) -> None:
        """
        Ejecuta un procedimiento almacenado en SQL Server.

        Parámetros:
        ----------
        sp_name : str
            El nombre del procedimiento almacenado a ejecutar.
        params : dict, opcional
            Un diccionario de pares parámetro-valor para pasar al procedimiento almacenado (por defecto es None).
        """
        try:
            if self.db_type == 'sqlserver':
                query = f"EXEC {sp_name}"
                if params:
                    query += " " + ", ".join([f"@{k} = ?" for k in params.keys()])
                    return self.cursor.execute(query, tuple(params.values())).fetchall()
                else:
                    return self.cursor.execute(query).fetchall()
            else:
                raise ValueError("Los procedimientos almacenados solo son soportados para SQL Server")
        except Exception as e:
            raise Exception(f"Error al ejecutar el procedimiento almacenado {sp_name}: {str(e)}")

    def execute_sp2(self, sp_name: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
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
                results = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
                if not results:
                    return [{}]
                return results
            else:
                raise ValueError("Los procedimientos almacenados solo son soportados para SQL Server")
        except Exception as e:
            raise Exception(f"Error al ejecutar el procedimiento almacenado {sp_name}: {str(e)}")