# Clientes

zarpa tiene dos niveles de cliente:

| Cliente | Para qué |
|---|---|
| `AsyncClient` (o `Client`) | La cuenta: iniciar sesión, el websocket, tus comunidades, tus chats globales, subir archivos. |
| `AsyncSubClient` (o `SubClient`) | Una comunidad concreta: sus chats, blogs, usuarios y moderación. |

## El cliente de una comunidad

```python
sub = client.get_community_client(302)   #el ID de la comunidad (ndcId)

await sub.send_message(chat_id, "Hola")
perfil = await sub.get_user_info(user_id)
```

En los eventos ya viene hecho: `event.sub_client` es el de la comunidad del mensaje.

Para saber el ID de una comunidad a partir de su enlace:

```python
info = await client.get_from_link("http://altamino.top/c/MinecraftES")
print(info.comId)
```

## Asíncrono o síncrono

- **`AsyncClient`** (recomendado): usa `asyncio`, así que un bot atiende muchos chats a la vez
  sin bloquearse. Todas las funciones se llaman con `await`.
- **`Client`**: síncrono, sin `await`. Más sencillo para scripts cortos. Tiene las mismas
  funciones que el asíncrono: se generan a partir de él. Para recorrer listas, `paginate_sync`.

```python
from zarpa import Client

client = Client(deviceId="...")
client.login("correo@ejemplo.com", "contraseña")
sub = client.get_community_client(302)
sub.send_message(chat_id, "Hola")
```

## Opciones del cliente

```python
AsyncClient(
    deviceId="...",                 #el tuyo, siempre el mismo
    user_agent="...",               #el de la app por defecto
    accept_language="en-us",
    community_language="en",
    socket_enable=True,             #False: sin websocket (solo peticiones)
    proxy=None,                     #ver proxys.md
)
```

## Estado compartido

`client.state` es un diccionario seguro para guardar datos entre eventos, con caducidad
opcional en segundos:

```python
await client.state.set("ultimo_saludo", chat_id, ttl=60)
ultimo = await client.state.get("ultimo_saludo")
```

(En el cliente síncrono, sin `await`.)

Siguiente: [Eventos y comandos](eventos.md).
