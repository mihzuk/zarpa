<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Eventos y comandos</sub>

# Eventos y comandos

Con el websocket activado (`socket_enable=True`, por defecto), zarpa recibe en tiempo real lo
que pasa en los chats y avisa a las funciones que registres.

## Escuchar un evento

```python
from zarpa.objects.args import wsEvent


@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    mensaje = event.message
    print(mensaje.author.nickname, "dijo", mensaje.content, "en", mensaje.chatId)
```

Una misma función puede registrarse para varios eventos, y un evento puede tener varias funciones.

### Los eventos más usados

| Evento | Cuándo |
|---|---|
| `on_text_message` | Un mensaje de texto. |
| `on_image_message`, `on_voice_message`, `on_sticker_message` | Imagen, nota de voz, sticker. |
| `on_delete_message` | Alguien borró su mensaje. |
| `on_text_message_removed_by_admin`, `on_chat_removed_message` | El staff quitó un mensaje. |
| `on_group_member_join`, `on_group_member_leave` | Alguien entra o sale de un chat. |
| `on_chat_invite` | Invitan a la cuenta a un chat: `event.payload.chatId`, `event.comId` y quién invita en `event.payload.uid` / `event.payload.nickname`. |
| `on_message_notification` | Aviso de un mensaje nuevo (también de chats que no se están mirando). |
| `typing_start`, `typing_end`, `recording_start`, `recording_end` | Alguien escribe o graba una nota de voz. |
| `on_screen_room_start`, `on_voice_chat_start`... | Salas de proyección y llamadas. |
| `ANY` | Todos los eventos. |

La lista completa está en `wsEvent.ALL`; el editor la autocompleta al escribir `wsEvent.`.

### Qué trae `event`

- `event.message`: el mensaje (`content`, `chatId`, `messageId`, `type`, `author`...).
- `event.message.author`: quien lo mandó (`userId`, `nickname`, `role`, `level`, `icon`...).
- `event.comId`: la comunidad.
- `event.sub_client`: el cliente de esa comunidad, para responder.
- `event.payload`: el contenido de las notificaciones.
- `event.data`: el evento tal cual llegó, por si necesitas algo que no tenga atributo.

## Comandos

`client.command([...])` registra una función para los mensajes que empiezan por alguno de esos
textos (sin distinguir mayúsculas). A la función le llega el mensaje **sin el comando**:

```python
@client.command(["!di", "!decir"])
async def decir(event):
    #«!di hola a todos» → event.message.content == "hola a todos"
    await event.sub_client.send_message(event.message.chatId, event.message.content or "¿Qué digo?")
```

## Middlewares

Se ejecutan antes que los manejadores. Si uno devuelve `False`, el evento se para ahí:

```python
@client.middleware(wsEvent.on_text_message)
async def ignorar_mis_mensajes(event):
    return event.message.author.userId != client.me.auid
```

Sin tipo (`@client.middleware()`) se aplica a todos los eventos.

## Errores

Si un manejador lanza una excepción, zarpa la registra y sigue con los demás eventos. Para
tratarla tú:

```python
@client.error_handler()
async def al_fallar(error, event):
    print("Falló con", event.message.content, ":", error)
```

## Routers: el bot en varios archivos

Un `Router` agrupa manejadores y comandos; luego se añaden al cliente:

```python
#juegos.py
from zarpa.ws._async.router import AsyncRouter

router = AsyncRouter()


@router.command(["!dado"])
async def dado(event):
    ...

#main.py
from juegos import router as juegos

client.add_routers(juegos)
```

## Acciones en tiempo real

Además de escuchar, el websocket sirve para mostrar acciones:

```python
await client.typing(chat_id, com_id)        #«escribiendo...»
await client.stop_typing(chat_id, com_id)
await client.recording(chat_id, com_id)     #«grabando audio...»
await client.stop_recording(chat_id, com_id)
await client.online(com_id)                 #aparecer en línea en la comunidad
```

Y las salas de proyección: `start_screening_room`, `set_screening_playlist`, `join_live_chat`,
`leave_live_chat`.

> [!NOTE]
> Estas acciones manejan la sala (quién está, la cola, la lista de vídeos), no el audio ni el
> vídeo: esos van por Agora desde el móvil de quien presenta, y hoy no llegan a nadie por un fallo
> del lado de AltAmino. Lo explica el [README](https://github.com/mihzuk/zarpa#salas-de-voz-vídeo-y-proyección).

### Salas en directo y chats abiertos

| Acción | Qué hace | El servidor responde |
|---|---|---|
| `open_chat` / `close_chat` | Avisar de que la cuenta tiene un chat abierto en pantalla, o lo cerró. | `chat_opened`, `live_users` / `chat_closed` |
| `mark_chat_read` | Marcar un chat como leído sin pasar por la API. | — |
| `get_live_users` | Quién está en la sala en directo de un chat (presentador o espectador). | `live_users` |
| `request_to_speak` | Pedir la palabra en una sala (dura 15 minutos en la cola). | `speak_request_sent`; a los organizadores, `speak_requests` |
| `approve_speaker` | Dar la palabra a alguien de la cola (anfitrión o coanfitriones). | `speak_request_approved`; al otro, `speak_approved` |
| `reject_speaker` | Sacar a alguien de la cola, o retirar la petición propia. | `speak_request_rejected` |
| `clear_speak_requests` | Vaciar la cola (anfitrión o coanfitriones). | `speak_requests_cleared` |
| `remove_presenter` | Quitar la presentación a alguien (pasa a espectador). | `presenter_removed`; al otro, `my_presentation_removed` |

Las respuestas se escuchan por su nombre, como cualquier evento:

```python
from zarpa.objects.args import wsEvent

@client.event(wsEvent.live_users)
async def en_la_sala(ev):
    presentadores = [u["userProfile"]["uid"] for u in ev.data["userList"] if u["joinRole"] == 1]

@client.event(wsEvent.speak_requests)
async def cola(ev):
    for perfil in ev.data["userProfileList"]:
        await client.approve_speaker(ev.data["threadId"], ev.data["ndcId"], perfil["uid"])
```

Otros nombres de la sala: `live_user_joined`, `live_user_left`, `live_role_changed`,
`live_channel_type` / `live_channel_type_changed`, `live_closed`, `screening_playlist`,
`screening_playlist_saved` y `live_channel` (el canal de audio y vídeo).

Siguiente: [Funciones](funciones.md).

---

<div align="center">

[← Clientes](clientes.md) · [Índice](README.md) · [Funciones →](funciones.md)

</div>
