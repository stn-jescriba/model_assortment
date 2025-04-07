# Flujo de autenticación y uso de API con conexión a SQL Server

Este flujo describe el proceso desde la creación de usuario por Mesa de Ayuda hasta la solicitud a la API de Órdenes con un token. Además, se detalla cómo se realiza la conexión a SQL Server para manejar las credenciales y las órdenes.

## Descripción del flujo

1. **Solicitud de creación de usuario:**

   - El usuario solicita a la Mesa de Ayuda la creación de un usuario y contraseña para acceder a la API.

2. **Creación de credenciales en SQL Server:**

   - La Mesa de Ayuda utiliza la API de Tokens para registrar el usuario y la contraseña en la base de datos SQL Server.
   - La contraseña se encripta antes de almacenarse.

3. **Entrega de credenciales:**

   - La Mesa de Ayuda envía las credenciales al usuario de forma segura.

4. **Obtención del token:**

   - El usuario utiliza sus credenciales para solicitar un token de acceso a la API de Tokens.
   - La API de Tokens valida las credenciales contra la base de datos SQL Server.

5. **Acceso a la API de Órdenes:**
   - El usuario utiliza el token para acceder a los endpoints protegidos de la API de Órdenes.
   - La API de Órdenes valida el token antes de procesar la solicitud y consulta los datos en SQL Server.

## Diagrama del flujo

```mermaid
sequenceDiagram
    participant Usuario
    participant MesaDeAyuda
    participant APIToken
    participant SQLServer
    participant APIOrdenes

    Usuario->>MesaDeAyuda: Solicita creación de usuario/contraseña
    MesaDeAyuda->>APIToken: Crea usuario y contraseña
    APIToken->>SQLServer: Almacena credenciales en la base de datos
    SQLServer-->>APIToken: Confirmación de almacenamiento
    APIToken-->>MesaDeAyuda: Confirmación de creación
    MesaDeAyuda-->>Usuario: Envía credenciales (usuario y contraseña)

    Usuario->>APIToken: Solicita token (con usuario y contraseña)
    APIToken->>SQLServer: Valida credenciales
    SQLServer-->>APIToken: Credenciales válidas
    APIToken-->>Usuario: Entrega token

    Usuario->>APIOrdenes: Solicita acceso con token
    APIOrdenes->>APIOrdenes: Valida token
    APIOrdenes->>SQLServer: Consulta datos de la orden
    SQLServer-->>APIOrdenes: Devuelve datos de la orden
    APIOrdenes-->>Usuario: Respuesta con datos de la orden
```
