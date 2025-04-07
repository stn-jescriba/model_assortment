# Flujo de autenticación y uso de API

Este flujo describe el proceso desde la creación de usuario por Mesa de Ayuda hasta la solicitud a la API de Órdenes con un token.

```mermaid
sequenceDiagram
    participant Usuario
    participant MesaDeAyuda
    participant APIToken
    participant APIOrdenes

    Usuario->>MesaDeAyuda: Solicita creación de usuario/contraseña
    MesaDeAyuda->>APIToken: Crea usuario y contraseña
    APIToken-->>MesaDeAyuda: Confirmación de creación
    MesaDeAyuda-->>Usuario: Envía credenciales (usuario y contraseña)

    Usuario->>APIToken: Solicita token (con usuario y contraseña)
    APIToken->>APIToken: Valida credenciales
    APIToken-->>Usuario: Entrega token

    Usuario->>APIOrdenes: Solicita acceso con token
    APIOrdenes->>APIOrdenes: Valida token y procesa solicitud
